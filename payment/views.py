import requests
from django.shortcuts import render
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from users.permissions import IsVerified, IsCompleted
from django.conf import settings
from .serializers import DiscountSerializer, PaymentResultSerializer
from .models import Transaction, DiscountCode


class PaymentView(APIView):
    permission_classes = [IsAuthenticated, IsVerified]

    def get_permissions(self):
        permissions = [IsAuthenticated(), IsVerified()]
        if self.request.method == "POST":
            permissions.append(IsCompleted())
        return permissions

    def post(self, request):
        user = request.user
        serializer = PaymentSerializer(data=request.data)
        if serializer.is_valid():
            discount = None
            discount_code = serializer.validated_data.get("discount_code", "")
            if discount_code != "":
                discount = DiscountCode.objects.filter(
                    code=discount_code.lower()
                ).first()
            amount = settings.BASE_PRICE
            if discount:
                amount -= discount.discount_amount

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
                    authority=data["authority"],
                    user=user,
                    amount=int(amount),
                    discount=discount,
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

        # serializer = PaymentResultSerializer(data=request.data)
        # if serializer.is_valid():
        transaction = Transaction.objects.filter(
            user=user, authority=request.GET.get("authority", "")
        ).first()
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


class DiscountView(APIView):
    permission_classes = [IsAuthenticated, IsVerified, IsCompleted]

    def get(self, request):
        # serializer = DiscountSerializer(data=request.data)
        # if serializer.is_valid():
        discount_code = request.GET.get("discount_code", None)
        discount = DiscountCode.objects.filter(code=discount_code.lower()).first()
        if discount:
            return Response(
                {"discount_amount": int(discount)}, status=status.HTTP_200_OK
            )
        return Response({"discount_amount": 0}, status=status.HTTP_404_NOT_FOUND)
