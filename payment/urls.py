from django.urls import path
from .views import *

urlpatterns = [
    path("pay/", PaymentView.as_view(), name="pay"),
    path("pay-result/", PaymentCallbackView.as_view(), name="pay-result"),
]
