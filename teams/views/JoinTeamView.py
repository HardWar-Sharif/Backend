from django.shortcuts import render
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsVerified, IsCompleted
from rest_framework.views import APIView
from rest_framework.response import Response
from ..serializers import *


class JoinTeamView(APIView):
    permission_classes = [IsAuthenticated, IsVerified, IsCompleted]

    def post(self, request, team_code):
        serializer = JoinTeamSerializer(
            data={"team_code": team_code}, context={"request": request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Successfully joined team"}, status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
