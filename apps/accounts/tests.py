
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from rest_framework_simplejwt.tokens import RefreshToken


User = get_user_model()


class AuthenticationTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin_user = User.objects.create_superuser(
            email="admin-test@example.com",
            password="TestAdmin#2026",
        )

        cls.student_user = User.objects.create_user(
            email="student-test@example.com",
            password="TestStudent#2026",
            role=User.Role.STUDENT,
        )

    def setUp(self):
        cache.clear()

        self.login_url = reverse("accounts:login")
        self.refresh_url = reverse("accounts:refresh")
        self.logout_url = reverse("accounts:logout")
        self.me_url = reverse("accounts:me")

    def authenticate(self, user):
        refresh = RefreshToken.for_user(user)

        self.client.credentials(
            HTTP_AUTHORIZATION=(
                f"Bearer {refresh.access_token}"
            )
        )

        return refresh

    def test_admin_login_success(self):
        response = self.client.post(
            self.login_url,
            {
                "email": "admin-test@example.com",
                "password": "TestAdmin#2026",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        self.assertEqual(
            response.data["user"]["role"],
            "ADMIN",
        )

    def test_student_login_success(self):
        response = self.client.post(
            self.login_url,
            {
                "email": "student-test@example.com",
                "password": "TestStudent#2026",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["user"]["role"],
            "STUDENT",
        )

    def test_invalid_password(self):
        response = self.client.post(
            self.login_url,
            {
                "email": "admin-test@example.com",
                "password": "incorrect-password",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_unauthenticated_profile_access(self):
        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_authenticated_profile_access(self):
        self.authenticate(self.student_user)

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["email"],
            self.student_user.email,
        )

        self.assertNotIn("password", response.data)

    def test_token_refresh(self):
        refresh = RefreshToken.for_user(
            self.student_user
        )

        response = self.client.post(
            self.refresh_url,
            {"refresh": str(refresh)},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_old_refresh_token_rejected(self):
        refresh = RefreshToken.for_user(
            self.student_user
        )

        payload = {"refresh": str(refresh)}

        first_response = self.client.post(
            self.refresh_url,
            payload,
            format="json",
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )

        second_response = self.client.post(
            self.refresh_url,
            payload,
            format="json",
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_logout_blacklists_refresh_token(self):
        refresh = self.authenticate(
            self.student_user
        )

        response = self.client.post(
            self.logout_url,
            {"refresh": str(refresh)},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.client.credentials()

        refresh_response = self.client.post(
            self.refresh_url,
            {"refresh": str(refresh)},
            format="json",
        )

        self.assertEqual(
            refresh_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_cannot_logout_another_user(self):
        self.authenticate(self.student_user)

        admin_refresh = RefreshToken.for_user(
            self.admin_user
        )

        response = self.client.post(
            self.logout_url,
            {"refresh": str(admin_refresh)},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_inactive_user_cannot_login(self):
        self.student_user.is_active = False
        self.student_user.save(
            update_fields=["is_active"]
        )

        response = self.client.post(
            self.login_url,
            {
                "email": self.student_user.email,
                "password": "TestStudent#2026",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )



from rest_framework.test import APIRequestFactory

from common.permissions import (
    IsAdmin,
    IsStudent,
    IsAdminOrStudentOwner,
)

from types import SimpleNamespace


class RolePermissionTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        cls.admin_user = User.objects.create_superuser(
            email="role-admin@example.com",
            password="TestAdmin#2026",
        )

        cls.student_user = User.objects.create_user(
            email="role-student@example.com",
            password="TestStudent#2026",
        )

        cls.other_student = User.objects.create_user(
            email="other-student@example.com",
            password="TestOther#2026",
        )

    def make_request(self, user):
        request = APIRequestFactory().get("/")
        request.user = user
        return request

    def test_admin_permission_allows_admin(self):
        request = self.make_request(self.admin_user)

        self.assertTrue(
            IsAdmin().has_permission(request, None)
        )

    def test_admin_permission_denies_student(self):
        request = self.make_request(self.student_user)

        self.assertFalse(
            IsAdmin().has_permission(request, None)
        )

    def test_student_permission_allows_student(self):
        request = self.make_request(self.student_user)

        self.assertTrue(
            IsStudent().has_permission(request, None)
        )

    def test_student_permission_denies_admin(self):
        request = self.make_request(self.admin_user)

        self.assertFalse(
            IsStudent().has_permission(request, None)
        )

    def test_student_can_access_own_record(self):
        request = self.make_request(self.student_user)

        student_record = SimpleNamespace(
            user_id=self.student_user.pk
        )

        self.assertTrue(
            IsAdminOrStudentOwner().has_object_permission(
                request, None, student_record
            )
        )

    def test_student_cannot_access_another_record(self):
        request = self.make_request(self.student_user)

        student_record = SimpleNamespace(
            user_id=self.other_student.pk
        )

        self.assertFalse(
            IsAdminOrStudentOwner().has_object_permission(
                request, None, student_record
            )
        )

    def test_admin_can_access_any_student_record(self):
        request = self.make_request(self.admin_user)

        student_record = SimpleNamespace(
            user_id=self.student_user.pk
        )

        self.assertTrue(
            IsAdminOrStudentOwner().has_object_permission(
                request, None, student_record
            )
        )
