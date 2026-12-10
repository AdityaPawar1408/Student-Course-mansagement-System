from django.conf import settings

from drf_spectacular.utils import extend_schema

from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated,
)
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from common.permissions import IsAdmin, IsStudent
from common.throttles import (
    LoginRateThrottle,
    TokenRefreshRateThrottle,
)

from .serializers import (
    LoginSerializer,
    LoginResponseSerializer,
    LogoutSerializer,
    MessageSerializer,
    UserProfileSerializer,
)


class LoginView(TokenObtainPairView):
    """Authenticate users using email and password."""

    serializer_class = LoginSerializer

    permission_classes = [AllowAny]

    throttle_classes = [LoginRateThrottle]

    @extend_schema(
        tags=["Authentication"],
        summary="Login using email and password",
        request=LoginSerializer,
        responses={
            200: LoginResponseSerializer,
            401: None,
            429: None,
        },
    )
    def post(self, request, *args, **kwargs):
        return super().post(
            request, *args, **kwargs
        )


class RefreshTokenView(TokenRefreshView):
    """Generate new tokens using a refresh token."""

    permission_classes = [AllowAny]

    throttle_classes = [TokenRefreshRateThrottle]

    @extend_schema(
        tags=["Authentication"],
        summary="Refresh JWT access token",
    )
    def post(self, request, *args, **kwargs):
        return super().post(
            request, *args, **kwargs
        )


class LogoutView(APIView):
    """Blacklist the current user's refresh token."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Authentication"],
        summary="Logout and blacklist refresh token",
        request=LogoutSerializer,
        responses={
            200: MessageSerializer,
            400: None,
            401: None,
        },
    )
    def post(self, request):
        serializer = LogoutSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        try:
            token = RefreshToken(
                serializer.validated_data["refresh"]
            )

            user_id_claim = settings.SIMPLE_JWT.get(
                "USER_ID_CLAIM",
                "user_id",
            )

            token_user_id = token.get(user_id_claim)

            if str(token_user_id) != str(request.user.pk):
                raise ValidationError({
                    "refresh": (
                        "This refresh token does not "
                        "belong to the authenticated user."
                    )
                })

            token.blacklist()

        except TokenError:
            raise ValidationError({
                "refresh": (
                    "Invalid, expired or already "
                    "blacklisted refresh token."
                )
            })

        return Response(
            {"message": "Logout successful."},
            status=status.HTTP_200_OK,
        )


class CurrentUserView(APIView):
    """Return the authenticated user's account details."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Authentication"],
        summary="Get current user profile",
        responses={200: UserProfileSerializer},
    )
    def get(self, request):
        serializer = UserProfileSerializer(
            request.user
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )


class AdminAccessView(APIView):
    """Development endpoint for testing ADMIN permissions."""

    permission_classes = [
        IsAuthenticated,
        IsAdmin,
    ]

    @extend_schema(
        tags=["Authorization"],
        summary="Test administrator access",
        responses={
            200: MessageSerializer,
            401: None,
            403: None,
        },
    )
    def get(self, request):
        return Response({
            "message": "Administrator access granted."
        })


class StudentAccessView(APIView):
    """Development endpoint for testing STUDENT permissions."""

    permission_classes = [
        IsAuthenticated,
        IsStudent,
    ]

    @extend_schema(
        tags=["Authorization"],
        summary="Test student access",
        responses={
            200: MessageSerializer,
            401: None,
            403: None,
        },
    )
    def get(self, request):
        return Response({
            "message": "Student access granted."
        })
