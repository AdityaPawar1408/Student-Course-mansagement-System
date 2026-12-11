
from datetime import datetime, timedelta, timezone as dt_timezone
from unittest.mock import patch

from django.core.cache import cache
from django.urls import reverse
from django.test import override_settings
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.audit.services import AuditService
from apps.courses.models import Course
from apps.students.models import Student

from apps.dashboard.services import DashboardService


@override_settings(USE_TZ=True, TIME_ZONE="UTC")
class DashboardAPITests(APITestCase):

    # ==========================================
    # TEST DATABASE FIXTURES
    # ==========================================

    REPORT_NOW = datetime(
        2026, 12, 15, 12, 0, 0,
        tzinfo=dt_timezone.utc
    )

    @classmethod
    def setUpTestData(cls):

        cls.admin = User.objects.create_superuser(
            email="dashboard-admin@example.com",
            password="DashboardAdmin@2026!"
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

        cls.cloud_course = Course.objects.create(
            course_name="Cloud Computing",
            course_code="CL101",
            course_duration=4
        )

        fixtures = [
            (cls.python_course, True, 12),
            (cls.python_course, True, 12),
            (cls.python_course, False, 11),
            (cls.data_course, True, 11),
            (cls.data_course, False, 9),
            (cls.ai_course, True, 7),
        ]

        cls.students = []

        for index, fixture in enumerate(
            fixtures,
            start=1
        ):

            course, is_active, month = fixture

            user = User.objects.create_user(
                email=f"dashboard-student{index}@example.com",
                password="DashboardStudent@2026!",
                role=User.Role.STUDENT,
                is_active=is_active
            )

            student = Student.objects.create(
                user=user,
                course=course,
                roll_number=f"DASH{index:03d}",
                full_name=f"Dashboard Student {index}",
                phone="9876543210"
            )

            registration_date = datetime(
                2026,
                month,
                5,
                10,
                0,
                0,
                tzinfo=dt_timezone.utc
            )

            # auto_now_add fields are overridden
            # using queryset.update() for test fixtures.

            Student.objects.filter(
                pk=student.pk
            ).update(
                created_at=registration_date
            )

            student.refresh_from_db()

            cls.students.append(student)

        cls.student_user = cls.students[0].user

        cls.inactive_user = cls.students[2].user

    def setUp(self):

        cache.clear()

        timezone_context = timezone.override("UTC")
        timezone_context.__enter__()

        self.addCleanup(
            timezone_context.__exit__,
            None,
            None,
            None
        )

        self.stats_url = reverse(
            "dashboard:dashboard-stats"
        )

        self.enrollment_url = reverse(
            "dashboard:dashboard-course-enrollment"
        )

        self.trends_url = reverse(
            "dashboard:dashboard-registration-trends"
        )

        self.popular_url = reverse(
            "dashboard:dashboard-popular-courses"
        )

        self.activity_url = reverse(
            "dashboard:dashboard-recent-activity"
        )

        self.dashboard_urls = [
            self.stats_url,
            self.enrollment_url,
            self.trends_url,
            self.popular_url,
            self.activity_url
        ]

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

    def report_time(self):

        # Freeze only dashboard reporting time.
        # JWT expiration checks use real time.

        return patch(
            "apps.dashboard.services.timezone.localtime",
            return_value=self.REPORT_NOW
        )

    def get_report(self, url, params=None):

        with self.report_time():

            return self.client.get(
                url,
                data=params or {}
            )

    def create_audit_records(self, count=3):

        records = []

        for index in range(count):

            audit = AuditService.record(
                actor=self.admin,
                action=AuditLog.Action.UPDATE,
                resource_type=AuditLog.Resource.STUDENT,
                resource_id=self.students[0].pk,
                metadata={
                    "changed_fields": ["phone"]
                }
            )

            AuditLog.objects.filter(
                pk=audit.pk
            ).update(
                created_at=(
                    self.REPORT_NOW
                    + timedelta(seconds=index)
                )
            )

            audit.refresh_from_db()

            records.append(audit)

        return records

    # ==========================================
    # CATEGORY 1:
    # DASHBOARD STATISTICS
    # 7 TESTS
    # ==========================================

    def test_01_dashboard_statistics_success(self):

        response = self.get_report(self.stats_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        expected_fields = {
            "total_students",
            "active_students",
            "inactive_students",
            "new_students_this_month",
            "total_courses",
            "courses_with_students",
            "empty_courses",
            "active_student_percentage",
            "average_students_per_course",
            "generated_at"
        }

        self.assertEqual(
            set(response.data.keys()),
            expected_fields
        )

    def test_02_dashboard_student_counts(self):

        response = self.get_report(self.stats_url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["total_students"],
            6
        )

        self.assertEqual(
            response.data["active_students"],
            4
        )

        self.assertEqual(
            response.data["inactive_students"],
            2
        )

        self.assertEqual(
            response.data["total_students"],
            response.data["active_students"]
            + response.data["inactive_students"]
        )

    def test_03_dashboard_course_counts(self):

        response = self.get_report(self.stats_url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["total_courses"],
            4
        )

        self.assertEqual(
            response.data["courses_with_students"],
            3
        )

        self.assertEqual(
            response.data["empty_courses"],
            1
        )

    def test_04_dashboard_derived_metrics(self):

        response = self.get_report(self.stats_url)

        self.assertEqual(response.status_code, 200)

        self.assertAlmostEqual(
            response.data["active_student_percentage"],
            66.67,
            places=2
        )

        self.assertAlmostEqual(
            response.data["average_students_per_course"],
            1.5,
            places=2
        )

    def test_05_dashboard_current_month_registrations(self):

        response = self.get_report(self.stats_url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["new_students_this_month"],
            2
        )

    def test_06_dashboard_empty_database(self):

        Student.objects.all().delete()
        Course.objects.all().delete()

        response = self.get_report(self.stats_url)

        self.assertEqual(response.status_code, 200)

        zero_fields = [
            "total_students",
            "active_students",
            "inactive_students",
            "new_students_this_month",
            "total_courses",
            "courses_with_students",
            "empty_courses",
            "active_student_percentage",
            "average_students_per_course"
        ]

        for field in zero_fields:

            with self.subTest(field=field):

                self.assertEqual(
                    response.data[field],
                    0
                )

    def test_07_dashboard_reflects_account_status_change(self):

        student = self.students[0]

        deactivate_url = reverse(
            "students:student-deactivate",
            args=[student.pk]
        )

        response = self.client.post(deactivate_url)

        self.assertEqual(response.status_code, 200)

        response = self.get_report(self.stats_url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["total_students"],
            6
        )

        self.assertEqual(
            response.data["active_students"],
            3
        )

        self.assertEqual(
            response.data["inactive_students"],
            3
        )

        self.assertEqual(
            response.data["active_student_percentage"],
            50.0
        )

    # ==========================================
    # CATEGORY 2:
    # COURSE-WISE ENROLLMENT
    # 5 TESTS
    # ==========================================

    def test_08_course_enrollment_success(self):

        response = self.client.get(
            self.enrollment_url
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.data),
            4
        )

    def test_09_course_enrollment_accurate_counts(self):

        response = self.client.get(
            self.enrollment_url
        )

        self.assertEqual(response.status_code, 200)

        courses = {
            item["course_code"]: item
            for item in response.data
        }

        expected = {
            "PY101": (3, 2, 1),
            "DS101": (2, 1, 1),
            "AI101": (1, 1, 0),
            "CL101": (0, 0, 0)
        }

        for code, counts in expected.items():

            with self.subTest(course=code):

                course = courses[code]

                self.assertEqual(
                    (
                        course["total_students"],
                        course["active_students"],
                        course["inactive_students"]
                    ),
                    counts
                )

    def test_10_course_enrollment_includes_empty_courses(self):

        response = self.client.get(
            self.enrollment_url
        )

        self.assertEqual(response.status_code, 200)

        cloud = next(
            item for item in response.data
            if item["course_code"] == "CL101"
        )

        self.assertEqual(
            cloud["total_students"],
            0
        )

        self.assertEqual(
            cloud["active_students"],
            0
        )

        self.assertEqual(
            cloud["inactive_students"],
            0
        )

    def test_11_course_enrollment_ordering(self):

        response = self.client.get(
            self.enrollment_url
        )

        self.assertEqual(response.status_code, 200)

        course_codes = [
            item["course_code"]
            for item in response.data
        ]

        self.assertEqual(
            course_codes,
            ["PY101", "DS101", "AI101", "CL101"]
        )

    def test_12_course_enrollment_after_reassignment(self):

        student = self.students[0]

        detail_url = reverse(
            "students:student-detail",
            args=[student.pk]
        )

        response = self.client.patch(
            detail_url,
            {
                "course_id": self.cloud_course.pk
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            self.enrollment_url
        )

        self.assertEqual(response.status_code, 200)

        courses = {
            item["course_code"]: item
            for item in response.data
        }

        self.assertEqual(
            courses["PY101"]["total_students"],
            2
        )

        self.assertEqual(
            courses["CL101"]["total_students"],
            1
        )

        self.assertEqual(
            sum(
                item["total_students"]
                for item in response.data
            ),
            6
        )

    # ==========================================
    # CATEGORY 3:
    # REGISTRATION TRENDS
    # 7 TESTS
    # ==========================================

    def test_13_registration_trends_default_period(self):

        response = self.get_report(self.trends_url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["months"],
            6
        )

        self.assertEqual(
            len(response.data["trends"]),
            6
        )

        self.assertEqual(
            response.data["start_month"],
            "2026-07"
        )

        self.assertEqual(
            response.data["end_month"],
            "2026-12"
        )

    def test_14_registration_trends_monthly_counts(self):

        response = self.get_report(
            self.trends_url,
            {"months": 6}
        )

        self.assertEqual(response.status_code, 200)

        expected = {
            "2026-07": 1,
            "2026-08": 0,
            "2026-09": 1,
            "2026-10": 0,
            "2026-11": 2,
            "2026-12": 2
        }

        actual = {
            item["month"]: item["total_students"]
            for item in response.data["trends"]
        }

        self.assertEqual(actual, expected)

        self.assertEqual(
            response.data["total_registrations"],
            6
        )

    def test_15_registration_trends_zero_filled_months(self):

        response = self.get_report(
            self.trends_url,
            {"months": 6}
        )

        self.assertEqual(response.status_code, 200)

        trends = response.data["trends"]

        self.assertEqual(
            [item["month"] for item in trends],
            [
                "2026-07",
                "2026-08",
                "2026-09",
                "2026-10",
                "2026-11",
                "2026-12"
            ]
        )

        self.assertEqual(
            trends[1]["total_students"],
            0
        )

        self.assertEqual(
            trends[3]["total_students"],
            0
        )

    def test_16_registration_trends_custom_period(self):

        response = self.get_report(
            self.trends_url,
            {"months": 3}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["months"],
            3
        )

        self.assertEqual(
            response.data["start_month"],
            "2026-10"
        )

        self.assertEqual(
            response.data["total_registrations"],
            4
        )

        self.assertEqual(
            len(response.data["trends"]),
            3
        )

    def test_17_registration_trends_year_boundary(self):

        response = self.get_report(
            self.trends_url,
            {"months": 13}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["start_month"],
            "2025-12"
        )

        self.assertEqual(
            response.data["end_month"],
            "2026-12"
        )

        self.assertEqual(
            len(response.data["trends"]),
            13
        )

        self.assertEqual(
            response.data["total_registrations"],
            6
        )

    def test_18_registration_trends_invalid_months(self):

        invalid_values = [
            0,
            -1,
            25,
            "abc",
            "2.5"
        ]

        for value in invalid_values:

            with self.subTest(months=value):

                response = self.get_report(
                    self.trends_url,
                    {"months": value}
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST
                )

                self.assertFalse(
                    response.data["success"]
                )

                self.assertEqual(
                    response.data["error_code"],
                    "bad_request"
                )

                self.assertIn(
                    "months",
                    response.data["errors"]
                )

    def test_19_registration_trends_empty_and_future_records(self):

        # Existing records outside the requested
        # reporting range must not be counted.

        Student.objects.all().update(
            created_at=(
                self.REPORT_NOW
                + timedelta(days=1)
            )
        )

        response = self.get_report(
            self.trends_url,
            {"months": 6}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["total_registrations"],
            0
        )

        self.assertEqual(
            len(response.data["trends"]),
            6
        )

        self.assertTrue(
            all(
                item["total_students"] == 0
                for item in response.data["trends"]
            )
        )

        # Completely empty student table.

        Student.objects.all().delete()

        response = self.get_report(
            self.trends_url,
            {"months": 6}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.data["total_registrations"],
            0
        )

        self.assertEqual(
            len(response.data["trends"]),
            6
        )

    # ==========================================
    # CATEGORY 4:
    # POPULAR COURSES
    # 5 TESTS
    # ==========================================

    def test_20_popular_courses_ranking(self):

        response = self.client.get(
            self.popular_url
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            [
                item["course_code"]
                for item in response.data
            ],
            ["PY101", "DS101", "AI101"]
        )

        self.assertEqual(
            [
                item["rank"]
                for item in response.data
            ],
            [1, 2, 3]
        )

    def test_21_popular_courses_custom_limit(self):

        response = self.client.get(
            self.popular_url,
            {"limit": 2}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.data),
            2
        )

        self.assertEqual(
            response.data[0]["course_code"],
            "PY101"
        )

        self.assertEqual(
            response.data[1]["course_code"],
            "DS101"
        )

    def test_22_popular_courses_excludes_empty_courses(self):

        response = self.client.get(
            self.popular_url,
            {"limit": 50}
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotIn(
            "CL101",
            [
                item["course_code"]
                for item in response.data
            ]
        )

        Student.objects.all().delete()

        response = self.client.get(
            self.popular_url
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(response.data, [])

    def test_23_popular_courses_invalid_limit(self):

        for value in [0, -1, 51, "abc", "1.5"]:

            with self.subTest(limit=value):

                response = self.client.get(
                    self.popular_url,
                    {"limit": value}
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST
                )

                self.assertIn(
                    "limit",
                    response.data["errors"]
                )

    def test_24_popular_courses_tie_breaking(self):

        # Move one Python student to AI.
        # Python, Data Science and AI now have
        # two students each.

        Student.objects.filter(
            pk=self.students[0].pk
        ).update(
            course=self.ai_course
        )

        response = self.client.get(
            self.popular_url
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            [
                item["total_students"]
                for item in response.data
            ],
            [2, 2, 2]
        )

        self.assertEqual(
            [
                item["course_code"]
                for item in response.data
            ],
            ["AI101", "DS101", "PY101"]
        )

        self.assertEqual(
            [
                item["rank"]
                for item in response.data
            ],
            [1, 2, 3]
        )

    # ==========================================
    # CATEGORY 5:
    # RECENT ADMINISTRATIVE ACTIVITY
    # 4 TESTS
    # ==========================================

    def test_25_recent_activity_order_and_default_limit(self):

        records = self.create_audit_records(
            count=12
        )

        response = self.client.get(
            self.activity_url
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.data),
            10
        )

        expected_ids = [
            record.pk
            for record in reversed(records)
        ][:10]

        self.assertEqual(
            [
                item["audit_id"]
                for item in response.data
            ],
            expected_ids
        )

    def test_26_recent_activity_custom_limit_and_ties(self):

        records = self.create_audit_records(
            count=5
        )

        # Give all audit records the same timestamp.
        # audit_id must provide stable ordering.

        AuditLog.objects.filter(
            pk__in=[
                record.pk
                for record in records
            ]
        ).update(
            created_at=self.REPORT_NOW
        )

        response = self.client.get(
            self.activity_url,
            {"limit": 2}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.data),
            2
        )

        self.assertEqual(
            [
                item["audit_id"]
                for item in response.data
            ],
            [
                records[-1].pk,
                records[-2].pk
            ]
        )

    def test_27_recent_activity_empty_and_invalid_limit(self):

        response = self.client.get(
            self.activity_url
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(response.data, [])

        for value in [0, -1, 101, "abc"]:

            with self.subTest(limit=value):

                response = self.client.get(
                    self.activity_url,
                    {"limit": value}
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST
                )

                self.assertIn(
                    "limit",
                    response.data["errors"]
                )

    def test_28_recent_activity_reflects_new_operation(self):

        course_list_url = reverse(
            "courses:course-list"
        )

        response = self.client.post(
            course_list_url,
            {
                "course_name": "Machine Learning",
                "course_code": "ML101",
                "course_duration": 6
            },
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        course_id = response.data["course_id"]

        response = self.client.get(
            self.activity_url
        )

        self.assertEqual(response.status_code, 200)

        latest = response.data[0]

        self.assertEqual(
            latest["action"],
            AuditLog.Action.CREATE
        )

        self.assertEqual(
            latest["resource_type"],
            AuditLog.Resource.COURSE
        )

        self.assertEqual(
            latest["resource_id"],
            course_id
        )

        self.assertEqual(
            latest["actor_id_snapshot"],
            self.admin.pk
        )

        self.assertNotIn("password", latest)
        self.assertNotIn("access", latest)
        self.assertNotIn("refresh", latest)

    # ==========================================
    # CATEGORY 6:
    # AUTHENTICATION AND RBAC
    # 4 TESTS
    # ==========================================

    def test_29_admin_can_access_all_dashboard_endpoints(self):

        for url in self.dashboard_urls:

            with self.subTest(url=url):

                response = self.get_report(url)

                self.assertEqual(
                    response.status_code,
                    status.HTTP_200_OK
                )

    def test_30_student_cannot_access_dashboard(self):

        self.authenticate(self.student_user)

        for url in self.dashboard_urls:

            with self.subTest(url=url):

                response = self.get_report(url)

                self.assertEqual(
                    response.status_code,
                    status.HTTP_403_FORBIDDEN
                )

                self.assertEqual(
                    response.data["error_code"],
                    "permission_denied"
                )

    
    def test_31_anonymous_and_inactive_users_rejected(self):

        # Test anonymous access.
        self.client.credentials()

        for url in self.dashboard_urls:

            with self.subTest(
                url=url,
                user="anonymous"
            ):

                response = self.get_report(url)

                self.assertEqual(
                    response.status_code,
                    status.HTTP_401_UNAUTHORIZED
                )

        # Temporarily activate the student account.
        user = self.inactive_user

        user.is_active = True
        user.save(update_fields=["is_active"])

        # Generate JWT while the account is active.
        self.authenticate(user)

        # Deactivate the account after token generation.
        user.is_active = False
        user.save(update_fields=["is_active"])

        user.refresh_from_db()

        self.assertFalse(user.is_active)

        # Verify that the previously issued JWT
        # cannot access any dashboard endpoint.
        for url in self.dashboard_urls:

            with self.subTest(
                url=url,
                user="inactive"
            ):

                response = self.get_report(url)

                self.assertEqual(
                    response.status_code,
                    status.HTTP_401_UNAUTHORIZED
                )

                self.assertEqual(
                    response.data["error_code"],
                    "authentication_failed"
                )

    def test_32_dashboard_endpoints_are_read_only(self):

        for url in self.dashboard_urls:

            for method in ["post", "put", "patch", "delete"]:

                with self.subTest(
                    url=url,
                    method=method
                ):

                    request_method = getattr(
                        self.client,
                        method
                    )

                    response = request_method(
                        url,
                        {},
                        format="json"
                    )

                    self.assertEqual(
                        response.status_code,
                        status.HTTP_405_METHOD_NOT_ALLOWED
                    )

    # ==========================================
    # CATEGORY 7:
    # DATABASE QUERY OPTIMIZATION
    # 3 TESTS
    # ==========================================

    def test_33_dashboard_statistics_uses_two_queries(self):

        with self.report_time():

            with self.assertNumQueries(2):

                result = (
                    DashboardService.get_statistics()
                )

        self.assertEqual(
            result["total_students"],
            6
        )

    def test_34_course_analytics_use_single_queries(self):

        with self.assertNumQueries(1):

            enrollment = list(
                DashboardService.get_course_enrollment()
            )

        self.assertEqual(
            len(enrollment),
            4
        )

        with self.assertNumQueries(1):

            popular = (
                DashboardService.get_popular_courses(
                    limit=3
                )
            )

        self.assertEqual(
            len(popular),
            3
        )

    def test_35_trends_and_activity_use_single_queries(self):

        self.create_audit_records(count=5)

        with self.report_time():

            for months in [1, 6, 12, 24]:

                with self.subTest(months=months):

                    with self.assertNumQueries(1):

                        trends = (
                            DashboardService
                            .get_registration_trends(
                                months=months
                            )
                        )

                    self.assertEqual(
                        len(trends["trends"]),
                        months
                    )

        with self.assertNumQueries(1):

            activities = list(
                DashboardService.get_recent_activity(
                    limit=3
                )
            )

        self.assertEqual(
            len(activities),
            3
        )
