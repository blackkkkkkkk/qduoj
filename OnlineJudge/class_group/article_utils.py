# -*- coding: utf-8 -*-
"""文章多标签辅助函数。"""

MAX_ARTICLE_TAGS = 10


def normalize_article_tags(raw_tags, fallback_category=""):
    """把提交的标签统一成去重、非空的字符串列表；最多保留 10 个。"""
    if isinstance(raw_tags, str):
        items = raw_tags.replace("，", ",").split(",")
    elif isinstance(raw_tags, (list, tuple)):
        items = raw_tags
    else:
        items = []
    tags = []
    for item in items:
        name = str(item or "").strip()[:32]
        if name and name not in tags:
            tags.append(name)
        if len(tags) >= MAX_ARTICLE_TAGS:
            break
    if not tags:
        fallback = str(fallback_category or "").strip()[:32]
        tags = [fallback or "公告"]
    return tags
