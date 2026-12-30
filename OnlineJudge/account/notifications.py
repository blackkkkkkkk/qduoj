# -*- coding: utf-8 -*-
"""站内消息通知辅助函数。"""
from django.db.models import Q

from .models import AdminType, User, UserNotification


def _create(user_ids, kind, title, content, link=""):
    notifications = [
        UserNotification(user_id=user_id, kind=kind, title=title, content=content, link=link or "")
        for user_id in user_ids
    ]
    if notifications:
        UserNotification.objects.bulk_create(notifications)
    return len(notifications)


def _admin_user_ids():
    return list(User.objects.filter(
        admin_type__in=[AdminType.ADMIN, AdminType.SUPER_ADMIN],
        is_disabled=False,
    ).values_list("id", flat=True))


def _article_request_link(article_id):
    return "/admin/article?public_request=pending&article_id=%s" % article_id


def _article_request_content(username, title):
    return "用户「%s」申请公开笔记《%s》，请前往文章管理审核。" % (username, title)


def notify_article_public_request(article):
    """学生提交/发布时选择公开 -> 通知所有管理员/教师前往审核。"""
    admin_ids = _admin_user_ids()
    title = "公开申请待审核"
    content = _article_request_content(article.created_by.username, article.title)
    return _create(admin_ids, "article_public_request", title, content,
                   _article_request_link(article.id))


def withdraw_article_public_request(article_id, username, title):
    """作者删除待审核文章，撤回管理员通知；旧版无文章 ID 的通知按内容兼容清理。"""
    admin_ids = _admin_user_ids()
    if not admin_ids:
        return 0, {}
    link = _article_request_link(article_id)
    old_link = "/admin/article?public_request=pending"
    content = _article_request_content(username, title)
    return UserNotification.objects.filter(
        user_id__in=admin_ids,
        kind="article_public_request",
    ).filter(Q(link=link) | Q(link=old_link, content=content)).delete()


def notify_article_public_result(article, approved):
    """管理员审核后 -> 通知笔记作者。"""
    if approved:
        title = "公开申请已通过"
        content = "你的笔记《%s》公开申请已审核通过，现已公开。" % article.title
        kind = "article_public_approved"
    else:
        title = "公开申请未通过"
        reason = (article.public_reject_reason or "未填写").strip()
        separator = "" if reason.endswith(("。", "！", "？", ".", "!", "?")) else "。"
        content = "你的笔记《%s》公开申请未通过，拒绝原因：%s%s仍仅自己可见；你可以修改后重新申请。" % (
            article.title, reason, separator)
        kind = "article_public_rejected"
    return _create([article.created_by_id], kind, title, content, "/article/%s" % article.id)
