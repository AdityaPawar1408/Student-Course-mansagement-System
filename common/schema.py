from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiResponse,
)

from common.serializers import APIErrorSerializer


BAD_REQUEST_RESPONSE = OpenApiResponse(
    response=APIErrorSerializer,
    description="Invalid request or query parameters.",
    examples=[
        OpenApiExample(
            "Validation error",
            value={
                "success": False,
                "status_code": 400,
                "error_code": "bad_request",
                "message": "Request validation failed.",
                "errors": {
                    "months": [
                        "Ensure this value is less than or equal to 24."
                    ]
                }
            },
            response_only=True,
            status_codes=["400"]
        )
    ]
)


UNAUTHORIZED_RESPONSE = OpenApiResponse(
    response=APIErrorSerializer,
    description="Missing, invalid or expired authentication.",
    examples=[
        OpenApiExample(
            "Authentication required",
            value={
                "success": False,
                "status_code": 401,
                "error_code": "authentication_failed",
                "message": "Authentication is required or invalid.",
                "errors": {
                    "detail": (
                        "Authentication credentials "
                        "were not provided."
                    )
                }
            },
            response_only=True,
            status_codes=["401"]
        )
    ]
)


FORBIDDEN_RESPONSE = OpenApiResponse(
    response=APIErrorSerializer,
    description="The authenticated user lacks permission.",
    examples=[
        OpenApiExample(
            "Permission denied",
            value={
                "success": False,
                "status_code": 403,
                "error_code": "permission_denied",
                "message": "You do not have permission.",
                "errors": {
                    "detail": "Administrator access is required."
                }
            },
            response_only=True,
            status_codes=["403"]
        )
    ]
)


NOT_FOUND_RESPONSE = OpenApiResponse(
    response=APIErrorSerializer,
    description="The requested resource was not found."
)


CONFLICT_RESPONSE = OpenApiResponse(
    response=APIErrorSerializer,
    description="The operation conflicts with the current resource state."
)


RATE_LIMIT_RESPONSE = OpenApiResponse(
    response=APIErrorSerializer,
    description="Too many requests. Try again later."
)


ADMIN_READ_ERROR_RESPONSES = {
    401: UNAUTHORIZED_RESPONSE,
    403: FORBIDDEN_RESPONSE,
}


ANALYTICS_ERROR_RESPONSES = {
    400: BAD_REQUEST_RESPONSE,
    **ADMIN_READ_ERROR_RESPONSES,
}