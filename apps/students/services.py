from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework_simplejwt.token_blacklist.models import (
    OutstandingToken,
    BlacklistedToken,
)

from apps.accounts.models import User
from apps.courses.models import Course
from apps.students.models import Student
from common.exceptions import ConflictError


class StudentService:

    @staticmethod
    def _lock_student_and_user(student_id):

        try:
            student = Student.objects.select_for_update().get(
                pk=student_id
            )

            user = User.objects.select_for_update().get(
                pk=student.user_id
            )

        except (Student.DoesNotExist, User.DoesNotExist) as exc:
            raise NotFound(
                "Student account no longer exists."
            ) from exc

        if (
            user.role != User.Role.STUDENT
            or user.is_staff
            or user.is_superuser
        ):
            raise ConflictError(
            "The associated account has an invalid "
            "or privileged account configuration."
        )
        return student, user

    @staticmethod
    def _blacklist_refresh_tokens(user):

        tokens = OutstandingToken.objects.filter(
            user=user,
            expires_at__gt=timezone.now()
        )

        for token in tokens.iterator():

            BlacklistedToken.objects.get_or_create(
                token=token
            )

    # ==========================================
    # CREATE STUDENT
    # ==========================================

    @staticmethod
    @transaction.atomic
    def create_student(validated_data):

        data = validated_data.copy()

        email = data.pop("email")
        password = data.pop("password")

        user = User.objects.create_user(
            email=email,
            password=password,
            role=User.Role.STUDENT,
            is_active=True,
            is_staff=False,
            is_superuser=False
        )

        student = Student(
            user=user,
            **data
        )

        student.full_clean()
        student.save()

        return student

    # ==========================================
    # UPDATE STUDENT
    # ==========================================

    @staticmethod
    @transaction.atomic
    def update_student(student, validated_data):

        data = validated_data.copy()

        student, user = (
            StudentService._lock_student_and_user(
                student.pk
            )
        )

        email = data.pop("email", None)
        password = data.pop("password", None)

        if email is not None:
            user.email = email

        if password is not None:
            user.set_password(password)

        if email is not None or password is not None:
            user.full_clean()
            user.save()

        if password is not None:
            StudentService._blacklist_refresh_tokens(
                user
            )

        for field, value in data.items():
            setattr(student, field, value)

        student.full_clean()
        student.save()

        return student

    # ==========================================
    # DELETE STUDENT
    # ==========================================

    @staticmethod
    @transaction.atomic
    def delete_student(student, mode="permanent"):

        allowed_modes = {
            "permanent",
            "deactivate",
            "restrict",
        }

        if mode not in allowed_modes:
            raise ValidationError({
                "mode": "Invalid student deletion mode."
            })

        student, user = (
            StudentService._lock_student_and_user(
                student.pk
            )
        )

        if mode == "restrict":

            if student.course_id is not None:
                raise ConflictError(
                    "Cannot delete a student who is "
                    "currently assigned to a course."
                )

        if mode == "deactivate":

            user.is_active = False

            user.save(
                update_fields=["is_active"]
            )

            StudentService._blacklist_refresh_tokens(
                user
            )

            return

        # Permanent deletion
        StudentService._blacklist_refresh_tokens(
            user
        )

        user.delete()

    # ==========================================
    # ACTIVATE STUDENT ACCOUNT
    # ==========================================

    @staticmethod
    @transaction.atomic
    def activate_student(student):

        student, user = (
            StudentService._lock_student_and_user(
                student.pk
            )
        )

        if not user.is_active:

            user.is_active = True

            user.save(
                update_fields=["is_active"]
            )

        return student

    # ==========================================
    # DEACTIVATE STUDENT ACCOUNT
    # ==========================================

    @staticmethod
    @transaction.atomic
    def deactivate_student(student):

        student, user = (
            StudentService._lock_student_and_user(
                student.pk
            )
        )

        if user.is_active:

            user.is_active = False

            user.save(
                update_fields=["is_active"]
            )

        StudentService._blacklist_refresh_tokens(
            user
        )

        return student

    # ==========================================
    # BULK COURSE REASSIGNMENT
    # ==========================================

    @staticmethod
    @transaction.atomic
    def bulk_reassign_students(student_ids, course):

        students = list(
            Student.objects.select_for_update()
            .filter(pk__in=student_ids)
            .order_by("student_id")
        )

        found_ids = {
            student.pk for student in students
        }

        missing_ids = sorted(
            set(student_ids) - found_ids
        )

        if missing_ids:
            raise ValidationError({
                "student_ids": {
                    "missing": missing_ids
                }
            })

        try:
            target_course = (
                Course.objects.select_for_update()
                .get(pk=course.pk)
            )

        except Course.DoesNotExist as exc:
            raise ValidationError({
                "course_id": "Selected course no longer exists."
            }) from exc

        changed_ids = [
            student.pk
            for student in students
            if student.course_id != target_course.pk
        ]

        if changed_ids:

            from django.utils import timezone

            Student.objects.filter(
                pk__in=changed_ids
            ).update(
                course=target_course,
                updated_at=timezone.now()
            )

        return {
            "message": "Course reassignment completed successfully.",
            "course_id": target_course.pk,
            "course_name": target_course.course_name,
            "requested_count": len(student_ids),
            "updated_count": len(changed_ids),
            "unchanged_count": (
                len(student_ids) - len(changed_ids)
            ),
            "student_ids": student_ids,
        }