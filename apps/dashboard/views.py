
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from drf_spectacular.utils import extend_schema

from apps.dashboard.serializers import (
    DashboardStatsSerializer,
    CourseEnrollmentSerializer,
    RegistrationTrendsQuerySerializer,
    RegistrationTrendsSerializer,
    PopularCoursesQuerySerializer,
    PopularCourseSerializer,
    RecentActivityQuerySerializer,
    RecentActivitySerializer,
)

from drf_spectacular.utils import OpenApiExample

from common.schema import (
    ADMIN_READ_ERROR_RESPONSES,
    ANALYTICS_ERROR_RESPONSES,
)

from apps.dashboard.services import DashboardService

from common.permissions import IsAdmin


class DashboardViewSet(viewsets.GenericViewSet):

    permission_classes = [
        IsAuthenticated,
        IsAdmin
    ]

    serializer_class = DashboardStatsSerializer

    pagination_class = None

    filter_backends = []

    from drf_spectacular.utils import (
    extend_schema,
    OpenApiExample,
)

    @extend_schema(
        tags=["Dashboard"],
        summary="Retrieve dashboard statistics",
        description=(
            "Returns consolidated student and course "
            "statistics for administrators, including "
            "active accounts, inactive accounts, "
            "current-month registrations, enrollment "
            "averages and course availability."
        ),
        responses={
            200: DashboardStatsSerializer,
            **ADMIN_READ_ERROR_RESPONSES,
        },
        examples=[
            OpenApiExample(
                "Dashboard statistics",
                value={
                    "total_students": 6,
                    "active_students": 4,
                    "inactive_students": 2,
                    "new_students_this_month": 2,
                    "total_courses": 4,
                    "courses_with_students": 3,
                    "empty_courses": 1,
                    "active_student_percentage": 66.67,
                    "average_students_per_course": 1.5,
                    "generated_at": "2026-12-11T06:00:00Z"
                },
                response_only=True,
                status_codes=["200"]
            )
        ]
    )
    @action(
        detail=False,
        methods=["get"],
        url_path="stats"
    )
    def stats(self, request):

        statistics = DashboardService.get_statistics()

        serializer = DashboardStatsSerializer(statistics)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @extend_schema(
        tags=["Dashboard"],
        summary="Retrieve course-wise enrollment",
        description=(
            "Returns enrollment statistics for every "
            "course, including courses with no students. "
            "Enrollment includes both active and inactive "
            "student accounts. Results are ordered by "
            "total enrollment in descending order."
        ),
        responses={
            200: CourseEnrollmentSerializer(many=True),
            **ADMIN_READ_ERROR_RESPONSES,
        }
    )
    @action(
        detail=False,
        methods=["get"],
        url_path="course-enrollment"
    )
    def course_enrollment(self, request):

        enrollment = DashboardService.get_course_enrollment()

        serializer = CourseEnrollmentSerializer(
            enrollment,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @extend_schema(
        tags=["Dashboard"],
        summary="Retrieve monthly registration trends",
        description=(
            "Returns chronological monthly registration "
            "counts for existing student profiles. "
            "The reporting period includes the current "
            "calendar month. Months without registrations "
            "are returned with zero counts. Permanently "
            "deleted student profiles are not included."
        ),
        parameters=[
            RegistrationTrendsQuerySerializer
        ],
        responses={
            200: RegistrationTrendsSerializer,
            **ANALYTICS_ERROR_RESPONSES,
        },
        examples=[
            OpenApiExample(
                "Three-month registration report",
                value={
                    "months": 3,
                    "start_month": "2026-10",
                    "end_month": "2026-12",
                    "total_registrations": 4,
                    "trends": [
                        {
                            "month": "2026-10",
                            "month_label": "Oct 2026",
                            "total_students": 0
                        },
                        {
                            "month": "2026-11",
                            "month_label": "Nov 2026",
                            "total_students": 2
                        },
                        {
                            "month": "2026-12",
                            "month_label": "Dec 2026",
                            "total_students": 2
                        }
                    ]
                },
                response_only=True,
                status_codes=["200"]
            )
        ]
    )
    @action(
        detail=False,
        methods=["get"],
        url_path="registration-trends"
    )
    def registration_trends(self, request):

        query_serializer = RegistrationTrendsQuerySerializer(
            data=request.query_params
        )

        query_serializer.is_valid(
            raise_exception=True
        )

        months = query_serializer.validated_data["months"]

        result = DashboardService.get_registration_trends(
            months=months
        )

        serializer = RegistrationTrendsSerializer(
            result
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
    @extend_schema(
        tags=["Dashboard"],
        summary="Retrieve popular courses",
        description=(
            "Returns courses ranked by total enrollment, "
            "including active and inactive students. "
            "Courses without students are excluded. "
            "Equal enrollment counts are resolved by "
            "course name and course ID. "
            "Ranks start at one."
        ),
        parameters=[
            PopularCoursesQuerySerializer
        ],
        responses={
            200: PopularCourseSerializer(many=True),
            **ANALYTICS_ERROR_RESPONSES,
        }
    )
    @action(
        detail=False,
        methods=["get"],
        url_path="popular-courses"
    )
    def popular_courses(self, request):

        query_serializer = PopularCoursesQuerySerializer(
            data=request.query_params
        )

        query_serializer.is_valid(
            raise_exception=True
        )

        limit = query_serializer.validated_data["limit"]

        courses = DashboardService.get_popular_courses(
            limit=limit
        )

        serializer = PopularCourseSerializer(
            courses,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    
    @extend_schema(
        tags=["Dashboard"],
        summary="Retrieve recent administrative activity",
        description=(
            "Returns recent administrative operations "
            "recorded by the application audit service. "
            "Results are ordered by creation timestamp "
            "and audit ID in descending order. "
            "The endpoint does not include unrecorded "
            "direct database or shell operations."
        ),
        parameters=[
            RecentActivityQuerySerializer
        ],
        responses={
            200: RecentActivitySerializer(many=True),
            **ANALYTICS_ERROR_RESPONSES,
        }
    )
    @action(
        detail=False,
        methods=["get"],
        url_path="recent-activity"
    )
    def recent_activity(self, request):

        query_serializer = RecentActivityQuerySerializer(
            data=request.query_params
        )

        query_serializer.is_valid(
            raise_exception=True
        )

        limit = query_serializer.validated_data["limit"]

        activities = DashboardService.get_recent_activity(
            limit=limit
        )

        serializer = RecentActivitySerializer(
            activities,
            many=True
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )