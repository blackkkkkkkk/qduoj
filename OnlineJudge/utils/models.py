import re

from django.db.models import JSONField  # NOQA
from django.db import models

from utils.xss_filter import XSSHtml


class RichTextField(models.TextField):
    def get_prep_value(self, value):
        with XSSHtml() as parser:
            return parser.clean(value or "")


class MarkdownRichTextField(models.TextField):
    """文章内容字段：兼容富文本 HTML 和 Markdown。

    旧文章/富文本编辑器提交的内容以 HTML 块开头，继续走 XSSHtml 清洗；
    Markdown 笔记（以 #、>、``` 等开头）原样保存，避免代码块中的
    ``<string>``、``<bits/stdc++.h>`` 等被 HTML 解析器当成未知标签删除。
    Markdown 的 HTML 安全由前端 marked(sanitize=True) 在渲染时负责。
    """

    HTML_START_RE = re.compile(
        r"^\s*<(p|div|h[1-6]|ul|ol|li|pre|blockquote|table|strong|em|code|br|span|img|a|font|hr)\b",
        re.IGNORECASE)

    def get_prep_value(self, value):
        value = value or ""
        if not self.HTML_START_RE.match(value):
            # Markdown / 以特殊标签开头的文本交给前端安全渲染器
            return value
        with XSSHtml() as parser:
            return parser.clean(value)
