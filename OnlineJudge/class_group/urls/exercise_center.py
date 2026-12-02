from django.conf.urls import url

from ..views.oj import (ExerciseCenterListAPI, ExerciseCenterAPI,
                        ExerciseCenterDetailAPI, ExerciseCenterProblemAPI)

urlpatterns = [
    url(r"^class/exercise_center/list/?$", ExerciseCenterListAPI.as_view(),
        name="exercise_center_list_api"),
    url(r"^class/exercise_center/?$", ExerciseCenterAPI.as_view(),
        name="exercise_center_api"),
    url(r"^class/exercise_center/detail/?$", ExerciseCenterDetailAPI.as_view(),
        name="exercise_center_detail_api"),
    url(r"^class/exercise_center/problem/?$", ExerciseCenterProblemAPI.as_view(),
        name="exercise_center_problem_api"),
]
