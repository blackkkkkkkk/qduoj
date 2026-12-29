from django.conf.urls import url

from ..views.admin import UserAdminAPI, GenerateUserAPI, UserTitleAdminAPI, UserTitleAssignAPI

urlpatterns = [
    url(r"^user/?$", UserAdminAPI.as_view(), name="user_admin_api"),
    url(r"^user_title/?$", UserTitleAdminAPI.as_view(), name="user_title_admin_api"),
    url(r"^user_title/assign/?$", UserTitleAssignAPI.as_view(), name="user_title_assign_api"),
    url(r"^generate_user/?$", GenerateUserAPI.as_view(), name="generate_user_api"),
]
