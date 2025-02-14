from rest_framework import serializers
from django.contrib.auth import get_user_model, authenticate
from rest_framework_simplejwt.tokens import AccessToken
from users.models import VerificationCode
from django.utils.timezone import now
from datetime import timedelta

User = get_user_model()


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    token = serializers.SerializerMethodField()
    verificationCode = serializers.IntegerField(read_only=True, required=True)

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
        user = User.objects.create_user(
            email=validated_data.get("email"),
            password=validated_data["password"],
        )
        return user

    def get_token(self, user):
        access = AccessToken.for_user(user)
        return str(access)


class VerificationCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = VerificationCode
        fields = "email"


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")

        try:
            User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("User does not exist")
        user = authenticate(email=email, password=password)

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
            "data_to_sponsor",
        ]

        extra_kwargs = {
            field: {"required": False if field == "student_id" else True}
            for field in fields
        }

    def validate(self, data):
        if (
            data.get("university_name") == "SUT"
            and data.get("department_name") == "CE"
            and not data.get("student_id")
        ):
            raise serializers.ValidationError({"student_id": "This field is required"})
        return data

    def update(self, instance, validated_data):
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.profile_completed = True
        instance.save()
        return instance
