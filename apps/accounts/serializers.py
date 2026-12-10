
from rest_framework import serializers
from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
)

from .models import User


class UserProfileSerializer(serializers.ModelSerializer):
    """Return safe user account information."""

    class Meta:
        model = User

        fields = (
            "user_id",
            "email",
            "role",
            "is_active",
            "date_joined",
        )

        read_only_fields = fields


class LoginSerializer(TokenObtainPairSerializer):
    """Authenticate a user and generate JWT tokens."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Non-sensitive custom token claim.
        token["role"] = user.role

        return token

    def validate(self, attrs):
        attrs["email"] = attrs["email"].strip().lower()

        data = super().validate(attrs)

        data["user"] = UserProfileSerializer(
            self.user
        ).data

        return data


class LoginResponseSerializer(serializers.Serializer):
    """Document the login API response."""

    access = serializers.CharField()

    refresh = serializers.CharField()

    user = UserProfileSerializer()


class LogoutSerializer(serializers.Serializer):
    """Validate the refresh token submitted for logout."""

    refresh = serializers.CharField(
        write_only=True,
        trim_whitespace=True,
    )


class MessageSerializer(serializers.Serializer):
    """Document simple API message responses."""

    message = serializers.CharField()
