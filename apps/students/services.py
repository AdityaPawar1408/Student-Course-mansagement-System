from django.db import transaction

from apps.accounts.models import User
from apps.students.models import Student


class StudentService:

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

    @staticmethod
    @transaction.atomic
    def update_student(student, validated_data):
        data = validated_data.copy()

        # Lock the student record during modification.
        student = Student.objects.select_for_update().get(
            pk=student.pk
        )

        user = User.objects.select_for_update().get(
            pk=student.user_id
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

        for field, value in data.items():
            setattr(student, field, value)

        student.full_clean()
        student.save()

        return student

    @staticmethod
    @transaction.atomic
    def delete_student(student):
        student = Student.objects.select_for_update().get(
            pk=student.pk
        )

        user = User.objects.select_for_update().get(
            pk=student.user_id
        )

        if user.role != User.Role.STUDENT:
            raise ValueError(
                "Only student accounts can be deleted "
                "through this operation."
            )

        # Deleting the user cascades to the student profile.
        user.delete()