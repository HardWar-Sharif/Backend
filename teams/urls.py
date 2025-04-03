from django.urls import path
from .views import *

urlpatterns = [
    path("create/", CreateTeamView.as_view(), name="create_team"),
    path("join/<str:team_code>/", JoinTeamView.as_view(), name="join_team"),
    path("leave/", LeaveTeamView.as_view(), name="leave_team"),
]
