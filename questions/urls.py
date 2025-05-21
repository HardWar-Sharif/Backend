from django.urls import path
from .views import *

urlpatterns = [
    path("", QuestionsListView.as_view(), name="questions-list"),
    path("<int:question_number>/", QuestionView.as_view(), name="question"),
]
