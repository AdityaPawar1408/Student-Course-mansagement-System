from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone

from apps.audit.models import AuditLog
from apps.courses.models import Course
from apps.students.models import Student

class DashboardService:

    @staticmethod
    def get_statistics():

        now = timezone.localtime()

        month_start = now.replace(
            day=1,
            hour=0,
            minute=0,
            second=0,
            microsecond=0
        )

        student_stats = Student.objects.aggregate(
            total_students=Count("student_id"),

            active_students=Count(
                "student_id",
                filter=Q(user__is_active=True)
            ),

            inactive_students=Count(
                "student_id",
                filter=Q(user__is_active=False)
            ),

            new_students_this_month=Count(
                "student_id",
                filter=Q(
                    created_at__gte=month_start,
                    created_at__lte=now
                )
            )
        )

        course_stats = Course.objects.aggregate(
            total_courses=Count(
                "course_id",
                distinct=True
            ),

            courses_with_students=Count(
                "course_id",
                filter=Q(students__isnull=False),
                distinct=True
            ),

            empty_courses=Count(
                "course_id",
                filter=Q(students__isnull=True),
                distinct=True
            )
        )

        total_students = student_stats["total_students"]
        active_students = student_stats["active_students"]
        total_courses = course_stats["total_courses"]

        return {
            **student_stats,
            **course_stats,

            "active_student_percentage": (
                round(active_students / total_students * 100, 2)
                if total_students else 0.0
            ),

            "average_students_per_course": (
                round(total_students / total_courses, 2)
                if total_courses else 0.0
            ),

            "generated_at": now
        }

    @staticmethod
    def get_course_enrollment():

        return Course.objects.annotate(

            total_students=Count("students"),

            active_students=Count(
                "students",
                filter=Q(students__user__is_active=True)
            ),

            inactive_students=Count(
                "students",
                filter=Q(students__user__is_active=False)
            )

        ).values(
            "course_id",
            "course_name",
            "course_code",
            "course_duration",
            "total_students",
            "active_students",
            "inactive_students"

        ).order_by(
            "-total_students",
            "course_name",
            "course_id"
        )
    @staticmethod
    def _shift_month(date, offset):
        """
        Move a date forward or backward by calendar months.
        """

        month_index = (
            date.year * 12
            + date.month - 1
            + offset
        )

        year, month = divmod(month_index, 12)

        return date.replace(
            year=year,
            month=month + 1,
            day=1
        )

    @staticmethod
    def get_registration_trends(months=6):
        """
        Return monthly student registration counts,
        including months with zero registrations.
        """

        now = timezone.localtime()

        current_month = now.replace(
            day=1,
            hour=0,
            minute=0,
            second=0,
            microsecond=0
        )

        start_month = DashboardService._shift_month(
            current_month,
            -(months - 1)
        )

        monthly_records = (
            Student.objects.filter(
                created_at__gte=start_month,
                created_at__lte=now
            )
            .annotate(
                month=TruncMonth(
                    "created_at",
                    tzinfo=timezone.get_current_timezone()
                )
            )
            .values("month")
            .annotate(
                total_students=Count("student_id")
            )
            .order_by("month")
        )

        monthly_counts = {
            record["month"].strftime("%Y-%m"):
                record["total_students"]
            for record in monthly_records
        }

        trends = []

        for index in range(months):

            month_date = DashboardService._shift_month(
                start_month,
                index
            )

            month_key = month_date.strftime("%Y-%m")

            trends.append({
                "month": month_key,
                "month_label": month_date.strftime("%b %Y"),
                "total_students": monthly_counts.get(
                    month_key,
                    0
                )
            })

        return {
            "months": months,

            "start_month": start_month.strftime("%Y-%m"),

            "end_month": current_month.strftime("%Y-%m"),

            "total_registrations": sum(
                item["total_students"]
                for item in trends
            ),

            "trends": trends
        }

    @staticmethod
    def get_popular_courses(limit=5):
        """
        Return the most popular courses based on
        total student enrollment.
        """

        courses = list(
            DashboardService.get_course_enrollment()
            .filter(total_students__gt=0)[:limit]
        )

        return [
            {
                "rank": index,
                **course
            }
            for index, course in enumerate(
                courses,
                start=1
            )
        ]

    @staticmethod
    def get_recent_activity(limit=10):
        """
        Return the most recent administrative
        audit records.
        """

        return AuditLog.objects.order_by(
            "-created_at",
            "-audit_id"
        ).values(
            "audit_id",
            "actor_id_snapshot",
            "action",
            "resource_type",
            "resource_id",
            "metadata",
            "created_at"
        )[:limit]