from rest_framework import serializers


class APIErrorSerializer(serializers.Serializer):
    """
    Common schema for handled API exceptions.
    """

    success = serializers.BooleanField(
        default=False
    )

    status_code = serializers.IntegerField()

    error_code = serializers.CharField()

    message = serializers.CharField()

    errors = serializers.JSONField()