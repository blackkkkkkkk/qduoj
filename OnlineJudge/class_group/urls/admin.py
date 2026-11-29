from django.conf.urls import url

from ..views.admin import PaperCategoryAPI, AdminPaperAPI

urlpatterns = [
    url(r"^paper/category/?$", PaperCategoryAPI.as_view(), name="paper_category_api"),
    url(r"^paper/?$", AdminPaperAPI.as_view(), name="admin_paper_api"),
]
