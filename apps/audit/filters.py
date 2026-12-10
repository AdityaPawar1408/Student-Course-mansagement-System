import django_filters

from apps.audit.models import AuditLog


class AuditLogFilter(django_filters.FilterSet):

    start_date = django_filters.IsoDateTimeFilter(
        field_name="created_at",
        lookup_expr="gte"
    )

    end_date = django_filters.IsoDateTimeFilter(
        field_name="created_at",
        lookup_expr="lte"
    )

    class Meta:

        model = AuditLog

        fields = [
            "action",
            "resource_type",
            "resource_id",
            "actor_id_snapshot",
        ]