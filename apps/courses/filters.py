import django_filters

from apps.courses.models import Course


class CourseFilter(django_filters.FilterSet):
    min_duration = django_filters.NumberFilter(
        field_name="course_duration",
        lookup_expr="gte"
    )

    max_duration = django_filters.NumberFilter(
        field_name="course_duration",
        lookup_expr="lte"
    )

    course_code = django_filters.CharFilter(
        field_name="course_code",
        lookup_expr="iexact"
    )

    class Meta:
        model = Course
        fields = [
            "course_code",
            "course_duration",
        ]