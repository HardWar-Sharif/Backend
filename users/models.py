from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import BaseUserManager
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.timezone import now
from .utils import normalize_email
from django.conf import settings


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        unique_email = normalize_email(email)
        user = self.model(unique_email=unique_email, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if not extra_fields.get("is_staff"):
            raise ValueError("Superuser must have is_staff=True.")
        if not extra_fields.get("is_superuser"):
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    username = None
    unique_email = models.EmailField(max_length=255, unique=True)
    email = models.EmailField(max_length=255, blank=False, null=False)
    persian_first_name = models.CharField(max_length=50, blank=False, null=False)
    persian_last_name = models.CharField(max_length=50, blank=False, null=False)
    phone_number = models.CharField(max_length=11, blank=False, null=False)
    national_code = models.CharField(max_length=10, blank=False, null=False)
    university_name = models.CharField(max_length=50, blank=False, null=False)
    department_name = models.CharField(max_length=50, blank=True, null=True)
    student_id = models.CharField(max_length=9, blank=True, null=True)
    courses_list = ArrayField(models.CharField(max_length=10), blank=True, null=True)
    data_to_sponsor = models.BooleanField(default=False, null=False)
    profile_completed = models.BooleanField(default=False, null=False)
    verification_code = models.PositiveIntegerField(
        validators=[MinValueValidator(10000), MaxValueValidator(99999)], null=True
    )
    code_updated_at = models.DateTimeField(default=now, null=False, blank=False)
    try_count = models.PositiveIntegerField(default=0)
    is_verified = models.BooleanField(default=False, null=False)
    has_paid = models.BooleanField(default=False, null=False)

    USERNAME_FIELD = "unique_email"
    REQUIRED_FIELDS = []
    objects = UserManager()

    def __str__(self):
        return self.email

    def is_completed(self):
        return self.profile_completed


def user_attachment_upload_to(instance, filename):
    import os
    _, ext = os.path.splitext(filename)
    return f"user_attachments/{instance.user.unique_email}{ext}"


class UserAttachment(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attachment')
    file = models.FileField(upload_to=user_attachment_upload_to)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} Attachment"
