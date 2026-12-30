import logging
import os
import re

from django.conf import settings

logger = logging.getLogger(__name__)

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")
IMAGE_FILENAME_RE = re.compile(
    r"^[0-9A-Za-z_-]+\.(?:png|jpg|jpeg|gif|bmp|webp)$", re.IGNORECASE)
# 只检查富文本/文章内容字段，避免扫描 submission.code 等大表。
IMAGE_REFERENCE_FIELDS = ("content", "description", "input_description", "output_description", "hint")


def _upload_prefix():
    return settings.UPLOAD_PREFIX.rstrip("/") + "/"


def extract_article_image_paths(content):
    """提取正文中引用的文章上传图片路径（去重并保持出现顺序）。"""
    prefix = re.escape(_upload_prefix())
    pattern = re.compile(
        prefix + r"[0-9A-Za-z_-]+\.(?:png|jpg|jpeg|gif|bmp|webp)", re.IGNORECASE)
    return list(dict.fromkeys(pattern.findall(str(content or ""))))


def resolve_uploaded_image_path(file_path):
    """校验图片路径并返回 UPLOAD_DIR 内的绝对路径；非法路径返回 None。"""
    file_path = str(file_path or "").strip()
    prefix = _upload_prefix()
    if not file_path.startswith(prefix):
        return None
    filename = file_path[len(prefix):]
    if "/" in filename or "\\" in filename or not IMAGE_FILENAME_RE.match(filename):
        return None
    upload_dir = os.path.realpath(settings.UPLOAD_DIR)
    target = os.path.realpath(os.path.join(upload_dir, filename))
    if os.path.dirname(target) != upload_dir:
        return None
    return target


def delete_uploaded_image(file_path):
    target = resolve_uploaded_image_path(file_path)
    if not target:
        return False
    try:
        if os.path.isfile(target):
            os.remove(target)
            return True
    except OSError:
        logger.exception("Failed to delete uploaded image %s", file_path)
    return False


def image_referenced_elsewhere(file_path, exclude_article_id=None):
    """判断图片是否仍被其他文章、题目描述等富文本内容使用。"""
    from django.apps import apps
    from django.db import models
    from .models import Article, ArticleImage

    for model in apps.get_models():
        if model._meta.proxy or model._meta.abstract:
            continue
        field_names = [
            field.name for field in model._meta.fields
            if not field.primary_key
            and field.name in IMAGE_REFERENCE_FIELDS
            and isinstance(field, (models.CharField, models.TextField))
        ]
        for field_name in field_names:
            query = model.objects.filter(**{field_name + "__contains": file_path})
            if model is Article and exclude_article_id is not None:
                query = query.exclude(pk=exclude_article_id)
            if query.exists():
                return True

    records = ArticleImage.objects.filter(file_path=file_path).exclude(article__isnull=True)
    if exclude_article_id is not None:
        records = records.exclude(article_id=exclude_article_id)
    return records.exists()


def cleanup_unused_image(file_path, exclude_article_id=None):
    """未被其他内容引用时删除物理文件并清理上传记录。"""
    from .models import ArticleImage

    if image_referenced_elsewhere(file_path, exclude_article_id=exclude_article_id):
        return False, True
    deleted = delete_uploaded_image(file_path)
    ArticleImage.objects.filter(file_path=file_path).delete()
    return deleted, False


def link_uploaded_images_to_article(article):
    """发布或保存后，把作者此前为这篇新文章上传的图片关联到文章。"""
    from .models import ArticleImage

    paths = extract_article_image_paths(article.content)
    if not paths:
        return 0
    return ArticleImage.objects.filter(
        article__isnull=True,
        uploaded_by_id=article.created_by_id,
        file_path__in=paths,
    ).update(article=article)


def archive_article_image_paths(article):
    """记录文章被保存/删除前的图片路径，用于后续差异清理。"""
    paths = extract_article_image_paths(article.content)
    from .models import ArticleImage
    for file_path in ArticleImage.objects.filter(article_id=article.pk).values_list("file_path", flat=True):
        if file_path not in paths:
            paths.append(file_path)
    return paths


def cleanup_removed_article_images(old_paths, article):
    """文章保存后，清理本次从正文移除且不再被任何内容引用的图片。"""
    current_paths = set(extract_article_image_paths(article.content))
    for file_path in set(old_paths or ()) - current_paths:
        cleanup_unused_image(file_path, exclude_article_id=article.pk)


def cleanup_deleted_article_images(paths, article_id=None):
    """文章删除完成后清理图片；仍被其他内容引用的文件会保留。"""
    for file_path in paths or ():
        cleanup_unused_image(file_path, exclude_article_id=article_id)
