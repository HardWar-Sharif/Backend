import requests
from django.shortcuts import render
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from users.permissions import IsVerified
from django.conf import settings
from .serializers import PaymentSerializer, PaymentCallbackSerializer
from .models import Transaction, DiscountCode


class PaymentView(APIView):
    permission_classes = [IsAuthenticated, IsVerified]

    def post(self, request):
        user = request.user
        serializer = PaymentSerializer(data=request.data)
        if serializer.is_valid():
            discount_amount = 0
            discount_code = serializer.validated_data.get("discount_code")
            if discount_code and discount_code != "":
                discount = DiscountCode.objects.get(code=discount_code)
                if discount:
                    discount_amount = discount.discount_amount
            amount = settings.BASE_PRICE - discount_amount        
            
            response = requests.post(
                "https://payment.zarinpal.com/pg/v4/payment/request.json",
                json={
                    "merchant_id": settings.MERCHANT_ID,
                    "amount": int(amount),
                    "callback_url": "https://hardwar-sharif.ir/dashboard",
                    "description": "Hardwar Register",
                    "metadata": {"mobile": user.phone_number, "email": user.email},
                },
                timeout=10,
            )

            data = response.json().get("data")
            if "code" in data and data["code"] == 100:
                transaction = Transaction.objects.create(
                    authority=data["authority"], user=user, amount=amount, discount=discount_code or ""
                )
                return Response(response.json(), status=200)
            else:
                return Response(
                    {"error": "Payment service failed"},
                    status=status.HTTP_502_BAD_GATEWAY,
                )
        else:
            return Response(
                {"error": "Payment service failed"}, status=status.HTTP_502_BAD_GATEWAY
            )

    def get(self, request):
        user = request.user
        if user.has_paid:
            return Response({"has_paid": user.has_paid}, status=status.HTTP_200_OK)

        transaction = (
            Transaction.objects.filter(user=user).order_by("-created_at").first()
        )
        if transaction:
            response = requests.post(
                "https://payment.zarinpal.com/pg/v4/payment/verify.json",
                json={
                    "merchant_id": settings.MERCHANT_ID,
                    "amount": transaction.amount,
                    "authority": transaction.authority,
                },
                timeout=10,
            )

            data = response.json().get("data")
            if "code" in data and data["code"] == 100:
                transaction.ref_id = data["ref_id"]
                transaction.card_pan = data["card_pan"]
                transaction.card_hash = data["card_hash"]
                transaction.status = "success"
                transaction.save()
                user.has_paid = True
                user.save()
            else:
                transaction.status = "failed"
                transaction.save()

        return Response({"has_paid": user.has_paid}, status=status.HTTP_200_OK)
