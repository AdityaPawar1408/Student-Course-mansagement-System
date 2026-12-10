
from rest_framework.permissions import BasePermission

from apps.accounts.models import User


class IsAdmin(BasePermission):
    """Allow access only to authenticated ADMIN users."""

    message = "Administrator access is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and request.user.role == User.Role.ADMIN
        )


class IsStudent(BasePermission):
    """Allow access only to authenticated STUDENT users."""

    message = "Student access is required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and request.user.role == User.Role.STUDENT
        )


class IsAdminOrStudentOwner(BasePermission):
    """
    Allow administrators to access any student profile.

    Students can access only their own profile.
    """

    message = (
        "You do not have permission to access "
        "this student record."
    )

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and request.user.role in (
                User.Role.ADMIN,
                User.Role.STUDENT,
            )
        )

    def has_object_permission(
        self, request, view, obj
    ):
        if request.user.role == User.Role.ADMIN:
            return True

        return (
            request.user.role == User.Role.STUDENT
            and obj.user_id == request.user.pk
        )
