from unittest.mock import patch

from django.core.cache import cache
from django.db import IntegrityError
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import User
from apps.courses.models import Course
from apps.students.models import Student
from apps.students.serializers import StudentReadSerializer


class StudentAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):

        # Administrator account
        cls.admin = User.objects.create_superuser(
            email="admin-test@example.com",
            password="AdminTest@123"
        )

        # Student account 1
        cls.student_user = User.objects.create_user(
            email="student1-test@example.com",
            password="StudentTest@123",
            role=User.Role.STUDENT
        )

        # Student account 2
        cls.second_user = User.objects.create_user(
            email="student2-test@example.com",
            password="StudentTest@456",
            role=User.Role.STUDENT
        )

        # Student account without a profile
        cls.unassigned_user = User.objects.create_user(
            email="unassigned-test@example.com",
            password="StudentTest@789",
            role=User.Role.STUDENT
        )

        # Sample courses
        cls.python_course = Course.objects.create(
            course_name="Python Programming",
            course_code="PY101",
            course_duration=3
        )

        cls.data_science_course = Course.objects.create(
            course_name="Data Science",
            course_code="DS101",
            course_duration=6
        )

        # Student profile 1
        cls.student = Student.objects.create(
            user=cls.student_user,
            course=cls.python_course,
            roll_number="TEST001",
            full_name="Amit Patil",
            phone="9876543210"
        )

        # Student profile 2
        cls.second_student = Student.objects.create(
            user=cls.second_user,
            course=cls.data_science_course,
            roll_number="TEST002",
            full_name="Rahul Sharma",
            phone="9123456789"
        )

    def setUp(self):

        cache.clear()

        self.list_url = reverse(
            "students:student-list"
        )

        self.detail_url = reverse(
            "students:student-detail",
            args=[self.student.pk]
        )

        self.second_detail_url = reverse(
            "students:student-detail",
            args=[self.second_student.pk]
        )

        self.me_url = reverse(
            "students:student-me"
        )

        self.login_url = reverse(
            "accounts:login"
        )

        self.valid_payload = {
            "roll_number": "TEST003",
            "full_name": "New Student",
            "email": "new-test@example.com",
            "password": "SecureTest@2026!",
            "phone": "9876543210",
            "course_id": self.python_course.pk
        }

        self.authenticate(self.admin)

    def authenticate(self, user):

        refresh = RefreshToken.for_user(user)

        self.client.credentials(
            HTTP_AUTHORIZATION=(
                f"Bearer {refresh.access_token}"
            )
        )

    # ==========================================
    # 1. STUDENT CRUD OPERATIONS (8 TESTS)
    # ==========================================

    def test_admin_can_register_student(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        student = Student.objects.get(
            roll_number="TEST003"
        )

        self.assertEqual(
            student.user.email,
            "new-test@example.com"
        )

        self.assertEqual(
            student.user.role,
            User.Role.STUDENT
        )

        self.assertEqual(
            student.course_id,
            self.python_course.pk
        )

        self.assertFalse(student.user.is_staff)
        self.assertFalse(student.user.is_superuser)

    def test_admin_can_list_students(self):

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 2)

    def test_admin_can_retrieve_student(self):

        response = self.client.get(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["student_id"],
            self.student.pk
        )

        self.assertEqual(
            response.data["course"]["course_code"],
            "PY101"
        )

    def test_admin_can_fully_update_student(self):

        payload = {
            "roll_number": "TEST001",
            "full_name": "Amit Raj Patil",
            "email": "updated-test@example.com",
            "phone": "9999999999",
            "course_id": self.python_course.pk
        }

        response = self.client.put(
            self.detail_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.student.refresh_from_db()
        self.student_user.refresh_from_db()

        self.assertEqual(
            self.student.full_name,
            "Amit Raj Patil"
        )

        self.assertEqual(
            self.student_user.email,
            "updated-test@example.com"
        )

        self.assertTrue(
            self.student_user.check_password(
                "StudentTest@123"
            )
        )

    def test_admin_can_partially_update_student(self):

        response = self.client.patch(
            self.detail_url,
            {"phone": "9999999999"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.student.refresh_from_db()

        self.assertEqual(
            self.student.phone,
            "9999999999"
        )

        self.assertEqual(
            self.student.full_name,
            "Amit Patil"
        )

    def test_admin_can_reassign_student_course(self):

        original_user_id = self.student.user_id

        response = self.client.patch(
            self.detail_url,
            {
                "course_id": self.data_science_course.pk
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.student.refresh_from_db()

        self.assertEqual(
            self.student.course_id,
            self.data_science_course.pk
        )

        self.assertEqual(
            self.student.user_id,
            original_user_id
        )

        self.assertEqual(
            response.data["course"]["course_code"],
            "DS101"
        )

    def test_admin_can_delete_student(self):

        response = self.client.delete(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Student.objects.filter(
                pk=self.student.pk
            ).exists()
        )

    def test_nonexistent_student_returns_404(self):

        url = reverse(
            "students:student-detail",
            args=[999999]
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # ==========================================
    # 2. INPUT VALIDATION (10 TESTS)
    # ==========================================

    def test_duplicate_email_rejected(self):

        payload = {
            **self.valid_payload,
            "email": self.student_user.email
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("email", response.data)

    def test_case_insensitive_duplicate_email_rejected(self):

        payload = {
            **self.valid_payload,
            "email": self.student_user.email.upper()
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("email", response.data)

    def test_duplicate_roll_number_rejected(self):

        payload = {
            **self.valid_payload,
            "roll_number": "TEST001"
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("roll_number", response.data)

    def test_invalid_email_rejected(self):

        payload = {
            **self.valid_payload,
            "email": "invalid-email"
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("email", response.data)

    def test_invalid_phone_rejected(self):

        payload = {
            **self.valid_payload,
            "phone": "string"
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("phone", response.data)

    def test_invalid_course_rejected(self):

        payload = {
            **self.valid_payload,
            "course_id": 999999
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("course_id", response.data)

    def test_weak_password_rejected(self):

        payload = {
            **self.valid_payload,
            "password": "123"
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("password", response.data)

    def test_missing_password_rejected(self):

        payload = self.valid_payload.copy()
        payload.pop("password")

        response = self.client.post(
            self.list_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("password", response.data)

    def test_missing_required_fields_rejected(self):

        response = self.client.post(
            self.list_url,
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertIn("roll_number", response.data)
        self.assertIn("full_name", response.data)
        self.assertIn("email", response.data)
        self.assertIn("course_id", response.data)

    def test_email_and_roll_number_normalized(self):

        payload = {
            **self.valid_payload,
            "email": "NEW-TEST@EXAMPLE.COM",
            "roll_number": "test003"
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        student = Student.objects.get(
            roll_number="TEST003"
        )

        self.assertEqual(
            student.roll_number,
            "TEST003"
        )

        self.assertEqual(
            student.user.email,
            "new-test@example.com"
        )

    # ==========================================
    # 3. TRANSACTIONS AND INTEGRITY (6 TESTS)
    # ==========================================

    def test_registration_rolls_back_user_on_failure(self):

        initial_users = User.objects.count()
        initial_students = Student.objects.count()

        def fail_student_save(instance, *args, **kwargs):

            # Confirm the user exists inside the
            # transaction before simulating failure.
            self.assertTrue(
                User.objects.filter(
                    email="new-test@example.com"
                ).exists()
            )

            raise IntegrityError(
                "Simulated student insertion failure"
            )

        with patch(
            "apps.students.models.Student.save",
            autospec=True,
            side_effect=fail_student_save
        ):

            response = self.client.post(
                self.list_url,
                self.valid_payload,
                format="json"
            )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.assertEqual(
            User.objects.count(),
            initial_users
        )

        self.assertEqual(
            Student.objects.count(),
            initial_students
        )

        self.assertFalse(
            User.objects.filter(
                email="new-test@example.com"
            ).exists()
        )

    def test_update_rolls_back_user_changes_on_failure(self):

        original_email = self.student_user.email

        def fail_student_save(instance, *args, **kwargs):

            self.assertTrue(
                User.objects.filter(
                    pk=self.student_user.pk,
                    email="rollback-test@example.com"
                ).exists()
            )

            raise IntegrityError(
                "Simulated student update failure"
            )

        with patch(
            "apps.students.models.Student.save",
            autospec=True,
            side_effect=fail_student_save
        ):

            response = self.client.patch(
                self.detail_url,
                {
                    "email": "rollback-test@example.com",
                    "full_name": "Changed Name"
                },
                format="json"
            )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.student_user.refresh_from_db()
        self.student.refresh_from_db()

        self.assertEqual(
            self.student_user.email,
            original_email
        )

        self.assertEqual(
            self.student.full_name,
            "Amit Patil"
        )

    def test_invalid_reassignment_preserves_original_course(self):

        original_course_id = self.student.course_id

        response = self.client.patch(
            self.detail_url,
            {"course_id": 999999},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.student.refresh_from_db()

        self.assertEqual(
            self.student.course_id,
            original_course_id
        )

    def test_course_reassignment_updates_enrollment_counts(self):

        response = self.client.patch(
            self.detail_url,
            {
                "course_id": self.data_science_course.pk
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            self.python_course.students.count(),
            0
        )

        self.assertEqual(
            self.data_science_course.students.count(),
            2
        )

        old_course_url = reverse(
            "courses:course-detail",
            args=[self.python_course.pk]
        )

        new_course_url = reverse(
            "courses:course-detail",
            args=[self.data_science_course.pk]
        )

        old_response = self.client.get(old_course_url)
        new_response = self.client.get(new_course_url)

        self.assertEqual(
            old_response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            new_response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            old_response.data["enrolled_students"],
            0
        )

        self.assertEqual(
            new_response.data["enrolled_students"],
            2
        )

    def test_deletion_removes_user_but_preserves_course(self):

        user_id = self.student.user_id
        course_id = self.student.course_id

        response = self.client.delete(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            User.objects.filter(pk=user_id).exists()
        )

        self.assertFalse(
            Student.objects.filter(
                pk=self.student.pk
            ).exists()
        )

        self.assertTrue(
            Course.objects.filter(
                pk=course_id
            ).exists()
        )

        self.assertEqual(
            self.python_course.students.count(),
            0
        )

    def test_deleted_student_cannot_login(self):

        response = self.client.delete(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.client.credentials()

        login_response = self.client.post(
            self.login_url,
            {
                "email": self.student_user.email,
                "password": "StudentTest@123"
            },
            format="json"
        )

        self.assertEqual(
            login_response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    # ==========================================
    # 4. AUTHENTICATION AND RBAC (8 TESTS)
    # ==========================================

    def test_unauthenticated_access_denied(self):

        self.client.credentials()

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_student_cannot_list_students(self):

        self.authenticate(self.student_user)

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_student_cannot_view_another_student(self):

        self.authenticate(self.student_user)

        response = self.client.get(
            self.second_detail_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_student_cannot_register_student(self):

        self.authenticate(self.student_user)

        response = self.client.post(
            self.list_url,
            self.valid_payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertFalse(
            User.objects.filter(
                email="new-test@example.com"
            ).exists()
        )

    def test_student_cannot_update_student(self):

        self.authenticate(self.student_user)

        response = self.client.patch(
            self.detail_url,
            {"full_name": "Unauthorized Change"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.student.refresh_from_db()

        self.assertEqual(
            self.student.full_name,
            "Amit Patil"
        )

    def test_student_cannot_delete_student(self):

        self.authenticate(self.student_user)

        response = self.client.delete(
            self.second_detail_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertTrue(
            Student.objects.filter(
                pk=self.second_student.pk
            ).exists()
        )

    def test_student_can_view_only_own_profile(self):

        self.authenticate(self.student_user)

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["student_id"],
            self.student.pk
        )

        self.assertEqual(
            response.data["email"],
            self.student_user.email
        )

        self.assertNotEqual(
            response.data["student_id"],
            self.second_student.pk
        )

        # A supplied user ID must not override
        # the authenticated student's identity.
        response = self.client.get(
            self.me_url,
            {"user_id": self.second_user.pk}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["student_id"],
            self.student.pk
        )

    def test_student_without_profile_returns_404(self):

        self.authenticate(self.unassigned_user)

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # ==========================================
    # 5. SEARCH, FILTERING AND PAGINATION (6)
    # ==========================================

    def test_search_student_by_name(self):

        response = self.client.get(
            self.list_url,
            {"search": "Amit"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["roll_number"],
            "TEST001"
        )

    def test_search_student_by_email(self):

        response = self.client.get(
            self.list_url,
            {"search": self.second_user.email}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["student_id"],
            self.second_student.pk
        )

    def test_filter_students_by_course_id(self):

        response = self.client.get(
            self.list_url,
            {"course_id": self.python_course.pk}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["student_id"],
            self.student.pk
        )

    def test_filter_students_by_course_code(self):

        response = self.client.get(
            self.list_url,
            {"course_code": "DS101"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["student_id"],
            self.second_student.pk
        )

    def test_order_students_by_name(self):

        response = self.client.get(
            self.list_url,
            {"ordering": "-full_name"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        names = [
            student["full_name"]
            for student in response.data["results"]
        ]

        self.assertEqual(
            names,
            ["Rahul Sharma", "Amit Patil"]
        )

    def test_student_pagination(self):

        for i in range(12):

            user = User.objects.create_user(
                email=f"pagination{i}@example.com",
                password=None,
                role=User.Role.STUDENT
            )

            Student.objects.create(
                user=user,
                course=self.python_course,
                roll_number=f"PAGE{i:03}",
                full_name=f"Pagination Student {i}"
            )

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 14)

        self.assertEqual(
            len(response.data["results"]),
            10
        )

        self.assertIsNotNone(response.data["next"])

        second_page = self.client.get(
            self.list_url,
            {"page": 2}
        )

        self.assertEqual(
            second_page.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(second_page.data["results"]),
            4
        )

        first_ids = {
            student["student_id"]
            for student in response.data["results"]
        }

        second_ids = {
            student["student_id"]
            for student in second_page.data["results"]
        }

        self.assertTrue(
            first_ids.isdisjoint(second_ids)
        )

    # ==========================================
    # 6. PERFORMANCE AND PASSWORD SECURITY (2)
    # ==========================================

    def test_student_query_efficiency(self):

        queryset = Student.objects.select_related(
            "user",
            "course"
        ).order_by("student_id")

        with self.assertNumQueries(1):

            data = StudentReadSerializer(
                queryset,
                many=True
            ).data

            self.assertEqual(len(data), 2)

            self.assertEqual(
                data[0]["course"]["course_code"],
                "PY101"
            )

    def test_password_is_hashed_and_never_exposed(self):

        response = self.client.post(
            self.list_url,
            self.valid_payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        user = User.objects.get(
            email="new-test@example.com"
        )

        # Password must not be stored as plain text.
        self.assertNotEqual(
            user.password,
            self.valid_payload["password"]
        )

        self.assertTrue(
            user.check_password(
                self.valid_payload["password"]
            )
        )

        # Password must not appear in API responses.
        self.assertNotIn("password", response.data)

        student_url = reverse(
            "students:student-detail",
            args=[response.data["student_id"]]
        )

        detail_response = self.client.get(student_url)

        self.assertEqual(
            detail_response.status_code,
            status.HTTP_200_OK
        )

        self.assertNotIn(
            "password",
            detail_response.data
        )

        # Verify password update is also hashed.
        new_password = "UpdatedSecure@2026!"

        update_response = self.client.patch(
            student_url,
            {"password": new_password},
            format="json"
        )

        self.assertEqual(
            update_response.status_code,
            status.HTTP_200_OK
        )

        user.refresh_from_db()

        self.assertTrue(
            user.check_password(new_password)
        )

        self.assertFalse(
            user.check_password(
                self.valid_payload["password"]
            )
        )

        self.assertNotIn(
            "password",
            update_response.data
        )

        # Verify the new password works for login.
        self.client.credentials()

        login_response = self.client.post(
            self.login_url,
            {
                "email": user.email,
                "password": new_password
            },
            format="json"
        )

        self.assertEqual(
            login_response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn(
            "access",
            login_response.data
        )