from django.conf.urls import url

from ..views.oj import (SolutionListAPI, SolutionAPI, SolutionLikeAPI,
                        SolutionCommentAPI, SolutionPermissionAPI)

urlpatterns = [
    url(r"^solutions/?$", SolutionListAPI.as_view(), name="solution_list_api"),
    url(r"^solution/?$", SolutionAPI.as_view(), name="solution_api"),
    url(r"^solution/like/?$", SolutionLikeAPI.as_view(), name="solution_like_api"),
    url(r"^solution/comment/?$", SolutionCommentAPI.as_view(), name="solution_comment_api"),
    url(r"^solution/permission/?$", SolutionPermissionAPI.as_view(), name="solution_permission_api"),
]
