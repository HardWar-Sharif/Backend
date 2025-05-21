from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate
from rest_framework_simplejwt.tokens import AccessToken
from .utils import (
    validate_english_name,
    validate_persian_name,
    validate_phone_number,
    validate_national_code,
    validate_student_id,
    normalize_email,
)
from django.utils.timezone import now
from datetime import timedelta
import random
from teams.models import Team
from .models import UserAttachment

User = get_user_model()


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    token = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["email", "password", "token"]

    def validate(self, data):
        email = data.get("email")
        if User.objects.filter(unique_email=normalize_email(email)).exists():
            raise serializers.ValidationError("This user already exists")
        return data

    def create(self, validated_data):
        email = validated_data.get("email")
        user = User.objects.create_user(
            email=email,
            password=validated_data["password"],
            verification_code=random.randint(10000, 99999),
            try_count=1,
        )
        return user

    def get_token(self, user):
        access = AccessToken.for_user(user)
        return str(access)


class VerificationCodeSerializer(serializers.Serializer):
    verification_code = serializers.IntegerField(required=True)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")

        try:
            User.objects.get(unique_email=normalize_email(email))
        except User.DoesNotExist:
            raise serializers.ValidationError("User does not exist")
        user = authenticate(unique_email=normalize_email(email), password=password)

        if user:
            access = AccessToken.for_user(user)
            return {
                "email": user.email,
                "token": str(access),
                "is_verified": user.is_verified,
            }
        raise serializers.ValidationError("Wrong password")


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "persian_first_name",
            "persian_last_name",
            "phone_number",
            "national_code",
            "university_name",
            "department_name",
            "student_id",
            "courses_list",
            "data_to_sponsor",
        ]

        extra_kwargs = {
            field: {
                "required": False if field in ["student_id", "courses_list"] else True
            }
            for field in fields
        }

    def validate(self, data):
        errors = {}
        if data.get("university_name") == "SUT" and data.get("department_name") == "CE":
            if not data.get("student_id"):
                errors["student_id"] = "This field is required"
            if "courses_list" not in data:
                errors["courses_list"] = "This field is required"

        if not validate_persian_name(data.get("persian_first_name")):
            errors["persian_first_name"] = "This field is invalid"

        if not validate_persian_name(data.get("persian_last_name")):
            errors["persian_last_name"] = "This field is invalid"

        if not validate_english_name(data.get("first_name")):
            errors["first_name"] = "This field is invalid"

        if not validate_english_name(data.get("last_name")):
            errors["last_name"] = "This field is invalid"

        if not validate_phone_number(data.get("phone_number")):
            errors["phone_number"] = "This field is invalid"

        if not validate_national_code(data.get("national_code")):
            errors["national_code"] = "This field is invalid"

        if data.get("student_id") and not validate_student_id(data.get("student_id")):
            errors["student_id"] = "This field is invalid"

        if errors:
            raise serializers.ValidationError(errors)

        return data

    def update(self, instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.profile_completed = True
        instance.save()
        return instance


class ProfileRetrieveSerializer(serializers.ModelSerializer):
    has_team = serializers.SerializerMethodField()
    attachment_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "persian_first_name",
            "persian_last_name",
            "phone_number",
            "national_code",
            "university_name",
            "department_name",
            "student_id",
            "courses_list",
            "data_to_sponsor",
            "is_verified",
            "is_completed",
            "has_paid",
            "has_team",
            "attachment_url",
        ]

    def get_has_team(self, user):
        team = Team.objects.filter(members=user)
        return team.exists()

    def get_attachment_url(self, user):
        if hasattr(user, "attachment") and user.attachment.file:
            return user.attachment.file.url
        return None


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "persian_first_name",
            "persian_last_name",
            "university_name",
            "department_name",
        ]
        read_only_fields = fields


class UserAttachmentSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = UserAttachment
        fields = ["uploaded_at", "url"]

    def get_url(self, obj):
        return f"https://s3.ir-thr-at1.arvanstorage.ir/hardwar/{obj.file.name}"
