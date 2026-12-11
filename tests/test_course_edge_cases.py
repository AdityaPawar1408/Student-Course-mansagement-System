from unittest.mock import patch

from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from rest_framework import serializers, status
from rest_framework.test import APITestCase

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.courses.models import Course
from apps.courses.serializers import CourseSerializer
from apps.students.models import Student


class CourseSerializerEdgeCaseTests(TestCase):
    """Test custom course validation and model behavior."""

    @classmethod
    def setUpTestData(cls):
        cls.python_course = Course.objects.create(
            course_name="Python Programming",
            course_code="PY101",
            course_duration=3,
        )

        cls.data_science_course = Course.objects.create(
            course_name="Data Science",
            course_code="DS101",
            course_duration=6,
        )

    def test_01_empty_course_name_validation(self):
        serializer = CourseSerializer()

        for value in ("", "   "):
            with (
                self.subTest(value=value),
                self.assertRaisesMessage(
                    serializers.ValidationError,
                    "Course name cannot be empty.",
                ),
            ):
                serializer.validate_course_name(value)

    def test_02_empty_course_code_validation(self):
        serializer = CourseSerializer()

        for value in ("", "   "):
            with (
                self.subTest(value=value),
                self.assertRaisesMessage(
                    serializers.ValidationError,
                    "Course code cannot be empty.",
                ),
            ):
                serializer.validate_course_code(value)

    def test_03_duplicate_course_code_validation(self):
        serializer = CourseSerializer()

        with self.assertRaisesMessage(
            serializers.ValidationError,
            "A course with this code already exists.",
        ):
            serializer.validate_course_code("py101")

    def test_04_invalid_course_duration_validation(self):
        serializer = CourseSerializer()

        for duration in (0, -1, -10):
            with (
                self.subTest(duration=duration),
                self.assertRaisesMessage(
                    serializers.ValidationError,
                    "Course duration must be at least 1 month.",
                ),
            ):
                serializer.validate_course_duration(duration)

    def test_05_course_code_normalization(self):
        serializer = CourseSerializer()

        result = serializer.validate_course_code("  ai101  ")

        self.assertEqual(result, "AI101")

    def test_06_existing_code_allowed_during_update(self):
        serializer = CourseSerializer(
            instance=self.python_course,
        )

        result = serializer.validate_course_code("py101")

        self.assertEqual(result, "PY101")

    def test_07_another_course_code_rejected_during_update(self):
        serializer = CourseSerializer(
            instance=self.python_course,
        )

        with self.assertRaisesMessage(
            serializers.ValidationError,
            "A course with this code already exists.",
        ):
            serializer.validate_course_code("ds101")

    def test_15_course_string_representation(self):
        self.assertEqual(
            str(self.python_course),
            "PY101 - Python Programming",
        )


class CourseTransactionEdgeCaseTests(APITestCase):
    """Test course exception handling and transaction rollback."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            email="course-edge-admin@example.com",
            password="TestOnlyAdmin@2026!",
        )

        cls.student_user = User.objects.create_user(
            email="course-edge-student@example.com",
            password="TestOnlyStudent@2026!",
        )

        cls.python_course = Course.objects.create(
            course_name="Python Programming",
            course_code="PY101",
            course_duration=3,
        )

        cls.empty_course = Course.objects.create(
            course_name="Web Development",
            course_code="WEB101",
            course_duration=6,
        )

        cls.student = Student.objects.create(
            user=cls.student_user,
            course=cls.python_course,
            roll_number="EDGE001",
            full_name="Edge Case Student",
            phone="9876543210",
        )

    def setUp(self):
        self.client.force_authenticate(user=self.admin)

        self.list_url = reverse("courses:course-list")

        self.detail_url = reverse(
            "courses:course-detail",
            args=[self.python_course.pk],
        )

        self.empty_course_url = reverse(
            "courses:course-detail",
            args=[self.empty_course.pk],
        )

        self.students_url = reverse(
            "courses:course-students",
            args=[self.python_course.pk],
        )

        self.valid_payload = {
            "course_name": "Artificial Intelligence",
            "course_code": "AI101",
            "course_duration": 6,
        }

    def test_08_database_error_during_creation(self):
        initial_count = Course.objects.count()
        initial_audit_count = AuditLog.objects.count()

        with patch(
            "apps.courses.serializers.CourseSerializer.save",
            side_effect=IntegrityError("Simulated create failure"),
        ) as mocked_save:
            response = self.client.post(
                self.list_url,
                self.valid_payload,
                format="json",
            )

        mocked_save.assert_called_once()

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertIn("course_code", response.data)
        self.assertEqual(Course.objects.count(), initial_count)
        self.assertEqual(AuditLog.objects.count(), initial_audit_count)

    def test_09_database_error_during_update(self):
        initial_audit_count = AuditLog.objects.count()

        with patch(
            "apps.courses.serializers.CourseSerializer.save",
            side_effect=IntegrityError("Simulated update failure"),
        ) as mocked_save:
            response = self.client.patch(
                self.detail_url,
                {"course_duration": 12},
                format="json",
            )

        mocked_save.assert_called_once()

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertIn("course_code", response.data)

        self.python_course.refresh_from_db()

        self.assertEqual(self.python_course.course_duration, 3)
        self.assertEqual(AuditLog.objects.count(), initial_audit_count)

    def test_10_database_error_during_deletion(self):
        initial_audit_count = AuditLog.objects.count()

        with patch(
            "apps.courses.models.Course.delete",
            side_effect=IntegrityError("Simulated delete failure"),
        ) as mocked_delete:
            response = self.client.delete(self.empty_course_url)

        mocked_delete.assert_called_once()

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT,
        )

        self.assertTrue(Course.objects.filter(pk=self.empty_course.pk).exists())

        self.assertEqual(AuditLog.objects.count(), initial_audit_count)

    def test_11_course_creation_rollback_after_audit_failure(self):
        initial_count = Course.objects.count()
        initial_audit_count = AuditLog.objects.count()

        def fail_audit(**kwargs):
            self.assertTrue(Course.objects.filter(course_code="AI101").exists())
            raise IntegrityError("Simulated audit failure")

        with patch(
            "apps.courses.views.AuditService.record",
            side_effect=fail_audit,
        ) as mocked_audit:
            response = self.client.post(
                self.list_url,
                self.valid_payload,
                format="json",
            )

        mocked_audit.assert_called_once()

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertFalse(Course.objects.filter(course_code="AI101").exists())

        self.assertEqual(Course.objects.count(), initial_count)
        self.assertEqual(AuditLog.objects.count(), initial_audit_count)

    def test_12_course_update_rollback_after_audit_failure(self):
        initial_audit_count = AuditLog.objects.count()

        def fail_audit(**kwargs):
            updated_course = Course.objects.get(
                pk=self.python_course.pk,
            )

            self.assertEqual(updated_course.course_duration, 12)
            self.assertEqual(updated_course.course_name, "Advanced Python")

            raise IntegrityError("Simulated audit failure")

        with patch(
            "apps.courses.views.AuditService.record",
            side_effect=fail_audit,
        ) as mocked_audit:
            response = self.client.patch(
                self.detail_url,
                {
                    "course_name": "Advanced Python",
                    "course_duration": 12,
                },
                format="json",
            )

        mocked_audit.assert_called_once()

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.python_course.refresh_from_db()

        self.assertEqual(
            self.python_course.course_name,
            "Python Programming",
        )

        self.assertEqual(self.python_course.course_duration, 3)
        self.assertEqual(AuditLog.objects.count(), initial_audit_count)

    def test_13_course_deletion_rollback_after_audit_failure(self):
        course_id = self.empty_course.pk
        initial_count = Course.objects.count()
        initial_audit_count = AuditLog.objects.count()

        def fail_audit(**kwargs):
            self.assertFalse(Course.objects.filter(pk=course_id).exists())

            raise IntegrityError("Simulated audit failure")

        with patch(
            "apps.courses.views.AuditService.record",
            side_effect=fail_audit,
        ) as mocked_audit:
            response = self.client.delete(self.empty_course_url)

        mocked_audit.assert_called_once()

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT,
        )

        self.assertTrue(Course.objects.filter(pk=course_id).exists())

        self.assertEqual(Course.objects.count(), initial_count)
        self.assertEqual(AuditLog.objects.count(), initial_audit_count)

    def test_14_unpaginated_course_students_response(self):
        with patch(
            "apps.courses.views.CourseViewSet.paginate_queryset",
            return_value=None,
        ) as mocked_pagination:
            response = self.client.get(self.students_url)

        mocked_pagination.assert_called_once()

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIsInstance(response.data, list)
        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            response.data[0]["student_id"],
            self.student.pk,
        )

        self.assertEqual(
            response.data[0]["roll_number"],
            "EDGE001",
        )

        self.assertEqual(
            response.data[0]["email"],
            self.student_user.email,
        )
