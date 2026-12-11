from importlib.util import module_from_spec, spec_from_file_location

from django.contrib.admin import AdminSite
from django.core.cache import cache
from django.test import RequestFactory, SimpleTestCase, TestCase
from django.test.utils import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIRequestFactory, APITestCase, force_authenticate
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts import urls as accounts_urls
from apps.accounts.models import User
from apps.accounts.views import AdminAccessView, StudentAccessView
from apps.audit.admin import AuditLogAdmin
from apps.audit.models import AuditLog
from apps.courses.admin import CourseAdmin
from apps.courses.models import Course
from apps.students.admin import StudentAdmin
from apps.students.models import Student


class AdminBehaviorTests(TestCase):
    """Verify Django admin permissions and display behavior."""

    @classmethod
    def setUpTestData(cls):
        cls.admin_user = User.objects.create_superuser(
            email="admin-edge@example.com",
            password="TestOnlyAdmin@2026!",
        )

        cls.student_user = User.objects.create_user(
            email="student-admin-edge@example.com",
            password="TestOnlyStudent@2026!",
        )

        cls.course = Course.objects.create(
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
            course=cls.course,
            roll_number="ADMIN001",
            full_name="Admin Test Student",
            phone="9876543210",
        )

        cls.audit = AuditLog.objects.create(
            actor=cls.admin_user,
            actor_id_snapshot=cls.admin_user.pk,
            action=AuditLog.Action.CREATE,
            resource_type=AuditLog.Resource.COURSE,
            resource_id=cls.course.pk,
            metadata={},
        )

    def setUp(self):
        self.factory = RequestFactory()
        self.site = AdminSite()

        self.audit_admin = AuditLogAdmin(
            AuditLog,
            self.site,
        )

        self.course_admin = CourseAdmin(
            Course,
            self.site,
        )

        self.student_admin = StudentAdmin(
            Student,
            self.site,
        )

    def make_request(self, user):
        request = self.factory.get("/admin/")
        request.user = user
        return request

    # ==========================================
    # CATEGORY 1: AUDIT ADMIN SECURITY
    # ==========================================

    def test_01_audit_admin_prevents_creation(self):
        request = self.make_request(self.admin_user)

        self.assertFalse(self.audit_admin.has_add_permission(request))

    def test_02_audit_admin_prevents_modification(self):
        request = self.make_request(self.admin_user)

        self.assertFalse(
            self.audit_admin.has_change_permission(
                request,
                self.audit,
            )
        )

    def test_03_audit_admin_prevents_deletion(self):
        request = self.make_request(self.admin_user)

        self.assertFalse(
            self.audit_admin.has_delete_permission(
                request,
                self.audit,
            )
        )

        self.assertIsNone(self.audit_admin.actions)

    def test_04_active_admin_can_view_audit_logs(self):
        request = self.make_request(self.admin_user)

        self.assertTrue(
            self.audit_admin.has_view_permission(
                request,
                self.audit,
            )
        )

    def test_05_inactive_admin_cannot_view_audit_logs(self):
        self.admin_user.is_active = False

        request = self.make_request(self.admin_user)

        self.assertFalse(
            self.audit_admin.has_view_permission(
                request,
                self.audit,
            )
        )

    def test_06_student_cannot_view_audit_logs(self):
        request = self.make_request(self.student_user)

        self.assertFalse(
            self.audit_admin.has_view_permission(
                request,
                self.audit,
            )
        )

    # ==========================================
    # CATEGORY 2: COURSE ADMIN
    # ==========================================

    def test_07_course_admin_queryset_annotation(self):
        request = self.make_request(self.admin_user)

        with self.assertNumQueries(1):
            courses = list(self.course_admin.get_queryset(request))

        counts = {course.pk: course.student_count for course in courses}

        self.assertEqual(
            counts[self.course.pk],
            1,
        )

        self.assertEqual(
            counts[self.empty_course.pk],
            0,
        )

    def test_08_course_admin_enrollment_display(self):
        request = self.make_request(self.admin_user)

        queryset = self.course_admin.get_queryset(request)

        enrolled_course = queryset.get(pk=self.course.pk)

        empty_course = queryset.get(pk=self.empty_course.pk)

        with self.assertNumQueries(0):
            self.assertEqual(
                self.course_admin.enrolled_students(enrolled_course),
                1,
            )

            self.assertEqual(
                self.course_admin.enrolled_students(empty_course),
                0,
            )

    # ==========================================
    # CATEGORY 3: STUDENT ADMIN
    # ==========================================

    def test_09_student_admin_email_display(self):
        student = Student.objects.select_related(
            "user",
            "course",
        ).get(pk=self.student.pk)

        with self.assertNumQueries(0):
            email = self.student_admin.student_email(student)

        self.assertEqual(
            email,
            self.student_user.email,
        )

    def test_10_student_admin_related_loading(self):
        request = self.make_request(self.admin_user)

        related_fields = self.student_admin.get_list_select_related(request)

        self.assertEqual(
            set(related_fields),
            {"user", "course"},
        )

        self.assertEqual(
            set(self.student_admin.autocomplete_fields),
            {"user", "course"},
        )


class AuthenticationEdgeCaseTests(APITestCase):
    """Verify remaining authentication and RBAC paths."""

    @classmethod
    def setUpTestData(cls):
        cls.admin_user = User.objects.create_superuser(
            email="auth-edge-admin@example.com",
            password="TestOnlyAdmin@2026!",
        )

        cls.student_user = User.objects.create_user(
            email="auth-edge-student@example.com",
            password="TestOnlyStudent@2026!",
        )

    def setUp(self):
        cache.clear()

        self.factory = APIRequestFactory()

        self.logout_url = reverse("accounts:logout")

    def authenticate(self, user):
        refresh = RefreshToken.for_user(user)

        self.client.credentials(HTTP_AUTHORIZATION=(f"Bearer {refresh.access_token}"))

        return refresh

    # ==========================================
    # CATEGORY 4: INVALID LOGOUT TOKENS
    # ==========================================

    def test_11_logout_rejects_malformed_refresh_token(self):
        self.authenticate(self.student_user)

        response = self.client.post(
            self.logout_url,
            {
                "refresh": "invalid-refresh-token",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            str(response.data["refresh"]),
            "Invalid or expired refresh token.",
        )

        self.assertEqual(
            response.data["error_code"],
            "bad_request",
        )

    def test_12_logout_rejects_blacklisted_token(self):
        refresh = self.authenticate(self.student_user)

        refresh.blacklist()

        response = self.client.post(
            self.logout_url,
            {"refresh": str(refresh)},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

        self.assertEqual(
            str(response.data["refresh"]),
            "Invalid or expired refresh token.",
        )

    # ==========================================
    # CATEGORY 5: DEVELOPMENT RBAC VIEWS
    # ==========================================

    def test_13_admin_access_view_success(self):
        request = self.factory.get("/api/v1/auth/test/admin/")

        force_authenticate(
            request,
            user=self.admin_user,
        )

        response = AdminAccessView.as_view()(request)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["message"],
            "Administrator access granted.",
        )

    def test_14_student_access_view_success(self):
        request = self.factory.get("/api/v1/auth/test/student/")

        force_authenticate(
            request,
            user=self.student_user,
        )

        response = StudentAccessView.as_view()(request)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["message"],
            "Student access granted.",
        )

    def test_15_development_views_reject_incorrect_roles(self):
        scenarios = (
            (
                AdminAccessView,
                self.student_user,
            ),
            (
                StudentAccessView,
                self.admin_user,
            ),
        )

        for view_class, user in scenarios:
            with self.subTest(
                view=view_class.__name__,
                role=user.role,
            ):
                request = self.factory.get("/")

                force_authenticate(
                    request,
                    user=user,
                )

                response = view_class.as_view()(request)

                self.assertEqual(
                    response.status_code,
                    status.HTTP_403_FORBIDDEN,
                )


class URLConfigurationTests(SimpleTestCase):
    """Verify development-only route configuration."""

    def load_account_url_names(self):
        spec = spec_from_file_location(
            "apps.accounts._test_urlconf",
            accounts_urls.__file__,
        )

        module = module_from_spec(spec)

        spec.loader.exec_module(module)

        return {pattern.name for pattern in module.urlpatterns}

    # ==========================================
    # CATEGORY 6: DEBUG CONFIGURATION
    # ==========================================

    @override_settings(DEBUG=True)
    def test_16_development_routes_enabled_in_debug(self):
        names = self.load_account_url_names()

        self.assertEqual(
            names,
            {
                "login",
                "refresh",
                "logout",
                "me",
                "admin-access",
                "student-access",
            },
        )

    @override_settings(DEBUG=False)
    def test_17_development_routes_disabled_in_production(self):
        names = self.load_account_url_names()

        self.assertEqual(
            names,
            {
                "login",
                "refresh",
                "logout",
                "me",
            },
        )

        self.assertNotIn(
            "admin-access",
            names,
        )

        self.assertNotIn(
            "student-access",
            names,
        )
