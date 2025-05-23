import json
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import render
from rest_framework.permissions import IsAuthenticated
from users.permissions import IsVerified
from .models import Phase, Question
from django.conf import settings


class QuestionsListView(APIView):
    permission_classes = [IsAuthenticated, IsVerified]

    def get(self, request):
        try:
            question_numbers = []
            for p in range(1, settings.PHASE + 1):
                phase = Phase.objects.get(number=p)
                for q in phase.questions.all():
                    question_numbers.append(q.number)
            return Response(
                {"questions": json.dumps(question_numbers)}, status=status.HTTP_200_OK
            )
        except:
            return Response({"questions": ""}, status=status.HTTP_404_NOT_FOUND)


class QuestionView(APIView):
    permission_classes = [IsAuthenticated, IsVerified]

    def get(self, request, question_number):
        try:
            question = Question.objects.get(number=question_number)
            if question.phase_set.first().number <= settings.PHASE:
                return Response(
                    {
                        "number": question.number,
                        "title": question.title,
                        "content": question.content,
                    },
                    status=status.HTTP_200_OK,
                )
            else:
                return Response(
                    {"message": "Question not released"},
                    status=status.HTTP_404_NOT_FOUND,
                )
        except:
            return Response(
                {"message": "Question not found"}, status=status.HTTP_404_NOT_FOUND
            )
