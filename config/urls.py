from django.contrib import admin
from django.urls import include, path

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)


admin.site.site_header = "Student and Course Management"
admin.site.site_title = "SCMS Admin"
admin.site.index_title = "Administration Dashboard"


urlpatterns = [
    path("admin/", admin.site.urls),

    # Authentication APIs
    path(
        "api/v1/auth/",
        include("apps.accounts.urls")
    ),

    # Course Management APIs
    path(
        "api/v1/courses/",
        include("apps.courses.urls")
    ),

    path(
    "api/v1/students/",
    include("apps.students.urls")
    ),

    path(
    "api/v1/audit-logs/",
    include("apps.audit.urls")
    ),

    path(
    "api/v1/dashboard/",
    include("apps.dashboard.urls")
    ),

    # API Documentation
    path(
        "api/schema/",
        SpectacularAPIView.as_view(),
        name="schema"
    ),

    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(
            url_name="schema"
        ),
        name="swagger-ui"
    ),

    path(
        "api/redoc/",
        SpectacularRedocView.as_view(
            url_name="schema"
        ),
        name="redoc"
    ),
]