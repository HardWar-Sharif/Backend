from django.urls import path
from .views import *

urlpatterns = [
    path("", PaymentView.as_view(), name="pay"),
    path("/discount", DiscountView.as_view(), name="discount"),
]
