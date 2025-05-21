from django.urls import path
from .views import *

urlpatterns = [
    path("signup/", SignupView.as_view(), name="signup"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("upload-attachment/", UserAttachmentUploadView.as_view(), name="upload_attachment"),
    path("login/", LoginView.as_view(), name="login"),
    path("send-code/", SendVerificationCodeView.as_view(), name="send-code"),
    path("verify/", VerifyView.as_view(), name="verify"),
    path("team/my/", MyTeamView.as_view(), name="my_team"),
]
