
from django.conf import settings
from django.urls import path

from .views import (
    LoginView,
    RefreshTokenView,
    LogoutView,
    CurrentUserView,
    AdminAccessView,
    StudentAccessView,
)


app_name = "accounts"


urlpatterns = [
    path(
        "login/",
        LoginView.as_view(),
        name="login",
    ),

    path(
        "refresh/",
        RefreshTokenView.as_view(),
        name="refresh",
    ),

    path(
        "logout/",
        LogoutView.as_view(),
        name="logout",
    ),

    path(
        "me/",
        CurrentUserView.as_view(),
        name="me",
    ),
]


# Development-only permission testing endpoints.
if settings.DEBUG:
    urlpatterns += [
        path(
            "test/admin/",
            AdminAccessView.as_view(),
            name="admin-access",
        ),

        path(
            "test/student/",
            StudentAccessView.as_view(),
            name="student-access",
        ),
    ]
