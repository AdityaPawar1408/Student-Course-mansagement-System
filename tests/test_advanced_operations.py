
from unittest.mock import patch

from django.core.cache import cache
from django.db import IntegrityError
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
)

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.audit.services import AuditService
from apps.courses.models import Course
from apps.students.models import Student


class AdvancedOperationsTests(APITestCase):

    # ==========================================
    # TEST DATABASE FIXTURES
    # ==========================================

    @classmethod
    def setUpTestData(cls):

        cls.admin = User.objects.create_superuser(
            email="advanced-admin@example.com",
            password="AdminSecure@2026!"
        )

        cls.user1 = User.objects.create_user(
            email="advanced-student1@example.com",
            password="StudentSecure@2026!",
            role=User.Role.STUDENT
        )

        cls.user2 = User.objects.create_user(
            email="advanced-student2@example.com",
            password="StudentSecure@2026!",
            role=User.Role.STUDENT
        )

        cls.python_course = Course.objects.create(
            course_name="Python Programming",
            course_code="PY101",
            course_duration=3
        )

        cls.data_course = Course.objects.create(
            course_name="Data Science",
            course_code="DS101",
            course_duration=6
        )

        cls.ai_course = Course.objects.create(
            course_name="Artificial Intelligence",
            course_code="AI101",
            course_duration=6
        )

        cls.student1 = Student.objects.create(
            user=cls.user1,
            course=cls.python_course,
            roll_number="ADV001",
            full_name="Amit Patil",
            phone="9876543210"
        )

        cls.student2 = Student.objects.create(
            user=cls.user2,
            course=cls.data_course,
            roll_number="ADV002",
            full_name="Rahul Sharma",
            phone="9123456789"
        )

    def setUp(self):

        cache.clear()

        self.student_list_url = reverse(
            "students:student-list"
        )

        self.student_detail_url = reverse(
            "students:student-detail",
            args=[self.student1.pk]
        )

        self.activate_url = reverse(
            "students:student-activate",
            args=[self.student1.pk]
        )

        self.deactivate_url = reverse(
            "students:student-deactivate",
            args=[self.student1.pk]
        )

        self.bulk_url = reverse(
            "students:student-bulk-reassign"
        )

        self.me_url = reverse(
            "students:student-me"
        )

        self.audit_url = reverse(
            "audit:audit-log-list"
        )

        self.login_url = reverse(
            "accounts:login"
        )

        self.refresh_url = reverse(
            "accounts:refresh"
        )

        self.course_list_url = reverse(
            "courses:course-list"
        )

        self.valid_student = {
            "roll_number": "ADV003",
            "full_name": "New Student",
            "email": "advanced-new@example.com",
            "password": "UniqueSecure@2026!",
            "phone": "9876543210",
            "course_id": self.python_course.pk
        }

        self.authenticate(self.admin)

    # ==========================================
    # HELPER METHODS
    # ==========================================

    def authenticate(self, user):

        refresh = RefreshToken.for_user(user)

        self.client.credentials(
            HTTP_AUTHORIZATION=(
                f"Bearer {refresh.access_token}"
            )
        )

        return refresh

    def use_access_token(self, token):

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

    def bulk_payload(self):

        return {
            "student_ids": [
                self.student1.pk,
                self.student2.pk
            ],
            "course_id": self.ai_course.pk
        }

    def create_audit_record(self):

        return AuditService.record(
            actor=self.admin,
            action=AuditLog.Action.UPDATE,
            resource_type=AuditLog.Resource.STUDENT,
            resource_id=self.student1.pk,
            metadata={
                "changed_fields": ["phone"]
            }
        )

    # ==========================================
    # CATEGORY 1:
    # ACCOUNT ACTIVATION / DEACTIVATION
    # 6 TESTS
    # ==========================================

    def test_01_admin_can_deactivate_student(self):

        response = self.client.post(
            self.deactivate_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.user1.refresh_from_db()

        self.assertFalse(self.user1.is_active)
        self.assertFalse(response.data["is_active"])

        self.assertTrue(
            Student.objects.filter(
                pk=self.student1.pk
            ).exists()
        )

    def test_02_admin_can_activate_student(self):

        self.user1.is_active = False

        self.user1.save(
            update_fields=["is_active"]
        )

        response = self.client.post(
            self.activate_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.user1.refresh_from_db()

        self.assertTrue(self.user1.is_active)
        self.assertTrue(response.data["is_active"])

    def test_03_deactivated_student_cannot_login(self):

        response = self.client.post(
            self.deactivate_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.client.credentials()

        response = self.client.post(
            self.login_url,
            {
                "email": self.user1.email,
                "password": "StudentSecure@2026!"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_04_reactivated_student_can_login(self):

        response = self.client.post(
            self.deactivate_url
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.post(
            self.activate_url
        )

        self.assertEqual(response.status_code, 200)

        self.client.credentials()

        response = self.client.post(
            self.login_url,
            {
                "email": self.user1.email,
                "password": "StudentSecure@2026!"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)

    def test_05_student_cannot_activate_account(self):

        self.authenticate(self.user1)

        response = self.client.post(
            self.activate_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_06_student_cannot_deactivate_account(self):

        self.authenticate(self.user1)

        response = self.client.post(
            self.deactivate_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.user1.refresh_from_db()

        self.assertTrue(self.user1.is_active)

    # ==========================================
    # CATEGORY 2:
    # ADVANCED DELETION MODES
    # 5 TESTS
    # ==========================================

    def test_07_permanent_deletion_removes_account(self):

        response = self.client.delete(
            self.student_detail_url + "?mode=permanent"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Student.objects.filter(
                pk=self.student1.pk
            ).exists()
        )

        self.assertFalse(
            User.objects.filter(
                pk=self.user1.pk
            ).exists()
        )

        self.assertTrue(
            Course.objects.filter(
                pk=self.python_course.pk
            ).exists()
        )

    def test_08_deactivate_deletion_preserves_records(self):

        response = self.client.delete(
            self.student_detail_url + "?mode=deactivate"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.user1.refresh_from_db()

        self.assertFalse(self.user1.is_active)

        self.assertTrue(
            Student.objects.filter(
                pk=self.student1.pk
            ).exists()
        )

        self.assertEqual(
            self.python_course.students.count(),
            1
        )

    def test_09_restricted_deletion_rejected(self):

        response = self.client.delete(
            self.student_detail_url + "?mode=restrict"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.assertTrue(
            Student.objects.filter(
                pk=self.student1.pk
            ).exists()
        )

        self.user1.refresh_from_db()

        self.assertTrue(self.user1.is_active)

        self.assertFalse(
            AuditLog.objects.filter(
                action=AuditLog.Action.DELETE,
                resource_id=self.student1.pk
            ).exists()
        )

    def test_10_invalid_deletion_mode_rejected(self):

        response = self.client.delete(
            self.student_detail_url + "?mode=invalid"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("mode", response.data)

        self.assertTrue(
            Student.objects.filter(
                pk=self.student1.pk
            ).exists()
        )

    def test_11_privileged_account_deletion_blocked(self):

        self.user1.is_staff = True

        self.user1.save(
            update_fields=["is_staff"]
        )

        response = self.client.delete(
            self.student_detail_url + "?mode=permanent"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.assertTrue(
            User.objects.filter(
                pk=self.user1.pk
            ).exists()
        )

        self.assertTrue(
            Student.objects.filter(
                pk=self.student1.pk
            ).exists()
        )

    # ==========================================
    # CATEGORY 3:
    # BULK COURSE REASSIGNMENT
    # 8 TESTS
    # ==========================================

    def test_12_bulk_reassignment_successful(self):

        response = self.client.post(
            self.bulk_url,
            self.bulk_payload(),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.student1.refresh_from_db()
        self.student2.refresh_from_db()

        self.assertEqual(
            self.student1.course_id,
            self.ai_course.pk
        )

        self.assertEqual(
            self.student2.course_id,
            self.ai_course.pk
        )

        self.assertEqual(
            response.data["updated_count"],
            2
        )

        self.assertEqual(
            response.data["unchanged_count"],
            0
        )

        self.assertEqual(
            self.ai_course.students.count(),
            2
        )

    def test_13_bulk_reassignment_counts_unchanged(self):

        self.student1.course = self.ai_course

        self.student1.save(
            update_fields=["course"]
        )

        response = self.client.post(
            self.bulk_url,
            self.bulk_payload(),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["requested_count"],
            2
        )

        self.assertEqual(
            response.data["updated_count"],
            1
        )

        self.assertEqual(
            response.data["unchanged_count"],
            1
        )

    def test_14_bulk_reassignment_missing_student(self):

        payload = {
            "student_ids": [
                self.student1.pk,
                999999
            ],
            "course_id": self.ai_course.pk
        }

        response = self.client.post(
            self.bulk_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.student1.refresh_from_db()

        self.assertEqual(
            self.student1.course_id,
            self.python_course.pk
        )

    def test_15_bulk_reassignment_duplicate_ids(self):

        payload = {
            "student_ids": [
                self.student1.pk,
                self.student1.pk
            ],
            "course_id": self.ai_course.pk
        }

        response = self.client.post(
            self.bulk_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "student_ids",
            response.data
        )

    def test_16_bulk_reassignment_empty_list(self):

        response = self.client.post(
            self.bulk_url,
            {
                "student_ids": [],
                "course_id": self.ai_course.pk
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_17_bulk_reassignment_invalid_course(self):

        payload = self.bulk_payload()
        payload["course_id"] = 999999

        response = self.client.post(
            self.bulk_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("course_id", response.data)

    def test_18_bulk_reassignment_batch_limit(self):

        response = self.client.post(
            self.bulk_url,
            {
                "student_ids": list(range(1, 102)),
                "course_id": self.ai_course.pk
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn(
            "student_ids",
            response.data
        )

    def test_19_student_cannot_bulk_reassign(self):

        self.authenticate(self.user1)

        response = self.client.post(
            self.bulk_url,
            self.bulk_payload(),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.student1.refresh_from_db()
        self.student2.refresh_from_db()

        self.assertEqual(
            self.student1.course_id,
            self.python_course.pk
        )

        self.assertEqual(
            self.student2.course_id,
            self.data_course.pk
        )

    # ==========================================
    # CATEGORY 4:
    # AUDIT LOGGING AND PERMISSIONS
    # 10 TESTS
    # ==========================================

    def test_20_student_creation_generates_audit(self):

        response = self.client.post(
            self.student_list_url,
            self.valid_student,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        audit = AuditLog.objects.get(
            action=AuditLog.Action.CREATE,
            resource_type=AuditLog.Resource.STUDENT,
            resource_id=response.data["student_id"]
        )

        self.assertEqual(
            audit.actor_id_snapshot,
            self.admin.pk
        )

        self.assertEqual(
            audit.metadata["course_id"],
            self.python_course.pk
        )

    def test_21_student_update_generates_audit(self):

        response = self.client.patch(
            self.student_detail_url,
            {"phone": "9999999999"},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        audit = AuditLog.objects.get(
            action=AuditLog.Action.UPDATE,
            resource_type=AuditLog.Resource.STUDENT,
            resource_id=self.student1.pk
        )

        self.assertIn(
            "phone",
            audit.metadata["changed_fields"]
        )

    def test_22_course_reassignment_audit_metadata(self):

        response = self.client.patch(
            self.student_detail_url,
            {"course_id": self.ai_course.pk},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        audit = AuditLog.objects.get(
            action=AuditLog.Action.REASSIGN,
            resource_type=AuditLog.Resource.STUDENT,
            resource_id=self.student1.pk
        )

        self.assertEqual(
            audit.metadata["old_course_id"],
            self.python_course.pk
        )

        self.assertEqual(
            audit.metadata["new_course_id"],
            self.ai_course.pk
        )

    def test_23_deleted_student_audit_is_preserved(self):

        student_id = self.student1.pk

        response = self.client.delete(
            self.student_detail_url
        )

        self.assertEqual(response.status_code, 204)

        self.assertFalse(
            Student.objects.filter(
                pk=student_id
            ).exists()
        )

        self.assertTrue(
            AuditLog.objects.filter(
                action=AuditLog.Action.DELETE,
                resource_type=AuditLog.Resource.STUDENT,
                resource_id=student_id
            ).exists()
        )

    def test_24_course_crud_generates_audit_records(self):

        response = self.client.post(
            self.course_list_url,
            {
                "course_name": "Machine Learning",
                "course_code": "ML101",
                "course_duration": 6
            },
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        course_id = response.data["course_id"]

        detail_url = reverse(
            "courses:course-detail",
            args=[course_id]
        )

        response = self.client.patch(
            detail_url,
            {"course_duration": 8},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.delete(detail_url)

        self.assertEqual(response.status_code, 204)

        actions = set(
            AuditLog.objects.filter(
                resource_type=AuditLog.Resource.COURSE,
                resource_id=course_id
            ).values_list(
                "action",
                flat=True
            )
        )

        self.assertEqual(
            actions,
            {
                AuditLog.Action.CREATE,
                AuditLog.Action.UPDATE,
                AuditLog.Action.DELETE
            }
        )

    def test_25_bulk_reassignment_generates_audit(self):

        response = self.client.post(
            self.bulk_url,
            self.bulk_payload(),
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        audit = AuditLog.objects.get(
            action=AuditLog.Action.BULK_REASSIGN
        )

        self.assertEqual(
            audit.metadata["updated_count"],
            2
        )

        self.assertEqual(
            audit.metadata["course_id"],
            self.ai_course.pk
        )

        self.assertEqual(
            set(audit.metadata["student_ids"]),
            {
                self.student1.pk,
                self.student2.pk
            }
        )

    def test_26_admin_can_read_and_filter_audit_logs(self):

        audit = self.create_audit_record()

        AuditService.record(
            actor=self.admin,
            action=AuditLog.Action.CREATE,
            resource_type=AuditLog.Resource.COURSE,
            resource_id=self.ai_course.pk
        )

        response = self.client.get(
            self.audit_url,
            {
                "action": "UPDATE",
                "resource_type": "STUDENT"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["audit_id"],
            audit.pk
        )

        detail_url = reverse(
            "audit:audit-log-detail",
            args=[audit.pk]
        )

        response = self.client.get(detail_url)

        self.assertEqual(response.status_code, 200)

    def test_27_student_cannot_access_audit_logs(self):

        audit = self.create_audit_record()

        self.authenticate(self.user1)

        response = self.client.get(self.audit_url)

        self.assertEqual(response.status_code, 403)

        detail_url = reverse(
            "audit:audit-log-detail",
            args=[audit.pk]
        )

        response = self.client.get(detail_url)

        self.assertEqual(response.status_code, 403)

    def test_28_audit_api_is_read_only(self):

        audit = self.create_audit_record()

        detail_url = reverse(
            "audit:audit-log-detail",
            args=[audit.pk]
        )

        response = self.client.post(
            self.audit_url,
            {},
            format="json"
        )

        self.assertEqual(response.status_code, 405)

        response = self.client.patch(
            detail_url,
            {"action": "DELETE"},
            format="json"
        )

        self.assertEqual(response.status_code, 405)

        response = self.client.delete(detail_url)

        self.assertEqual(response.status_code, 405)

        audit.refresh_from_db()

        self.assertEqual(
            audit.action,
            AuditLog.Action.UPDATE
        )

    def test_29_audit_metadata_excludes_sensitive_data(self):

        audit = AuditService.record(
            actor=self.admin,
            action=AuditLog.Action.UPDATE,
            resource_type=AuditLog.Resource.STUDENT,
            resource_id=self.student1.pk,
            metadata={
                "changed_fields": ["phone"],
                "password": "NeverStoreThisPassword",
                "access": "fake-access-token",
                "refresh": "fake-refresh-token",
                "secret_key": "fake-secret-key"
            }
        )

        self.assertEqual(
            audit.metadata,
            {"changed_fields": ["phone"]}
        )

        response = self.client.patch(
            self.student_detail_url,
            {"password": "NewSecurePassword@2026!"},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        for metadata in AuditLog.objects.values_list(
            "metadata",
            flat=True
        ):

            self.assertNotIn(
                "NewSecurePassword@2026!",
                str(metadata)
            )

    # ==========================================
    # CATEGORY 5:
    # STANDARDIZED EXCEPTION HANDLING
    # 4 TESTS
    # ==========================================

    def test_30_standardized_validation_error(self):

        payload = {
            **self.valid_student,
            "phone": "invalid"
        }

        response = self.client.post(
            self.student_list_url,
            payload,
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.assertFalse(response.data["success"])

        self.assertEqual(
            response.data["status_code"],
            400
        )

        self.assertEqual(
            response.data["error_code"],
            "bad_request"
        )

        self.assertIn(
            "phone",
            response.data["errors"]
        )

        # Backward compatibility
        self.assertIn("phone", response.data)

    def test_31_standardized_unauthorized_error(self):

        self.client.credentials()

        response = self.client.get(
            self.student_list_url
        )

        self.assertEqual(response.status_code, 401)

        self.assertFalse(response.data["success"])

        self.assertEqual(
            response.data["error_code"],
            "authentication_failed"
        )

        self.assertIn("detail", response.data)

    def test_32_standardized_forbidden_error(self):

        self.authenticate(self.user1)

        response = self.client.get(
            self.student_list_url
        )

        self.assertEqual(response.status_code, 403)

        self.assertFalse(response.data["success"])

        self.assertEqual(
            response.data["error_code"],
            "permission_denied"
        )

    def test_33_standardized_conflict_error(self):

        response = self.client.delete(
            self.student_detail_url + "?mode=restrict"
        )

        self.assertEqual(response.status_code, 409)

        self.assertFalse(response.data["success"])

        self.assertEqual(
            response.data["error_code"],
            "conflict"
        )

        self.assertIn("errors", response.data)
        self.assertIn("detail", response.data)

    # ==========================================
    # CATEGORY 6:
    # TRANSACTION ROLLBACK AND TOKEN SECURITY
    # 7 TESTS
    # ==========================================

    def test_34_registration_rolls_back_on_audit_failure(self):

        initial_users = User.objects.count()
        initial_students = Student.objects.count()
        initial_audits = AuditLog.objects.count()

        def fail_after_registration(**kwargs):

            self.assertTrue(
                User.objects.filter(
                    email="advanced-new@example.com"
                ).exists()
            )

            self.assertTrue(
                Student.objects.filter(
                    roll_number="ADV003"
                ).exists()
            )

            raise IntegrityError(
                "Simulated audit insertion failure"
            )

        self.client.raise_request_exception = False

        with patch(
            "apps.students.views.AuditService.record",
            side_effect=fail_after_registration
        ):

            response = self.client.post(
                self.student_list_url,
                self.valid_student,
                format="json"
            )

        self.assertEqual(response.status_code, 500)

        self.assertEqual(
            User.objects.count(),
            initial_users
        )

        self.assertEqual(
            Student.objects.count(),
            initial_students
        )

        self.assertEqual(
            AuditLog.objects.count(),
            initial_audits
        )

    def test_35_bulk_reassignment_rolls_back_on_audit_failure(self):

        initial_audits = AuditLog.objects.count()

        def fail_after_reassignment(**kwargs):

            self.assertEqual(
                Student.objects.filter(
                    course=self.ai_course
                ).count(),
                2
            )

            raise IntegrityError(
                "Simulated bulk audit failure"
            )

        with patch(
            "apps.students.views.AuditService.record",
            side_effect=fail_after_reassignment
        ):

            response = self.client.post(
                self.bulk_url,
                self.bulk_payload(),
                format="json"
            )

        self.assertEqual(response.status_code, 409)

        self.student1.refresh_from_db()
        self.student2.refresh_from_db()

        self.assertEqual(
            self.student1.course_id,
            self.python_course.pk
        )

        self.assertEqual(
            self.student2.course_id,
            self.data_course.pk
        )

        self.assertEqual(
            AuditLog.objects.count(),
            initial_audits
        )

    def test_36_deletion_rolls_back_on_audit_failure(self):

        student_id = self.student1.pk
        user_id = self.user1.pk

        def fail_after_deletion(**kwargs):

            self.assertFalse(
                Student.objects.filter(
                    pk=student_id
                ).exists()
            )

            self.assertFalse(
                User.objects.filter(
                    pk=user_id
                ).exists()
            )

            raise IntegrityError(
                "Simulated deletion audit failure"
            )

        with patch(
            "apps.students.views.AuditService.record",
            side_effect=fail_after_deletion
        ):

            response = self.client.delete(
                self.student_detail_url
            )

        self.assertEqual(response.status_code, 409)

        self.assertTrue(
            Student.objects.filter(
                pk=student_id
            ).exists()
        )

        self.assertTrue(
            User.objects.filter(
                pk=user_id
            ).exists()
        )

        self.assertFalse(
            AuditLog.objects.filter(
                action=AuditLog.Action.DELETE,
                resource_id=student_id
            ).exists()
        )

    def test_37_deactivation_revokes_refresh_token(self):

        refresh = RefreshToken.for_user(self.user1)

        response = self.client.post(
            self.deactivate_url
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            BlacklistedToken.objects.filter(
                token__jti=refresh["jti"]
            ).exists()
        )

        self.client.credentials()

        response = self.client.post(
            self.refresh_url,
            {"refresh": str(refresh)},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

    def test_38_deactivated_student_access_token_rejected(self):

        refresh = RefreshToken.for_user(self.user1)

        old_access = str(refresh.access_token)

        response = self.client.post(
            self.deactivate_url
        )

        self.assertEqual(response.status_code, 200)

        self.use_access_token(old_access)

        response = self.client.get(self.me_url)

        self.assertEqual(response.status_code, 401)

    def test_39_password_change_revokes_existing_tokens(self):

        refresh = RefreshToken.for_user(self.user1)

        old_access = str(refresh.access_token)
        old_refresh = str(refresh)

        response = self.client.patch(
            self.student_detail_url,
            {
                "password": "ChangedSecurePassword@2026!"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        self.use_access_token(old_access)

        response = self.client.get(self.me_url)

        self.assertEqual(response.status_code, 401)

        self.client.credentials()

        response = self.client.post(
            self.refresh_url,
            {"refresh": old_refresh},
            format="json"
        )

        self.assertEqual(response.status_code, 401)

        response = self.client.post(
            self.login_url,
            {
                "email": self.user1.email,
                "password": "ChangedSecurePassword@2026!"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        self.use_access_token(
            response.data["access"]
        )

        response = self.client.get(self.me_url)

        self.assertEqual(response.status_code, 200)

    def test_40_failed_password_update_preserves_tokens(self):

        refresh = RefreshToken.for_user(self.user1)

        old_access = str(refresh.access_token)

        original_password_hash = self.user1.password

        def fail_after_password_update(**kwargs):

            updated_user = User.objects.get(
                pk=self.user1.pk
            )

            self.assertNotEqual(
                updated_user.password,
                original_password_hash
            )

            self.assertTrue(
                BlacklistedToken.objects.filter(
                    token__jti=refresh["jti"]
                ).exists()
            )

            raise IntegrityError(
                "Simulated password update audit failure"
            )

        self.client.raise_request_exception = False

        with patch(
            "apps.students.views.AuditService.record",
            side_effect=fail_after_password_update
        ):

            response = self.client.patch(
                self.student_detail_url,
                {
                    "password": "RollbackSecure@2026!"
                },
                format="json"
            )

        self.assertEqual(response.status_code, 500)

        self.user1.refresh_from_db()

        self.assertEqual(
            self.user1.password,
            original_password_hash
        )

        self.assertFalse(
            BlacklistedToken.objects.filter(
                token__jti=refresh["jti"]
            ).exists()
        )

        self.use_access_token(old_access)

        response = self.client.get(self.me_url)

        self.assertEqual(response.status_code, 200)
