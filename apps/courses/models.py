
from django.core.validators import MinValueValidator
from django.db import models


class Course(models.Model):
    """Represents a course offered to students."""

    course_id = models.BigAutoField(primary_key=True)

    course_name = models.CharField(
        max_length=150,
    )

    course_code = models.CharField(
        max_length=20,
        unique=True,
    )

    course_duration = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text="Course duration in months.",
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        db_table = "courses"

        ordering = ["course_name", "course_id"]

        verbose_name = "Course"
        verbose_name_plural = "Courses"

        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    course_duration__gte=1
                ),
                name="courses_positive_duration",
            ),
        ]

        indexes = [
            models.Index(
                fields=["course_name"],
                name="courses_name_idx",
            ),
        ]

    def __str__(self):
        return f"{self.course_code} - {self.course_name}"
