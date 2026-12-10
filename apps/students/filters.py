import django_filters

from apps.students.models import Student


class StudentFilter(django_filters.FilterSet):
    course_id = django_filters.NumberFilter(
        field_name="course_id"
    )

    course_code = django_filters.CharFilter(
        field_name="course__course_code",
        lookup_expr="iexact"
    )

    roll_number = django_filters.CharFilter(
        field_name="roll_number",
        lookup_expr="iexact"
    )

    is_active = django_filters.BooleanFilter(
        field_name="user__is_active"
    )

    class Meta:
        model = Student

        fields = [
            "course_id",
            "course_code",
            "roll_number",
            "is_active",
        ]