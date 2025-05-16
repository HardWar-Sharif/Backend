from django.shortcuts import render
from django.utils.timezone import now
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import (
    SignupSerializer,
    VerificationCodeSerializer,
    LoginSerializer,
    ProfileSerializer,
    ProfileRetrieveSerializer,
)
from .utils import send_verification_email, normalize_email
from datetime import timedelta
import random

from teams.models import Team
from teams.serializers import TeamSerializer
from .permissions import IsVerified


class SignupView(APIView):
    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            send_verification_email(user.email, user.verification_code)
            token = serializer.get_token(user)
            return Response(
                {
                    "message": "User created successfully",
                    "email": user.email,
                    "token": token,
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SendVerificationCodeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.is_verified:
            return Response(
                {"message": "User already verified"}, status=status.HTTP_409_CONFLICT
            )
        if user.code_updated_at < now() - timedelta(minutes=15):
            user.verification_code = random.randint(10000, 99999)
            user.try_count = 0
            user.code_updated_at = now()
            user.save()

        if user.try_count >= 3:
            return Response(
                {"message": "Try again after 15 minutes"},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        else:
            send_verification_email(user.email, user.verification_code)
            user.try_count += 1
            user.save()
            return Response(
                {"message": "Verification Code sent successfully"},
                status=status.HTTP_204_NO_CONTENT,
            )


class VerificationStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response({"is_verified": user.is_verified}, status=status.HTTP_200_OK)


class VerifyView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        if user.code_updated_at < now() - timedelta(minutes=15):
            return Response(
                {"message": "Verification Code has expired"},
                status=status.HTTP_406_NOT_ACCEPTABLE,
            )

        serializer = VerificationCodeSerializer(data=request.data)
        if serializer.is_valid():
            if (
                serializer.validated_data.get("verification_code")
                == user.verification_code
            ):
                user.is_verified = True
                user.save()
                return Response(
                    {"message": "User verified successfully"},
                    status=status.HTTP_200_OK,
                )
            return Response(
                {"message": "Verification Code is not correct"},
                status=status.HTTP_406_NOT_ACCEPTABLE,
            )


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated, IsVerified]

    def get(self, request):
        serializer = ProfileRetrieveSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request):
        serializer = ProfileSerializer(instance=request.user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Profile updated successfully"})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MyTeamView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        team = Team.objects.filter(members=user)
        if not team.exists():
            return Response(
                {"message": "You are not a member of any team"},
                status=status.HTTP_204_NO_CONTENT,
            )
        serializer = TeamSerializer(team.first())
        return Response(serializer.data, status=status.HTTP_200_OK)
