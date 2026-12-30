# -*- coding: utf-8 -*-
"""站内消息通知辅助函数。"""
from .models import AdminType, User, UserNotification


def _create(user_ids, kind, title, content, link=""):
    notifications = [
        UserNotification(user_id=user_id, kind=kind, title=title, content=content, link=link or "")
        for user_id in user_ids
    ]
    if notifications:
        UserNotification.objects.bulk_create(notifications)
    return len(notifications)


def notify_article_public_request(article):
    """学生提交/发布时选择公开 -> 通知所有管理员/教师前往审核。"""
    admin_ids = list(User.objects.filter(
        admin_type__in=[AdminType.ADMIN, AdminType.SUPER_ADMIN],
        is_disabled=False,
    ).values_list("id", flat=True))
    title = "公开申请待审核"
    content = "用户「%s」申请公开笔记《%s》，请前往文章管理审核。" % (article.created_by.username, article.title)
    return _create(admin_ids, "article_public_request", title, content,
                   "/admin/article?public_request=pending")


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
