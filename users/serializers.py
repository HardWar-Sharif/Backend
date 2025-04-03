from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate
from rest_framework_simplejwt.tokens import AccessToken
from users.models import VerificationCode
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

User = get_user_model()


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    token = serializers.SerializerMethodField()
    verificationCode = serializers.IntegerField(required=True)

    class Meta:
        model = User
        fields = ["email", "password", "token", "verificationCode"]

    def validate(self, data):
        email = data.get("email")
        verificationCode = data.get("verificationCode")
        try:
            code = VerificationCode.objects.get(email=email)
            if code.updated_at < now() - timedelta(minutes=15):
                raise serializers.ValidationError("Verification code has expired")
            if code.verificationCode != verificationCode:
                raise serializers.ValidationError("Invalid verification code")
        except:
            raise serializers.ValidationError(
                "Try to get the verification code before signup"
            )
        return data

    def create(self, validated_data):
        email = validated_data.get("email")
        user = User.objects.create_user(
            email=email,
            password=validated_data["password"],
        )
        return user

    def get_token(self, user):
        access = AccessToken.for_user(user)
        return str(access)


class VerificationCodeSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)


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
            return {"email": user.email, "token": str(access)}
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
