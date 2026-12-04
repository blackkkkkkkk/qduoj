from django.conf.urls import url

from ..views.admin import (PaperCategoryAPI, AdminPaperAPI, AdminPaperQuestionAPI,
                           AdminPaperZipImportAPI)

urlpatterns = [
    url(r"^paper/category/?$", PaperCategoryAPI.as_view(), name="paper_category_api"),
    url(r"^paper/?$", AdminPaperAPI.as_view(), name="admin_paper_api"),
    url(r"^paper/question/?$", AdminPaperQuestionAPI.as_view(), name="admin_paper_question_api"),
    url(r"^paper/zip/?$", AdminPaperZipImportAPI.as_view(), name="admin_paper_zip_import_api"),
]
