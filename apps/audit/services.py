from apps.audit.models import AuditLog


class AuditService:

    ALLOWED_METADATA_FIELDS = {
        "changed_fields",
        "old_course_id",
        "new_course_id",
        "course_id",
        "student_ids",
        "requested_count",
        "updated_count",
        "unchanged_count",
        "old_is_active",
        "new_is_active",
        "mode",
    }

    @staticmethod
    def record(
        *,
        actor,
        action,
        resource_type,
        resource_id=None,
        metadata=None
    ):

        safe_metadata = {
            key: value
            for key, value in (metadata or {}).items()
            if key in AuditService.ALLOWED_METADATA_FIELDS
        }

        actor_id = None

        if actor is not None and actor.is_authenticated:
            actor_id = actor.pk
        else:
            actor = None

        return AuditLog.objects.create(
            actor=actor,
            actor_id_snapshot=actor_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            metadata=safe_metadata
        )