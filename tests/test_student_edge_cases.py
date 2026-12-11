from datetime import timedelta
from unittest.mock import patch

from django.core.exceptions import ValidationError as DjangoValidationError
from django.test import TestCase
from django.utils import timezone
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import User
from apps.courses.models import Course
from apps.students.models import Student
from apps.students.serializers import StudentWriteSerializer
from apps.students.services import StudentService
from common.exceptions import ConflictError


class StudentEdgeCaseTests(TestCase):
    """Cover defensive validation and student service edge cases."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_superuser(
            email="student-edge-admin@example.com",
            password="TestOnlyAdmin@2026!",
        )

        cls.user = User.objects.create_user(
            email="student-edge@example.com",
            password="TestOnlyStudent@2026!",
        )

        cls.course = Course.objects.create(
            course_name="Python Programming",
            course_code="PY101",
            course_duration=3,
        )

        cls.target_course = Course.objects.create(
            course_name="Artificial Intelligence",
            course_code="AI101",
            course_duration=6,
        )

        cls.student = Student.objects.create(
            user=cls.user,
            course=cls.course,
            roll_number="EDGE001",
            full_name="Edge Case Student",
            phone="9876543210",
        )

    # ==========================================
    # CATEGORY 1: MODEL VALIDATION
    # ==========================================

    def test_01_admin_cannot_have_student_profile(self):
        student = Student(
            user=self.admin,
            course=self.course,
            roll_number="EDGE002",
            full_name="Invalid Student",
        )

        with self.assertRaises(DjangoValidationError) as context:
            student.clean()

        self.assertIn("user", context.exception.message_dict)

        self.assertFalse(Student.objects.filter(user=self.admin).exists())

    def test_02_student_string_representation(self):
        self.assertEqual(
            str(self.student),
            "EDGE001 - Edge Case Student",
        )

    def test_03_student_email_property(self):
        self.assertEqual(
            self.student.email,
            self.user.email,
        )

    # ==========================================
    # CATEGORY 2: CUSTOM SERIALIZER VALIDATION
    # ==========================================

    def test_04_empty_roll_number_validation(self):
        serializer = StudentWriteSerializer()

        for value in ("", "   "):
            with (
                self.subTest(value=value),
                self.assertRaisesMessage(
                    ValidationError,
                    "Roll number cannot be empty.",
                ),
            ):
                serializer.validate_roll_number(value)

    def test_05_empty_full_name_validation(self):
        serializer = StudentWriteSerializer()

        for value in ("", "   "):
            with (
                self.subTest(value=value),
                self.assertRaisesMessage(
                    ValidationError,
                    "Full name cannot be empty.",
                ),
            ):
                serializer.validate_full_name(value)

    def test_06_duplicate_roll_number_validation(self):
        serializer = StudentWriteSerializer()

        with self.assertRaisesMessage(
            ValidationError,
            "This roll number is already registered.",
        ):
            serializer.validate_roll_number("  edge001  ")

    # ==========================================
    # CATEGORY 3: EXCEPTION CONVERSION
    # ==========================================

    def test_07_create_dictionary_validation_error(self):
        serializer = StudentWriteSerializer()

        with (
            patch(
                "apps.students.services.StudentService.create_student",
                side_effect=DjangoValidationError({"phone": ["Invalid phone number."]}),
            ),
            self.assertRaises(ValidationError) as context,
        ):
            serializer.create({})

        self.assertIn("phone", context.exception.detail)

        self.assertEqual(
            str(context.exception.detail["phone"][0]),
            "Invalid phone number.",
        )

    def test_08_create_list_validation_error(self):
        serializer = StudentWriteSerializer()

        with (
            patch(
                "apps.students.services.StudentService.create_student",
                side_effect=DjangoValidationError(["Student registration failed."]),
            ),
            self.assertRaises(ValidationError) as context,
        ):
            serializer.create({})

        self.assertEqual(
            str(context.exception.detail[0]),
            "Student registration failed.",
        )

    def test_09_update_dictionary_validation_error(self):
        serializer = StudentWriteSerializer(instance=self.student)

        with (
            patch(
                "apps.students.services.StudentService.update_student",
                side_effect=DjangoValidationError(
                    {"full_name": ["Invalid student name."]}
                ),
            ),
            self.assertRaises(ValidationError) as context,
        ):
            serializer.update(self.student, {})

        self.assertIn("full_name", context.exception.detail)

        self.assertEqual(
            str(context.exception.detail["full_name"][0]),
            "Invalid student name.",
        )

    def test_10_update_list_validation_error(self):
        serializer = StudentWriteSerializer(instance=self.student)

        with (
            patch(
                "apps.students.services.StudentService.update_student",
                side_effect=DjangoValidationError(["Student update failed."]),
            ),
            self.assertRaises(ValidationError) as context,
        ):
            serializer.update(self.student, {})

        self.assertEqual(
            str(context.exception.detail[0]),
            "Student update failed.",
        )

    # ==========================================
    # CATEGORY 4: DEFENSIVE SERVICE VALIDATION
    # ==========================================

    def test_11_invalid_service_deletion_mode(self):
        with self.assertRaises(ValidationError) as context:
            StudentService.delete_student(
                self.student,
                mode="invalid",
            )

        self.assertIn("mode", context.exception.detail)

        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)

    def test_12_missing_student_during_service_execution(self):
        student_id = self.student.pk

        Student.objects.filter(pk=student_id).delete()

        with self.assertRaisesMessage(
            NotFound,
            "Student account no longer exists.",
        ):
            StudentService.activate_student(self.student)

        self.assertFalse(Student.objects.filter(pk=student_id).exists())

    def test_13_missing_associated_user(self):
        with (
            patch(
                "apps.students.services.User.objects.select_for_update"
            ) as mocked_query,
            self.assertRaisesMessage(
                NotFound,
                "Student account no longer exists.",
            ),
        ):
            mocked_query.return_value.get.side_effect = User.DoesNotExist

            StudentService.activate_student(self.student)

        mocked_query.assert_called_once()

        self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

    def test_14_invalid_or_privileged_account_configuration(self):
        configurations = [
            {
                "role": User.Role.ADMIN,
                "is_staff": False,
                "is_superuser": False,
            },
            {
                "role": User.Role.STUDENT,
                "is_staff": True,
                "is_superuser": False,
            },
            {
                "role": User.Role.STUDENT,
                "is_staff": False,
                "is_superuser": True,
            },
        ]

        for configuration in configurations:
            with self.subTest(configuration=configuration):
                User.objects.filter(pk=self.user.pk).update(**configuration)

                with self.assertRaisesMessage(
                    ConflictError,
                    "invalid or privileged account configuration",
                ):
                    StudentService.delete_student(self.student)

                self.assertTrue(Student.objects.filter(pk=self.student.pk).exists())

                self.assertTrue(User.objects.filter(pk=self.user.pk).exists())

    # ==========================================
    # CATEGORY 5: IDEMPOTENT ACCOUNT OPERATIONS
    # ==========================================

    def test_15_activate_already_active_student(self):
        self.assertTrue(self.user.is_active)

        with (
            patch(
                "apps.students.models.User.save",
                create=True,
            )
            if False
            else patch(
                "apps.students.services.User.save",
                autospec=True,
            ) as mocked_save
        ):
            result = StudentService.activate_student(self.student)

        mocked_save.assert_not_called()

        self.user.refresh_from_db()

        self.assertTrue(self.user.is_active)
        self.assertEqual(result.pk, self.student.pk)

    def test_16_deactivate_already_inactive_student(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        with (
            patch(
                "apps.students.services.User.save",
                autospec=True,
            ) as mocked_save,
            patch(
                "apps.students.services.StudentService._blacklist_refresh_tokens"
            ) as mocked_blacklist,
        ):
            result = StudentService.deactivate_student(self.student)

        mocked_save.assert_not_called()
        mocked_blacklist.assert_called_once_with(self.user)

        self.user.refresh_from_db()

        self.assertFalse(self.user.is_active)
        self.assertEqual(result.pk, self.student.pk)

    # ==========================================
    # CATEGORY 6: BULK REASSIGNMENT EDGE CASES
    # ==========================================

    def test_17_target_course_deleted_before_reassignment(self):
        course_id = self.target_course.pk

        Course.objects.filter(pk=course_id).delete()

        with self.assertRaises(ValidationError) as context:
            StudentService.bulk_reassign_students(
                [self.student.pk],
                self.target_course,
            )

        self.assertIn("course_id", context.exception.detail)

        self.assertEqual(
            str(context.exception.detail["course_id"]),
            "Selected course no longer exists.",
        )

        self.student.refresh_from_db()

        self.assertEqual(
            self.student.course_id,
            self.course.pk,
        )

    def test_18_bulk_reassignment_without_changes(self):
        original_updated_at = self.student.updated_at

        result = StudentService.bulk_reassign_students(
            [self.student.pk],
            self.course,
        )

        self.assertEqual(result["requested_count"], 1)
        self.assertEqual(result["updated_count"], 0)
        self.assertEqual(result["unchanged_count"], 1)

        self.student.refresh_from_db()

        self.assertEqual(
            self.student.course_id,
            self.course.pk,
        )

        self.assertEqual(
            self.student.updated_at,
            original_updated_at,
        )

    # ==========================================
    # CATEGORY 7: TOKEN SECURITY AND ROLLBACK
    # ==========================================

    def test_19_expired_refresh_tokens_not_blacklisted(self):
        expired_refresh = RefreshToken.for_user(self.user)
        valid_refresh = RefreshToken.for_user(self.user)

        OutstandingToken.objects.filter(jti=expired_refresh["jti"]).update(
            expires_at=timezone.now() - timedelta(days=1)
        )

        StudentService.deactivate_student(self.student)

        self.assertFalse(
            BlacklistedToken.objects.filter(token__jti=expired_refresh["jti"]).exists()
        )

        self.assertTrue(
            BlacklistedToken.objects.filter(token__jti=valid_refresh["jti"]).exists()
        )

        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

    def test_20_registration_rollback_on_model_validation_error(self):
        initial_users = User.objects.count()
        initial_students = Student.objects.count()

        email = "rollback-edge@example.com"

        validated_data = {
            "email": email,
            "password": "TestOnlyRollback@2026!",
            "course": self.course,
            "roll_number": "EDGE003",
            "full_name": "Rollback Student",
            "phone": "invalid-phone",
        }

        with self.assertRaises(DjangoValidationError) as context:
            StudentService.create_student(validated_data)

        self.assertIn("phone", context.exception.message_dict)

        self.assertEqual(User.objects.count(), initial_users)
        self.assertEqual(Student.objects.count(), initial_students)

        self.assertFalse(User.objects.filter(email=email).exists())

        self.assertFalse(Student.objects.filter(roll_number="EDGE003").exists())
