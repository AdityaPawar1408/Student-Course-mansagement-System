
from django.contrib import admin
from django.db.models import Count

from .models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        "course_id",
        "course_name",
        "course_code",
        "course_duration",
        "enrolled_students",
        "created_at",
    )

    search_fields = (
        "course_name",
        "course_code",
    )

    list_filter = ("course_duration",)

    ordering = ("course_name",)

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    list_per_page = 20

    def get_queryset(self, request):
        queryset = super().get_queryset(request)

        return queryset.annotate(
            student_count=Count("students")
        )

    @admin.display(
        description="Enrolled Students",
        ordering="student_count",
    )
    def enrolled_students(self, obj):
        return obj.student_count
