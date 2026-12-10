from django.conf import settings
from django.db import models


class AuditLog(models.Model):

    class Action(models.TextChoices):

        CREATE = "CREATE", "Create"
        UPDATE = "UPDATE", "Update"
        DELETE = "DELETE", "Delete"
        ACTIVATE = "ACTIVATE", "Activate"
        DEACTIVATE = "DEACTIVATE", "Deactivate"
        REASSIGN = "REASSIGN", "Reassign"
        BULK_REASSIGN = "BULK_REASSIGN", "Bulk Reassign"

    class Resource(models.TextChoices):

        STUDENT = "STUDENT", "Student"
        COURSE = "COURSE", "Course"

    audit_id = models.BigAutoField(
        primary_key=True
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs"
    )

    actor_id_snapshot = models.PositiveBigIntegerField(
        null=True,
        blank=True
    )

    action = models.CharField(
        max_length=30,
        choices=Action.choices
    )

    resource_type = models.CharField(
        max_length=30,
        choices=Resource.choices
    )

    resource_id = models.PositiveBigIntegerField(
        null=True,
        blank=True
    )

    metadata = models.JSONField(
        default=dict,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        db_table = "audit_logs"

        ordering = [
            "-created_at",
            "-audit_id"
        ]

        indexes = [
            models.Index(
                fields=["resource_type", "resource_id"],
                name="audit_resource_idx"
            ),
            models.Index(
                fields=["action", "created_at"],
                name="audit_action_time_idx"
            ),
            models.Index(
                fields=["created_at"],
                name="audit_created_idx"
            ),
        ]

        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"

    def __str__(self):

        return (
            f"{self.action} - "
            f"{self.resource_type} - "
            f"{self.resource_id}"
        )