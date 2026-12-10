from django.contrib.auth.password_validation import (
    validate_password,
)
from django.core.exceptions import (
    ValidationError as DjangoValidationError,
)
from django.db import IntegrityError

from rest_framework import serializers

from apps.accounts.models import User
from apps.courses.models import Course
from apps.students.models import Student
from apps.students.services import StudentService


class StudentCourseSerializer(serializers.ModelSerializer):

    class Meta:
        model = Course

        fields = [
            "course_id",
            "course_name",
            "course_code",
            "course_duration",
        ]

        read_only_fields = fields


class StudentReadSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    is_active = serializers.BooleanField(
        source="user.is_active",
        read_only=True
    )

    course = StudentCourseSerializer(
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
            "is_active",
            "course",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields


class StudentWriteSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        max_length=254
    )

    password = serializers.CharField(
        write_only=True,
        required=False,
        trim_whitespace=False,
        max_length=128,
        style={"input_type": "password"}
    )

    course_id = serializers.PrimaryKeyRelatedField(
        source="course",
        queryset=Course.objects.all()
    )

    class Meta:
        model = Student

        fields = [
            "student_id",
            "roll_number",
            "full_name",
            "email",
            "password",
            "phone",
            "course_id",
        ]

        read_only_fields = [
            "student_id",
        ]

    def validate_email(self, value):
        value = value.strip().lower()

        queryset = User.objects.filter(
            email__iexact=value
        )

        if self.instance is not None:
            queryset = queryset.exclude(
                pk=self.instance.user_id
            )

        if queryset.exists():
            raise serializers.ValidationError(
                "A user with this email already exists."
            )

        return value

    def validate_roll_number(self, value):
        value = value.strip().upper()

        if not value:
            raise serializers.ValidationError(
                "Roll number cannot be empty."
            )

        queryset = Student.objects.filter(
            roll_number__iexact=value
        )

        if self.instance is not None:
            queryset = queryset.exclude(
                pk=self.instance.pk
            )

        if queryset.exists():
            raise serializers.ValidationError(
                "This roll number is already registered."
            )

        return value

    def validate_full_name(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Full name cannot be empty."
            )

        return value

    def validate(self, attrs):
        password = attrs.get("password")

        if self.instance is None and not password:
            raise serializers.ValidationError({
                "password": (
                    "Password is required "
                    "when registering a student."
                )
            })

        if password is not None:
            if self.instance is not None:
                email = attrs.get(
                    "email",
                    self.instance.user.email
                )
            else:
                email = attrs.get("email")

            candidate_user = User(
                email=email,
                role=User.Role.STUDENT
            )

            try:
                validate_password(
                    password,
                    user=candidate_user
                )

            except DjangoValidationError as exc:
                raise serializers.ValidationError({
                    "password": exc.messages
                }) from exc

        return attrs

    def create(self, validated_data):
        try:
            return StudentService.create_student(
                validated_data
            )

        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                exc.message_dict
                if hasattr(exc, "message_dict")
                else exc.messages
            ) from exc

        except IntegrityError as exc:
            raise serializers.ValidationError({
                "detail": (
                    "Unable to register student. "
                    "Check the email, roll number "
                    "and selected course."
                )
            }) from exc

    def update(self, instance, validated_data):
        try:
            return StudentService.update_student(
                instance,
                validated_data
            )

        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                exc.message_dict
                if hasattr(exc, "message_dict")
                else exc.messages
            ) from exc

        except IntegrityError as exc:
            raise serializers.ValidationError({
                "detail": (
                    "Unable to update student. "
                    "Check the email, roll number "
                    "and selected course."
                )
            }) from exc

class StudentDeletionSerializer(serializers.Serializer):

    mode = serializers.ChoiceField(
        choices=[
            "permanent",
            "deactivate",
            "restrict",
        ],
        default="permanent"
    )


class BulkCourseReassignmentSerializer(serializers.Serializer):

    student_ids = serializers.ListField(
        child=serializers.IntegerField(
            min_value=1
        ),
        allow_empty=False,
        max_length=100
    )

    course_id = serializers.PrimaryKeyRelatedField(
        source="course",
        queryset=Course.objects.all()
    )

    def validate_student_ids(self, value):

        if len(value) != len(set(value)):
            raise serializers.ValidationError(
                "Duplicate student IDs are not allowed."
            )

        return value


class BulkCourseReassignmentResponseSerializer(
    serializers.Serializer
):

    message = serializers.CharField()

    course_id = serializers.IntegerField()

    course_name = serializers.CharField()

    requested_count = serializers.IntegerField()

    updated_count = serializers.IntegerField()

    unchanged_count = serializers.IntegerField()

    student_ids = serializers.ListField(
        child=serializers.IntegerField()
    )