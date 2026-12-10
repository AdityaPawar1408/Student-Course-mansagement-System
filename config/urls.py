
from django.contrib import admin
from django.urls import include, path

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)


admin.site.site_header = (
    "Student and Course Management"
)

admin.site.site_title = "SCMS Admin"

admin.site.index_title = "Administration Dashboard"


urlpatterns = [
    # Django Administration
    path(
        "admin/",
        admin.site.urls,
    ),

    # Authentication APIs
    path(
        "api/v1/auth/",
        include("apps.accounts.urls"),
    ),

    # OpenAPI Schema
    path(
        "api/schema/",
        SpectacularAPIView.as_view(),
        name="schema",
    ),

    # Swagger UI
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(
            url_name="schema"
        ),
        name="swagger-ui",
    ),

    # ReDoc Documentation
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(
            url_name="schema"
        ),
        name="redoc",
    ),
]
