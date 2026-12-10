from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import filters, viewsets
from rest_framework.permissions import IsAuthenticated

from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
)

from apps.audit.models import AuditLog
from apps.audit.serializers import AuditLogSerializer
from apps.audit.filters import AuditLogFilter

from common.permissions import IsAdmin


@extend_schema_view(
    list=extend_schema(
        tags=["Audit Logs"],
        summary="List administrative audit records"
    ),
    retrieve=extend_schema(
        tags=["Audit Logs"],
        summary="Retrieve an audit record"
    )
)
class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = AuditLog.objects.all()

    serializer_class = AuditLogSerializer

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    filter_backends = [
        DjangoFilterBackend,
        filters.OrderingFilter,
    ]

    filterset_class = AuditLogFilter

    ordering_fields = [
        "created_at",
        "audit_id",
        "action",
        "resource_type",
    ]

    ordering = [
        "-created_at",
        "-audit_id"
    ]