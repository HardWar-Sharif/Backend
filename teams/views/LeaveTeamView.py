from django.shortcuts import render
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsVerified, IsCompleted
from rest_framework.views import APIView
from rest_framework.response import Response
from ..serializers import *


class LeaveTeamView(APIView):
    permission_classes = [IsAuthenticated, IsVerified, IsCompleted]

    def post(self, request):
        serializer = LeaveTeamSerializer(
            data=request.data, context={"request": request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
