from django.db import IntegrityError

from django_filters.rest_framework import (
    DjangoFilterBackend,
)

from rest_framework import (
    filters,
    status,
    viewsets,
)
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
)

from apps.students.models import Student
from apps.students.filters import StudentFilter
from apps.students.services import StudentService
from apps.students.serializers import (
    StudentReadSerializer,
    StudentWriteSerializer,
)
from common.permissions import IsAdmin, IsStudent


@extend_schema_view(
    list=extend_schema(
        tags=["Students"],
        summary="List all students"
    ),
    retrieve=extend_schema(
        tags=["Students"],
        summary="Retrieve student details"
    ),
    create=extend_schema(
        tags=["Students"],
        summary="Register a new student",
        request=StudentWriteSerializer,
        responses={
            201: StudentReadSerializer,
            400: None,
        }
    ),
    update=extend_schema(
        tags=["Students"],
        summary="Update student details",
        request=StudentWriteSerializer,
        responses={
            200: StudentReadSerializer,
            400: None,
        }
    ),
    partial_update=extend_schema(
        tags=["Students"],
        summary="Partially update student details",
        request=StudentWriteSerializer,
        responses={
            200: StudentReadSerializer,
            400: None,
        }
    ),
    destroy=extend_schema(
        tags=["Students"],
        summary="Delete student and associated account",
        responses={
            204: None,
            409: None,
        }
    ),
)
class StudentViewSet(viewsets.ModelViewSet):

    queryset = Student.objects.select_related(
        "user",
        "course"
    ).all()

    serializer_class = StudentReadSerializer

    permission_classes = [
        IsAuthenticated,
        IsAdmin,
    ]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_class = StudentFilter

    search_fields = [
        "full_name",
        "roll_number",
        "user__email",
        "course__course_name",
        "course__course_code",
    ]

    ordering_fields = [
        "student_id",
        "full_name",
        "roll_number",
        "created_at",
        "course__course_name",
    ]

    ordering = [
        "full_name",
        "student_id",
    ]

    def get_serializer_class(self):
        if self.action in [
            "create",
            "update",
            "partial_update",
        ]:
            return StudentWriteSerializer

        return StudentReadSerializer

    def get_permissions(self):
        if self.action == "me":
            return [
                IsAuthenticated(),
                IsStudent(),
            ]

        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        student = serializer.save()

        response_serializer = StudentReadSerializer(
            student,
            context=self.get_serializer_context()
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)

        student = self.get_object()

        serializer = self.get_serializer(
            student,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(
            raise_exception=True
        )

        updated_student = serializer.save()

        response_serializer = StudentReadSerializer(
            updated_student,
            context=self.get_serializer_context()
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK
        )

    def destroy(self, request, *args, **kwargs):
        student = self.get_object()

        try:
            StudentService.delete_student(
                student
            )

        except (IntegrityError, ValueError):
            return Response(
                {
                    "detail": (
                        "Unable to safely delete "
                        "this student account."
                    )
                },
                status=status.HTTP_409_CONFLICT
            )

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )

    @extend_schema(
        tags=["Students"],
        summary="Retrieve authenticated student's profile",
        responses={
            200: StudentReadSerializer,
            404: None,
        },
        filters=False,
    )
    @action(
        detail=False,
        methods=["get"],
        url_path="me",
        filter_backends=[],
        pagination_class=None,
    )
    def me(self, request):
        student = self.get_queryset().filter(
            user=request.user
        ).first()

        if student is None:
            return Response(
                {
                    "detail": (
                        "No student profile is associated "
                        "with this account."
                    )
                },
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = self.get_serializer(
            student
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )