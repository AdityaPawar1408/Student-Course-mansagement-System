from django.db import models

# Create your models here.

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models


class Student(models.Model):
    """Represents a student enrolled in a course."""

    student_id = models.BigAutoField(primary_key=True)

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.PROTECT,
        related_name="students",
    )

    roll_number = models.CharField(
        max_length=30,
        unique=True,
    )

    full_name = models.CharField(
        max_length=150,
    )

    phone_validator = RegexValidator(
        regex=r"^\+?[0-9]{10,15}$",
        message=(
            "Enter a valid phone number containing "
            "10 to 15 digits."
        ),
    )

    phone = models.CharField(
        max_length=16,
        validators=[phone_validator],
        blank=True,
        default="",
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        db_table = "students"

        ordering = ["full_name", "student_id"]

        verbose_name = "Student"
        verbose_name_plural = "Students"

        indexes = [
            models.Index(
                fields=["full_name"],
                name="students_name_idx",
            ),

            models.Index(
                fields=["created_at"],
                name="students_created_idx"
              ),
        ]

    def clean(self):
        super().clean()

        if self.user_id and not self.user.is_student:
            raise ValidationError(
                {
                    "user": (
                        "Only users with the STUDENT role "
                        "can have a student profile."
                    )
                }
            )

    def __str__(self):
        return f"{self.roll_number} - {self.full_name}"

    @property
    def email(self):
        return self.user.email
