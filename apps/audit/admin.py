from django.contrib import admin

from apps.audit.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = [
        "audit_id",
        "actor_id_snapshot",
        "action",
        "resource_type",
        "resource_id",
        "created_at",
    ]

    list_filter = [
        "action",
        "resource_type",
        "created_at",
    ]

    search_fields = [
        "=resource_id",
        "=actor_id_snapshot",
    ]

    readonly_fields = [
        "audit_id",
        "actor",
        "actor_id_snapshot",
        "action",
        "resource_type",
        "resource_id",
        "metadata",
        "created_at",
    ]

    ordering = ["-created_at"]

    list_per_page = 25

    actions = None

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return (
            request.user.is_active
            and request.user.is_admin
        )