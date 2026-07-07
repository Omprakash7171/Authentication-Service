from rest_framework import serializers
from .models import User
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken

from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.core.mail import send_mail

from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str

from .tokens import email_verification_token

class RegisterSerializer(serializers.ModelSerializer):
    
    password = serializers.CharField(
        write_only = True
    )

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "password"
        ]
    
    def create(self, validated_data):
        user = User.objects.create_user(
            **validated_data
        )

        uid = urlsafe_base64_encode(force_bytes(user.pk))

        token = email_verification_token.make_token(user)

        verification_link = (
            f"http://127.0.0.1:8000/api/verify-email/"
            f"?uid={uid}&token={token}"
        )

        send_mail(
            subject="Verify your email",
            message=f"Click the link below to verify your account:\n\n{verification_link}",
            from_email=None,
            recipient_list=[user.email],
        )

        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(
        write_only = True
    )

    def validate(self, data):
        email = data["email"]
        password = data["password"]

        user = authenticate(
            email = email,
            password = password
        )

        if not user:
            raise serializers.ValidationError(
                "Invalid credentials"
            )
        if not user.is_verified:
            raise serializers.ValidationError(
                "Please verify your email before logging in."
        )

        refresh = RefreshToken.for_user(user)

        return {
            "email" : user.email,
            "access" : str (
                refresh.access_token
            ),
            "refresh" : str(refresh)
        }


class ProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "first_name",
            "last_name",
            "is_verified"
        ]

        read_only_fields = [
            "email",
            "is_verified"
        ]


class ChangePasswordSerializer(serializers.Serializer):

    old_password = serializers.CharField(
        write_only=True
    )

    new_password = serializers.CharField(
        write_only=True
    )


    def validate(self, data):

        user = self.context["request"].user


        if not user.check_password(
            data["old_password"]
        ):
            raise serializers.ValidationError(
                "Old password is incorrect"
            )


        return data


    def save(self):

        user = self.context["request"].user

        user.set_password(
            self.validated_data["new_password"]
        )

        user.save()

        return user




class LogoutSerializer(serializers.Serializer):

    refresh = serializers.CharField()


    def validate(self, data):

        self.token = data["refresh"]

        return data


    def save(self):

        token = RefreshToken(self.token)

        token.blacklist()

class PasswordResetSerializer(serializers.Serializer):

    email = serializers.EmailField()

    def validate_email(self, value):

        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError(
                "User with this email does not exist."
            )

        return value

    def save(self):

        user = User.objects.get(
            email=self.validated_data["email"]
        )

        uid = urlsafe_base64_encode(force_bytes(user.pk))

        token = PasswordResetTokenGenerator().make_token(user)

        reset_link = (
            f"http://127.0.0.1:8000/api/password-reset-confirm/"
            f"?uid={uid}&token={token}"
        )

        send_mail(
            subject="Password Reset",
            message=f"Reset your password:\n\n{reset_link}",
            from_email=None,
            recipient_list=[user.email],
        )

class PasswordResetConfirmSerializer(serializers.Serializer):

    uid = serializers.CharField()

    token = serializers.CharField()

    new_password = serializers.CharField(write_only=True)

    def validate(self, attrs):

        try:
            user_id = force_str(
                urlsafe_base64_decode(attrs["uid"])
            )

            user = User.objects.get(pk=user_id)

        except Exception:
            raise serializers.ValidationError(
                "Invalid UID."
            )

        if not PasswordResetTokenGenerator().check_token(
            user,
            attrs["token"]
        ):
            raise serializers.ValidationError(
                "Invalid or expired token."
            )

        attrs["user"] = user

        return attrs

    def save(self):

        user = self.validated_data["user"]

        user.set_password(
            self.validated_data["new_password"]
        )

        user.save()

