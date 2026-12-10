from django.db import IntegrityError, transaction
from common.exceptions import ConflictError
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
    OpenApiParameter,
)

from apps.students.models import Student
from apps.students.filters import StudentFilter
from apps.students.services import StudentService
from apps.students.serializers import (
    StudentReadSerializer,
    StudentWriteSerializer,
    StudentDeletionSerializer,
    BulkCourseReassignmentSerializer,
    BulkCourseReassignmentResponseSerializer,
)
from common.permissions import IsAdmin, IsStudent

from apps.audit.models import AuditLog
from apps.audit.services import AuditService

from common.exceptions import ConflictError

from rest_framework.exceptions import NotFound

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
    summary="Delete or deactivate student",
    parameters=[
        OpenApiParameter(
            name="mode",
            type=str,
            location=OpenApiParameter.QUERY,
            enum=[
                "permanent",
                "deactivate",
                "restrict",
            ],
            default="permanent",
            description="Student deletion strategy."
        )
    ],
    responses={
        204: None,
        400: None,
        404: None,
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

    @transaction.atomic
    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        student = serializer.save()

        AuditService.record(
            actor=request.user,
            action=AuditLog.Action.CREATE,
            resource_type=AuditLog.Resource.STUDENT,
            resource_id=student.pk,
            metadata={
                "course_id": student.course_id
            }
        )

        response_serializer = StudentReadSerializer(
            student,
            context=self.get_serializer_context()
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )

    @transaction.atomic
    def update(self, request, *args, **kwargs):

        partial = kwargs.pop("partial", False)

        student = self.get_object()

        student = Student.objects.select_for_update().get(
            pk=student.pk
        )

        old_course_id = student.course_id

        serializer = self.get_serializer(
            student,
            data=request.data,
            partial=partial
        )

        serializer.is_valid(
            raise_exception=True
        )

        changed_fields = [
            field
            for field in serializer.validated_data.keys()
            if field != "password"
        ]

        updated_student = serializer.save()

        action = AuditLog.Action.UPDATE

        metadata = {
            "changed_fields": changed_fields
        }

        if old_course_id != updated_student.course_id:

            action = AuditLog.Action.REASSIGN

            metadata.update({
                "old_course_id": old_course_id,
                "new_course_id": updated_student.course_id
            })

        AuditService.record(
            actor=request.user,
            action=action,
            resource_type=AuditLog.Resource.STUDENT,
            resource_id=updated_student.pk,
            metadata=metadata
        )

        response_serializer = StudentReadSerializer(
            updated_student,
            context=self.get_serializer_context()
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK
        )
        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK
        )

    def destroy(self, request, *args, **kwargs):

        student = self.get_object()

        serializer = StudentDeletionSerializer(
            data=request.query_params
        )

        serializer.is_valid(
            raise_exception=True
        )

        mode = serializer.validated_data["mode"]

        student_id = student.pk

        try:

            with transaction.atomic():

                StudentService.delete_student(
                    student,
                    mode=mode
                )

                action = (
                    AuditLog.Action.DEACTIVATE
                    if mode == "deactivate"
                    else AuditLog.Action.DELETE
                )

                AuditService.record(
                    actor=request.user,
                    action=action,
                    resource_type=AuditLog.Resource.STUDENT,
                    resource_id=student_id,
                    metadata={
                        "mode": mode
                    }
                )

        except IntegrityError as exc:

            raise ConflictError(
                "Unable to safely delete this student account."
            ) from exc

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
            raise NotFound(
                "No student profile is associated with this account."
            )

        serializer = self.get_serializer(
            student
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @extend_schema(
        tags=["Students"],
        summary="Activate student account",
        request=None,
        responses={
            200: StudentReadSerializer,
            404: None,
            409: None,
        }
    )
    @action(
        detail=True,
        methods=["post"],
        url_path="activate",
        filter_backends=[]
    )
    @transaction.atomic
    def activate(self, request, pk=None):

        student = self.get_object()

        student = StudentService.activate_student(
            student
        )

        AuditService.record(
            actor=request.user,
            action=AuditLog.Action.ACTIVATE,
            resource_type=AuditLog.Resource.STUDENT,
            resource_id=student.pk,
            metadata={
                "new_is_active": True
            }
        )

        serializer = StudentReadSerializer(student)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
    @extend_schema(
        tags=["Students"],
        summary="Deactivate student account",
        request=None,
        responses={
            200: StudentReadSerializer,
            404: None,
            409: None,
        }
    )
    @action(
        detail=True,
        methods=["post"],
        url_path="deactivate",
        filter_backends=[]
    )
    @transaction.atomic
    def deactivate(self, request, pk=None):

        student = self.get_object()

        student = StudentService.deactivate_student(
            student
        )

        AuditService.record(
            actor=request.user,
            action=AuditLog.Action.DEACTIVATE,
            resource_type=AuditLog.Resource.STUDENT,
            resource_id=student.pk,
            metadata={
                "new_is_active": False
            }
        )

        serializer = StudentReadSerializer(student)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @extend_schema(
        tags=["Students"],
        summary="Reassign multiple students to a course",
        request=BulkCourseReassignmentSerializer,
        responses={
            200: BulkCourseReassignmentResponseSerializer,
            400: None,
            409: None,
        }
    )
    @action(
        detail=False,
        methods=["post"],
        url_path="bulk-reassign",
        filter_backends=[],
        pagination_class=None
    )
    def bulk_reassign(self, request):

        serializer = BulkCourseReassignmentSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        try:

            with transaction.atomic():

                result = (
                    StudentService.bulk_reassign_students(
                        student_ids=serializer.validated_data[
                            "student_ids"
                        ],
                        course=serializer.validated_data[
                            "course"
                        ]
                    )
                )

                AuditService.record(
                    actor=request.user,
                    action=AuditLog.Action.BULK_REASSIGN,
                    resource_type=AuditLog.Resource.STUDENT,
                    metadata={
                        "student_ids": result["student_ids"],
                        "course_id": result["course_id"],
                        "requested_count": result[
                            "requested_count"
                        ],
                        "updated_count": result[
                            "updated_count"
                        ],
                        "unchanged_count": result[
                            "unchanged_count"
                        ]
                    }
                )

        except IntegrityError as exc:

            raise ConflictError(
                "Unable to complete course reassignment."
            ) from exc

        response_serializer = (
            BulkCourseReassignmentResponseSerializer(
                result
            )
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK
        )