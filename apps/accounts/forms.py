from django.contrib.auth.forms import (
    BaseUserCreationForm,
    UserChangeForm,
)

from .models import User


class CustomUserCreationForm(BaseUserCreationForm):
    """Form for creating users with hashed passwords."""

    class Meta:
        model = User
        fields = ("email", "role")


class CustomUserChangeForm(UserChangeForm):
    """Form for updating existing users."""

    class Meta:
        model = User
        fields = "__all__"
