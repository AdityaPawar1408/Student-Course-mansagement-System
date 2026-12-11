
from rest_framework import serializers


class DashboardStatsSerializer(serializers.Serializer):

    total_students = serializers.IntegerField(read_only=True)

    active_students = serializers.IntegerField(read_only=True)

    inactive_students = serializers.IntegerField(read_only=True)

    new_students_this_month = serializers.IntegerField(
        read_only=True
    )

    total_courses = serializers.IntegerField(read_only=True)

    courses_with_students = serializers.IntegerField(
        read_only=True
    )

    empty_courses = serializers.IntegerField(read_only=True)

    active_student_percentage = serializers.FloatField(
        read_only=True
    )

    average_students_per_course = serializers.FloatField(
        read_only=True
    )

    generated_at = serializers.DateTimeField(read_only=True)


class CourseEnrollmentSerializer(serializers.Serializer):

    course_id = serializers.IntegerField(read_only=True)

    course_name = serializers.CharField(read_only=True)

    course_code = serializers.CharField(read_only=True)

    course_duration = serializers.IntegerField(read_only=True)

    total_students = serializers.IntegerField(read_only=True)

    active_students = serializers.IntegerField(read_only=True)

    inactive_students = serializers.IntegerField(read_only=True)


class RegistrationTrendsQuerySerializer(serializers.Serializer):

    months = serializers.IntegerField(
        required=False,
        default=6,
        min_value=1,
        max_value=24,
        help_text=(
            "Number of calendar months, including "
            "the current month."
        )
    )


class PopularCoursesQuerySerializer(serializers.Serializer):

    limit = serializers.IntegerField(
        required=False,
        default=5,
        min_value=1,
        max_value=50,
        help_text="Maximum number of ranked courses."
    )


class RecentActivityQuerySerializer(serializers.Serializer):

    limit = serializers.IntegerField(
        required=False,
        default=10,
        min_value=1,
        max_value=100,
        help_text="Maximum number of recent audit records."
    )

class MonthlyRegistrationSerializer(serializers.Serializer):

    month = serializers.CharField(
        read_only=True
    )

    month_label = serializers.CharField(
        read_only=True
    )

    total_students = serializers.IntegerField(
        read_only=True
    )


class RegistrationTrendsSerializer(serializers.Serializer):

    months = serializers.IntegerField(
        read_only=True
    )

    start_month = serializers.CharField(
        read_only=True
    )

    end_month = serializers.CharField(
        read_only=True
    )

    total_registrations = serializers.IntegerField(
        read_only=True
    )

    trends = MonthlyRegistrationSerializer(
        many=True,
        read_only=True
    )


class PopularCourseSerializer(CourseEnrollmentSerializer):

    rank = serializers.IntegerField(
        read_only=True
    )


class RecentActivitySerializer(serializers.Serializer):

    audit_id = serializers.IntegerField(
        read_only=True
    )

    actor_id_snapshot = serializers.IntegerField(
        read_only=True,
        allow_null=True
    )

    action = serializers.CharField(
        read_only=True
    )

    resource_type = serializers.CharField(
        read_only=True
    )

    resource_id = serializers.IntegerField(
        read_only=True,
        allow_null=True
    )

    metadata = serializers.JSONField(
        read_only=True
    )

    created_at = serializers.DateTimeField(
        read_only=True
    )

class MonthlyRegistrationSerializer(serializers.Serializer):

    month = serializers.CharField(
        read_only=True
    )

    month_label = serializers.CharField(
        read_only=True
    )

    total_students = serializers.IntegerField(
        read_only=True
    )


class RegistrationTrendsSerializer(serializers.Serializer):

    months = serializers.IntegerField(
        read_only=True
    )

    start_month = serializers.CharField(
        read_only=True
    )

    end_month = serializers.CharField(
        read_only=True
    )

    total_registrations = serializers.IntegerField(
        read_only=True
    )

    trends = MonthlyRegistrationSerializer(
        many=True,
        read_only=True
    )


class PopularCourseSerializer(CourseEnrollmentSerializer):

    rank = serializers.IntegerField(
        read_only=True
    )


class RecentActivitySerializer(serializers.Serializer):

    audit_id = serializers.IntegerField(
        read_only=True
    )

    actor_id_snapshot = serializers.IntegerField(
        read_only=True,
        allow_null=True
    )

    action = serializers.CharField(
        read_only=True
    )

    resource_type = serializers.CharField(
        read_only=True
    )

    resource_id = serializers.IntegerField(
        read_only=True,
        allow_null=True
    )

    metadata = serializers.JSONField(
        read_only=True
    )

    created_at = serializers.DateTimeField(
        read_only=True
    )