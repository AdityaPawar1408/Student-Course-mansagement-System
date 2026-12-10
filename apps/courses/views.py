from django.db import IntegrityError, transaction
from django.db.models import Count
from django.db.models.deletion import ProtectedError

from rest_framework.exceptions import NotFound
from common.exceptions import ConflictError

from apps.audit.models import AuditLog
from apps.audit.services import AuditService

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
)

from apps.courses.models import Course
from apps.courses.filters import CourseFilter
from apps.courses.serializers import (
    CourseSerializer,
    CourseStudentSerializer,
    AssignedCourseSerializer,
)
from apps.students.models import Student
from common.permissions import IsAdmin, IsStudent


@extend_schema_view(
    list=extend_schema(
        tags=["Courses"],
        summary="List all courses"
    ),
    retrieve=extend_schema(
        tags=["Courses"],
        summary="Retrieve course details"
    ),
    create=extend_schema(
        tags=["Courses"],
        summary="Create a new course"
    ),
    update=extend_schema(
        tags=["Courses"],
        summary="Update a course"
    ),
    partial_update=extend_schema(
        tags=["Courses"],
        summary="Partially update a course"
    ),
    destroy=extend_schema(
        tags=["Courses"],
        summary="Delete a course",
        responses={
            204: None,
            409: None,
        }
    ),
)
class CourseViewSet(viewsets.ModelViewSet):
    serializer_class = CourseSerializer

    permission_classes = [
        IsAuthenticated,
        IsAdmin,
    ]

    queryset = Course.objects.annotate(
        enrolled_students=Count("students")
    )

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_class = CourseFilter

    search_fields = [
        "course_name",
        "course_code",
    ]

    ordering_fields = [
        "course_name",
        "course_code",
        "course_duration",
        "enrolled_students",
        "created_at",
    ]

    ordering = [
        "course_name",
        "course_id",
    ]

    def get_permissions(self):
        if self.action == "my_course":
            return [
                IsAuthenticated(),
                IsStudent(),
            ]

        return super().get_permissions()

    def perform_create(self, serializer):

        try:

            with transaction.atomic():

                course = serializer.save()

                course.enrolled_students = 0

                AuditService.record(
                    actor=self.request.user,
                    action=AuditLog.Action.CREATE,
                    resource_type=AuditLog.Resource.COURSE,
                    resource_id=course.pk
                )

        except IntegrityError as exc:

            raise ValidationError({
                "course_code": (
                    "Unable to create course. "
                    "Check the course code."
                )
            }) from exc

    def perform_update(self, serializer):

        try:

            with transaction.atomic():

                course = serializer.save()

                AuditService.record(
                    actor=self.request.user,
                    action=AuditLog.Action.UPDATE,
                    resource_type=AuditLog.Resource.COURSE,
                    resource_id=course.pk,
                    metadata={
                        "changed_fields": list(
                            serializer.validated_data.keys()
                        )
                    }
                )

        except IntegrityError as exc:

            raise ValidationError({
                "course_code": (
                    "Unable to update course. "
                    "Check the course code."
                )
            }) from exc
    def destroy(self, request, *args, **kwargs):

        course = self.get_object()

        course_id = course.pk

        try:

            with transaction.atomic():

                course.delete()

                AuditService.record(
                    actor=request.user,
                    action=AuditLog.Action.DELETE,
                    resource_type=AuditLog.Resource.COURSE,
                    resource_id=course_id
                )

        except ProtectedError as exc:
            raise ConflictError(
                "Cannot delete this course because "
                "students are enrolled in it."
            ) from exc

        except IntegrityError as exc:
            raise ConflictError(
                "Unable to safely delete this course."
            ) from exc

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )
    @extend_schema(
        tags=["Courses"],
        summary="List students enrolled in a course",
        responses=CourseStudentSerializer(many=True),
        filters=False,
    )
    @action(
        detail=True,
        methods=["get"],
        url_path="students",
        filter_backends=[],
    )
    def students(self, request, pk=None):
        course = self.get_object()

        students = course.students.select_related(
            "user"
        ).order_by(
            "full_name",
            "student_id"
        )

        page = self.paginate_queryset(students)

        if page is not None:
            serializer = CourseStudentSerializer(
                page,
                many=True
            )

            return self.get_paginated_response(
                serializer.data
            )

        serializer = CourseStudentSerializer(
            students,
            many=True
        )

        return Response(serializer.data)

    @extend_schema(
        tags=["Courses"],
        summary="Retrieve student's assigned course",
        responses={
            200: AssignedCourseSerializer,
            404: None,
        },
        filters=False,
    )
    @action(
        detail=False,
        methods=["get"],
        url_path="my-course",
        filter_backends=[],
        pagination_class=None,
    )
    def my_course(self, request):
        student = Student.objects.select_related(
            "course"
        ).filter(
            user=request.user
        ).first()

        if student is None:
            raise NotFound(
                "No student profile is associated with this account."
            )

        serializer = AssignedCourseSerializer(
            student.course
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )