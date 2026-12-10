import logging

from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler


logger = logging.getLogger("scms")


class ConflictError(APIException):

    status_code = 409

    default_detail = (
        "The operation conflicts with "
        "the current resource state."
    )

    default_code = "conflict"


def custom_exception_handler(exc, context):

    response = exception_handler(exc, context)

    if response is None:

        logger.error(
            "Unhandled API exception: %s",
            type(exc).__name__
        )

        return None

    status_code = response.status_code

    error_codes = {
        400: "bad_request",
        401: "authentication_failed",
        403: "permission_denied",
        404: "not_found",
        405: "method_not_allowed",
        409: "conflict",
        429: "too_many_requests",
    }

    messages = {
        400: "Request validation failed.",
        401: "Authentication is required or invalid.",
        403: "You do not have permission.",
        404: "Requested resource was not found.",
        405: "This HTTP method is not allowed.",
        409: "The operation could not be completed.",
        429: "Too many requests. Try again later.",
    }

    original_data = response.data

    error_data = {
        "success": False,
        "status_code": status_code,
        "error_code": error_codes.get(
            status_code,
            "api_error"
        ),
        "message": messages.get(
            status_code,
            "An API error occurred."
        ),
        "errors": original_data,
    }

    # Preserve existing response fields
    # for backward compatibility.
    if isinstance(original_data, dict):

        response.data = {
            **original_data,
            **error_data
        }

    else:

        response.data = error_data

    return response