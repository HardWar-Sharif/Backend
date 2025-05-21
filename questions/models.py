from django.db import models


class Question(models.Model):
    number = models.PositiveIntegerField(unique=True)
    title = models.TextField()
    content = models.TextField()
    has_flag = models.BooleanField(default=False, null=False)


class Phase(models.Model):
    number = models.PositiveIntegerField(unique=True)
    questions = models.ManyToManyField(Question)
