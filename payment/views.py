import requests
from django.shortcuts import render
from .serializers import PaymentCallbackSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from users.permissions import IsVerified


class PaymentView(APIView):
    permission_classes = [IsAuthenticated, IsVerified]

    def post(self, request):
        user = request.user
        response = requests.post(
            "http://localhost:4000/transaction",
            json={
                "user_id": user.id,
                "to_pay_amount": 1000,
                "discount_amount": 0,
                "description": "Hardwar Register",
                "buying_goods": ["hardwar-ticket"],
                "name": f"{user.first_name} {user.last_name}",
                "phone": user.phone_number,
                "mail": user.email,
                "callback_url": "https://api.hardwar-sharif.ir/api/users/pay-result",
            },
            timeout=10,
        )

        if response.status_code == 201:
            return Response(response.json(), status=200)
        else:
            return Response(
                {"error": "Payment service failed"}, status=status.HTTP_502_BAD_GATEWAY
            )


class PaymentCallbackView(APIView):
    def post(self, request):
        print(request)
        serializer = PaymentCallbackSerializer(data=request.data)
        if serializer.is_valid():
            order_id = serializer.validated_data.get("order_id")

        response = requests.get(
            f"http://localhost:4000/transaction?order_id={order_id}", timeout=10
        )

        if response.get("status") == "success":
            return Response(
                {"message": "Payment verified successfully"}, status=status.HTTP_200_OK
            )
