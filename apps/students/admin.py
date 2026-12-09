
from django.contrib import admin

from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "student_id",
        "roll_number",
        "full_name",
        "student_email",
        "course",
        "phone",
        "created_at",
    )

    search_fields = (
        "roll_number",
        "full_name",
        "user__email",
        "course__course_name",
    )

    list_filter = (
        "course",
        "created_at",
    )

    autocomplete_fields = (
        "user",
        "course",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    list_select_related = (
        "user",
        "course",
    )

    ordering = ("full_name",)

    list_per_page = 20

    @admin.display(
        description="Email",
        ordering="user__email",
    )
    def student_email(self, obj):
        return obj.user.email
