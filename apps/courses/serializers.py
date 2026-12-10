from rest_framework import serializers

from apps.courses.models import Course
from apps.students.models import Student


class CourseSerializer(serializers.ModelSerializer):
    enrolled_students = serializers.IntegerField(
        read_only=True
    )

    class Meta:
        model = Course
        fields = [
            "course_id",
            "course_name",
            "course_code",
            "course_duration",
            "enrolled_students",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "course_id",
            "enrolled_students",
            "created_at",
            "updated_at",
        ]

    def validate_course_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Course name cannot be empty."
            )

        return value

    def validate_course_code(self, value):
        value = value.strip().upper()

        if not value:
            raise serializers.ValidationError(
                "Course code cannot be empty."
            )

        queryset = Course.objects.filter(
            course_code__iexact=value
        )

        if self.instance is not None:
            queryset = queryset.exclude(
                pk=self.instance.pk
            )

        if queryset.exists():
            raise serializers.ValidationError(
                "A course with this code already exists."
            )

        return value

    def validate_course_duration(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "Course duration must be at least 1 month."
            )

        return value


class CourseStudentSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    class Meta:
        model = Student
        fields = [
            "student_id",
            "roll_number",
            "full_name",
            "email",
            "phone",
        ]

        read_only_fields = fields


class AssignedCourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = [
            "course_id",
            "course_name",
            "course_code",
            "course_duration",
        ]

        read_only_fields = fields