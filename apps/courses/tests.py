from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import User
from apps.courses.models import Course
from apps.students.models import Student


class CourseAPITests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        # Create administrator
        cls.admin = User.objects.create_superuser(
            email="admin-test@example.com",
            password="AdminTest@123"
        )

        # Create student account
        cls.student_user = User.objects.create_user(
            email="student-test@example.com",
            password="StudentTest@123",
            role=User.Role.STUDENT
        )

        # Create student without a profile
        cls.unassigned_user = User.objects.create_user(
            email="unassigned-test@example.com",
            password="StudentTest@123",
            role=User.Role.STUDENT
        )

        # Create sample courses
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

        cls.web_course = Course.objects.create(
            course_name="Web Development",
            course_code="WEB101",
            course_duration=12
        )

        # Assign student to Python course
        cls.student = Student.objects.create(
            user=cls.student_user,
            course=cls.python_course,
            roll_number="TEST001",
            full_name="Test Student",
            phone="9876543210"
        )

    def setUp(self):
        self.list_url = reverse(
            "courses:course-list"
        )

        self.detail_url = reverse(
            "courses:course-detail",
            args=[self.python_course.pk]
        )

        self.students_url = reverse(
            "courses:course-students",
            args=[self.python_course.pk]
        )

        self.my_course_url = reverse(
            "courses:course-my-course"
        )

        self.valid_payload = {
            "course_name": "Artificial Intelligence",
            "course_code": "AI101",
            "course_duration": 6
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
    # 1. COURSE CRUD OPERATIONS (7 TESTS)
    # ==========================================

    def test_admin_can_create_course(self):
        response = self.client.post(
            self.list_url,
            self.valid_payload,
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(
            Course.objects.filter(
                course_code="AI101"
            ).exists()
        )

        self.assertEqual(
            response.data["enrolled_students"],
            0
        )

    def test_admin_can_list_courses(self):
        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 3)

    def test_admin_can_retrieve_course(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["course_code"],
            "PY101"
        )

    def test_admin_can_update_course(self):
        payload = {
            "course_name": "Advanced Python",
            "course_code": "PY101",
            "course_duration": 6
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

        self.python_course.refresh_from_db()

        self.assertEqual(
            self.python_course.course_name,
            "Advanced Python"
        )

        self.assertEqual(
            self.python_course.course_duration,
            6
        )

    def test_admin_can_partially_update_course(self):
        response = self.client.patch(
            self.detail_url,
            {"course_duration": 8},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.python_course.refresh_from_db()

        self.assertEqual(
            self.python_course.course_duration,
            8
        )

        self.assertEqual(
            self.python_course.course_code,
            "PY101"
        )

    def test_admin_can_delete_empty_course(self):
        url = reverse(
            "courses:course-detail",
            args=[self.web_course.pk]
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(
            Course.objects.filter(
                pk=self.web_course.pk
            ).exists()
        )

    def test_nonexistent_course_returns_404(self):
        url = reverse(
            "courses:course-detail",
            args=[999999]
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    # ==========================================
    # 2. INPUT VALIDATION (6 TESTS)
    # ==========================================

    def test_duplicate_course_code_rejected(self):
        payload = {
            **self.valid_payload,
            "course_code": "PY101"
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

        self.assertIn("course_code", response.data)

    def test_case_insensitive_duplicate_rejected(self):
        payload = {
            **self.valid_payload,
            "course_code": "py101"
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

    def test_course_code_normalized_to_uppercase(self):
        payload = {
            **self.valid_payload,
            "course_code": "ai101"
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

        self.assertEqual(
            response.data["course_code"],
            "AI101"
        )

    def test_zero_course_duration_rejected(self):
        payload = {
            **self.valid_payload,
            "course_duration": 0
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

        self.assertIn(
            "course_duration",
            response.data
        )

    def test_negative_course_duration_rejected(self):
        payload = {
            **self.valid_payload,
            "course_duration": -5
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

        self.assertIn("course_name", response.data)
        self.assertIn("course_code", response.data)
        self.assertIn("course_duration", response.data)

    # ==========================================
    # 3. SEARCH, FILTERING AND PAGINATION (6)
    # ==========================================

    def test_search_course_by_name(self):
        response = self.client.get(
            self.list_url,
            {"search": "Python"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["course_code"],
            "PY101"
        )

    def test_search_course_by_code(self):
        response = self.client.get(
            self.list_url,
            {"search": "DS101"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["course_code"],
            "DS101"
        )

    def test_filter_by_exact_duration(self):
        response = self.client.get(
            self.list_url,
            {"course_duration": 6}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["course_code"],
            "DS101"
        )

    def test_filter_by_duration_range(self):
        response = self.client.get(
            self.list_url,
            {
                "min_duration": 3,
                "max_duration": 6
            }
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 2)

    def test_order_courses_by_duration(self):
        response = self.client.get(
            self.list_url,
            {"ordering": "-course_duration"}
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        durations = [
            course["course_duration"]
            for course in response.data["results"]
        ]

        self.assertEqual(
            durations,
            [12, 6, 3]
        )

    def test_course_pagination(self):
        Course.objects.bulk_create([
            Course(
                course_name=f"Test Course {i}",
                course_code=f"TC{i:03}",
                course_duration=3
            )
            for i in range(12)
        ])

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 15)
        self.assertEqual(len(response.data["results"]), 10)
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
            5
        )

    # ==========================================
    # 4. AUTHENTICATION AND AUTHORIZATION (6)
    # ==========================================

    def test_unauthenticated_user_denied(self):
        self.client.credentials()

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_student_cannot_list_courses(self):
        self.authenticate(self.student_user)

        response = self.client.get(self.list_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_student_cannot_create_course(self):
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
            Course.objects.filter(
                course_code="AI101"
            ).exists()
        )

    def test_student_cannot_update_course(self):
        self.authenticate(self.student_user)

        response = self.client.patch(
            self.detail_url,
            {"course_duration": 10},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.python_course.refresh_from_db()

        self.assertEqual(
            self.python_course.course_duration,
            3
        )

    def test_student_cannot_delete_course(self):
        self.authenticate(self.student_user)

        url = reverse(
            "courses:course-detail",
            args=[self.web_course.pk]
        )

        response = self.client.delete(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertTrue(
            Course.objects.filter(
                pk=self.web_course.pk
            ).exists()
        )

    def test_student_cannot_list_course_students(self):
        self.authenticate(self.student_user)

        response = self.client.get(self.students_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    # ==========================================
    # 5. ENROLLMENT AND DATABASE INTEGRITY (5)
    # ==========================================

    def test_enrolled_student_count(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["enrolled_students"],
            1
        )

    def test_cannot_delete_course_with_students(self):
        response = self.client.delete(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.assertTrue(
            Course.objects.filter(
                pk=self.python_course.pk
            ).exists()
        )

        self.assertTrue(
            Student.objects.filter(
                pk=self.student.pk
            ).exists()
        )

    def test_admin_can_list_course_students(self):
        response = self.client.get(self.students_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(response.data["count"], 1)

        self.assertEqual(
            response.data["results"][0]["roll_number"],
            "TEST001"
        )

        self.assertEqual(
            response.data["results"][0]["email"],
            "student-test@example.com"
        )

    def test_student_can_view_assigned_course(self):
        self.authenticate(self.student_user)

        response = self.client.get(self.my_course_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["course_id"],
            self.python_course.pk
        )

        self.assertEqual(
            response.data["course_code"],
            "PY101"
        )

    def test_student_without_profile_returns_404(self):
        self.authenticate(self.unassigned_user)

        response = self.client.get(self.my_course_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )