from types import SimpleNamespace

from django.contrib.auth.models import AnonymousUser
from django.test import SimpleTestCase, TestCase
from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.test import APIRequestFactory

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.audit.services import AuditService
from common.exceptions import ConflictError, custom_exception_handler
from common.permissions import (
    IsAdmin,
    IsAdminOrStudentOwner,
    IsStudent,
)


class AuditServiceEdgeCaseTests(TestCase):
    """Verify audit persistence and metadata security."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            email="audit-edge-admin@example.com",
            password="TestOnlyAdmin@2026!",
        )

    def record_audit(self, actor=None, metadata=None):
        return AuditService.record(
            actor=actor,
            action=AuditLog.Action.CREATE,
            resource_type=AuditLog.Resource.COURSE,
            resource_id=101,
            metadata=metadata,
        )

    def test_01_audit_string_representation(self):
        audit = self.record_audit(actor=self.admin)

        self.assertEqual(
            str(audit),
            "CREATE - COURSE - 101",
        )

    def test_02_audit_without_actor(self):
        audit = self.record_audit(actor=None)

        audit.refresh_from_db()

        self.assertIsNone(audit.actor)
        self.assertIsNone(audit.actor_id_snapshot)
        self.assertEqual(audit.resource_id, 101)

    def test_03_audit_with_anonymous_actor(self):
        audit = self.record_audit(
            actor=AnonymousUser(),
        )

        audit.refresh_from_db()

        self.assertIsNone(audit.actor)
        self.assertIsNone(audit.actor_id_snapshot)

    def test_04_audit_with_authenticated_actor(self):
        audit = self.record_audit(actor=self.admin)

        audit.refresh_from_db()

        self.assertEqual(audit.actor_id, self.admin.pk)
        self.assertEqual(
            audit.actor_id_snapshot,
            self.admin.pk,
        )

    def test_05_actor_snapshot_preserved_after_deletion(self):
        actor_id = self.admin.pk

        audit = self.record_audit(actor=self.admin)

        self.admin.delete()

        audit.refresh_from_db()

        self.assertIsNone(audit.actor_id)
        self.assertEqual(
            audit.actor_id_snapshot,
            actor_id,
        )

        self.assertTrue(AuditLog.objects.filter(pk=audit.pk).exists())

    def test_06_sensitive_metadata_fields_are_filtered(self):
        metadata = {
            "course_id": 101,
            "changed_fields": ["course_name"],
            "password": "test-only-password",
            "access_token": "test-only-access-token",
            "refresh_token": "test-only-refresh-token",
            "email": "private@example.com",
            "phone": "9876543210",
            "unknown_field": "unexpected-value",
        }

        audit = self.record_audit(
            actor=self.admin,
            metadata=metadata,
        )

        audit.refresh_from_db()

        self.assertEqual(
            audit.metadata,
            {
                "course_id": 101,
                "changed_fields": ["course_name"],
            },
        )

        for field in (
            "password",
            "access_token",
            "refresh_token",
            "email",
            "phone",
            "unknown_field",
        ):
            with self.subTest(field=field):
                self.assertNotIn(field, audit.metadata)

    def test_07_empty_metadata(self):
        for metadata in (None, {}):
            with self.subTest(metadata=metadata):
                audit = self.record_audit(
                    actor=self.admin,
                    metadata=metadata,
                )

                audit.refresh_from_db()

                self.assertEqual(audit.metadata, {})


class ExceptionHandlerEdgeCaseTests(SimpleTestCase):
    """Verify standardized API error responses."""

    def test_08_list_based_validation_error(self):
        exception = ValidationError(["Invalid request data."])

        response = custom_exception_handler(
            exception,
            {},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(response.data["success"])

        self.assertEqual(
            response.data["status_code"],
            400,
        )

        self.assertEqual(
            response.data["error_code"],
            "bad_request",
        )

        self.assertEqual(
            response.data["message"],
            "Request validation failed.",
        )

        self.assertEqual(
            response.data["errors"],
            ["Invalid request data."],
        )

        self.assertEqual(
            set(response.data),
            {
                "success",
                "status_code",
                "error_code",
                "message",
                "errors",
            },
        )

    def test_09_dictionary_validation_error_preserved(self):
        exception = ValidationError({"email": ["Invalid email address."]})

        response = custom_exception_handler(
            exception,
            {},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(response.data["success"])

        self.assertEqual(
            response.data["email"],
            ["Invalid email address."],
        )

        self.assertEqual(
            response.data["errors"]["email"],
            ["Invalid email address."],
        )

        self.assertEqual(
            response.data["error_code"],
            "bad_request",
        )

    def test_10_unexpected_application_exception(self):
        exception = RuntimeError("Internal test-only diagnostic information")

        with self.assertLogs("scms", level="ERROR") as logs:
            response = custom_exception_handler(
                exception,
                {},
            )

        self.assertIsNone(response)

        self.assertTrue(
            any(
                "Unhandled API exception: RuntimeError" in message
                for message in logs.output
            )
        )

        self.assertNotIn(
            "Internal test-only diagnostic information",
            " ".join(logs.output),
        )

    def test_11_unmapped_http_error_status(self):
        class ServiceUnavailableError(APIException):
            status_code = 503
            default_detail = "Service temporarily unavailable."
            default_code = "service_unavailable"

        response = custom_exception_handler(
            ServiceUnavailableError(),
            {},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )

        self.assertFalse(response.data["success"])

        self.assertEqual(
            response.data["status_code"],
            503,
        )

        self.assertEqual(
            response.data["error_code"],
            "api_error",
        )

        self.assertEqual(
            response.data["message"],
            "An API error occurred.",
        )

        self.assertEqual(
            response.data["errors"]["detail"],
            "Service temporarily unavailable.",
        )

    def test_12_default_conflict_error(self):
        exception = ConflictError()

        self.assertEqual(
            exception.status_code,
            status.HTTP_409_CONFLICT,
        )

        self.assertEqual(
            exception.get_codes(),
            "conflict",
        )

        self.assertEqual(
            str(exception.detail),
            "The operation conflicts with the current resource state.",
        )

        response = custom_exception_handler(
            exception,
            {},
        )

        self.assertEqual(
            response.data["error_code"],
            "conflict",
        )

        self.assertEqual(
            response.data["status_code"],
            409,
        )


class PermissionEdgeCaseTests(SimpleTestCase):
    """Verify defensive role-based access control."""

    def setUp(self):
        self.factory = APIRequestFactory()

        self.permissions = (
            IsAdmin(),
            IsStudent(),
            IsAdminOrStudentOwner(),
        )

    def make_request(self, user):
        request = self.factory.get("/")
        request.user = user
        return request

    def test_13_inactive_users_are_denied(self):
        for role in (
            User.Role.ADMIN,
            User.Role.STUDENT,
        ):
            user = User(
                email="inactive@example.com",
                role=role,
                is_active=False,
            )

            request = self.make_request(user)

            for permission in self.permissions:
                with self.subTest(
                    role=role,
                    permission=type(permission).__name__,
                ):
                    self.assertFalse(
                        permission.has_permission(
                            request,
                            None,
                        )
                    )

    def test_14_anonymous_and_missing_users_are_denied(self):
        for user in (AnonymousUser(), None):
            request = self.make_request(user)

            for permission in self.permissions:
                with self.subTest(
                    user_type=type(user).__name__,
                    permission=type(permission).__name__,
                ):
                    self.assertFalse(
                        permission.has_permission(
                            request,
                            None,
                        )
                    )

    def test_15_unsupported_user_roles_are_denied(self):
        user = User(
            user_id=100,
            email="unsupported@example.com",
            role="UNKNOWN",
            is_active=True,
        )

        request = self.make_request(user)

        for permission in self.permissions:
            with self.subTest(
                permission=type(permission).__name__,
            ):
                self.assertFalse(
                    permission.has_permission(
                        request,
                        None,
                    )
                )

        student_record = SimpleNamespace(
            user_id=user.pk,
        )

        self.assertFalse(
            IsAdminOrStudentOwner().has_object_permission(
                request,
                None,
                student_record,
            )
        )

    def test_16_owner_permission_accepts_valid_roles(self):
        permission = IsAdminOrStudentOwner()

        for role in (
            User.Role.ADMIN,
            User.Role.STUDENT,
        ):
            with self.subTest(role=role):
                user = User(
                    email="valid-role@example.com",
                    role=role,
                    is_active=True,
                )

                request = self.make_request(user)

                self.assertTrue(
                    permission.has_permission(
                        request,
                        None,
                    )
                )
