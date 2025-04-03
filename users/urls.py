from django.urls import path
from .views import *

urlpatterns = [
    path("signup/", SignupView.as_view(), name="signup"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("login/", LoginView.as_view(), name="login"),
    path("verify/", VerificationCodeView.as_view(), name="verify"),
    path("team/my/", MyTeamView.as_view(), name="my_team"),
]
