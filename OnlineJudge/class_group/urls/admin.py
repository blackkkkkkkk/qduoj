from django.conf.urls import url

from ..views.admin import (AdminArticleAPI, AdminExamAPI, ArticleCategoryAPI, BrainGameClearAPI, BrainGameImportAPI, PaperCategoryAPI, AdminPaperAPI, AdminPaperQuestionAPI,
                           AdminPaperZipImportAPI, AdminArticlePublicReviewAPI)

urlpatterns = [
    url(r"^paper/category/?$", PaperCategoryAPI.as_view(), name="paper_category_api"),
    url(r"^paper/?$", AdminPaperAPI.as_view(), name="admin_paper_api"),
    url(r"^paper/question/?$", AdminPaperQuestionAPI.as_view(), name="admin_paper_question_api"),
    url(r"^paper/zip/?$", AdminPaperZipImportAPI.as_view(), name="admin_paper_zip_import_api"),
    url(r"^brain_game/import/?$", BrainGameImportAPI.as_view(), name="admin_brain_game_import_api"),
    url(r"^article/?$", AdminArticleAPI.as_view(), name="admin_article_api"),
    url(r"^article/public_review/?$", AdminArticlePublicReviewAPI.as_view(), name="admin_article_public_review_api"),
    url(r"^article_category/?$", ArticleCategoryAPI.as_view(), name="admin_article_category_api"),
    url(r"^exam/?$", AdminExamAPI.as_view(), name="admin_exam_api"),
    url(r"^brain_game/clear/?$", BrainGameClearAPI.as_view(), name="admin_brain_game_clear_api"),
]
