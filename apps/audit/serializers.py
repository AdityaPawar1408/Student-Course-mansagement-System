from rest_framework import serializers

from apps.audit.models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):

    class Meta:

        model = AuditLog

        fields = [
            "audit_id",
            "actor_id_snapshot",
            "action",
            "resource_type",
            "resource_id",
            "metadata",
            "created_at",
        ]

        read_only_fields = fields