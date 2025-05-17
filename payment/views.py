import requests
from django.shortcuts import render
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from users.permissions import IsVerified
from django.conf import settings
from .serializers import PaymentSerializer, PaymentCallbackSerializer
from .models import Transaction

import json


class PaymentView(APIView):
    permission_classes = [IsAuthenticated, IsVerified]

    def post(self, request):
        user = request.user
        serializer = PaymentSerializer(data=request.data)
        if serializer.is_valid():
            url = "https://payment.zarinpal.com/pg/v4/payment/request.json"
            headers = {"accept": "application/json", "content-type": "application/json"}
            data = {
                "merchant_id": settings.MERCHANT_ID,
                "amount": 1000,
                "callback_url": "https://hardwar-sharif.ir/profile",
                "description": "Test",
                "metadata": {"mobile": "09216652342", "email": "test@gmail.com"},
            }

            response = requests.post(url, headers=headers, data=json.dumps(data))

            if response.status_code == 200:
                return Response(response.json(), status=status.HTTP_200_OK)
            else:
                return Response(
                    {
                        "error": True,
                        "status_code": response.status_code,
                        "message": response.text,
                    },
                    status=500,
                )
            # response = requests.post(
            #     "https://payment.zarinpal.com/pg/v4/payment/request.json",
            #     json={
            #         "merchant_id": settings.MERCHANT_ID,
            #         "amount": 1000,
            #         "callback_url": "https://hardwar-sharif.ir/dashboard",
            #         "description": "Hardwar Register",
            #         "metadata": {"mobile": user.phone_number, "email": user.email},
            #     },
            #     timeout=10,
            # )

            # data = response.json().get("data")
            # if "code" in data and data["code"] == 100:
            #     transaction = Transaction.objects.create(
            #         authority=data["authority"], user=user, amount=1000
            #     )
            #     return Response(response.json(), status=200)
            # else:
            #     return Response(
            #         {"error": "Payment service failed"},
            #         status=status.HTTP_502_BAD_GATEWAY,
            #     )
        else:
            return Response(
                {"error": "Payment service failed"}, status=status.HTTP_502_BAD_GATEWAY
            )

    def get(self, request):
        user = request.user
        if user.has_paid:
            return Response({"has_paid": user.has_paid}, status=status.HTTP_200_OK)

        transaction = (
            Transaction.objects.filter(user=user).order_by("-create_at").first()
        )
        response = requests.post(
            "https://payment.zarinpal.com/pg/v4/payment/verify.json",
            headers={"accept": "application/json", "content-type": "application/json"},
            json={
                "merchant_id": settings.MERCHANT_ID,
                "amount": 1000,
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
