from django.shortcuts import render
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from ..serializers import *


class CreateTeamView(APIView):
    permission_classes = [IsAuthenticated]

