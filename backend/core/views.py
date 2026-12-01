import logging

from django.db import Error, connection
from django.http import JsonResponse
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .envelope import error_body

log = logging.getLogger(__name__)


@extend_schema(
    tags=["core"],
    summary="Liveness and database check",
    responses={200: inline_serializer("Health", {"database": serializers.CharField()})},
)
@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Error:
        log.exception("Health check: database unreachable")
        return Response(error_body("database_unavailable", "The database is not reachable."), status=503)
    return Response({"ok": True, "data": {"database": "ok"}, "meta": {}})


def not_found(request, exception=None):
    """Unknown paths answer in the envelope too (handler404)."""
    return JsonResponse(error_body("not_found", "Not found."), status=404)


def server_error(request):
    return JsonResponse(
        error_body("server_error", "Something went wrong. Quote the request id to support."), status=500
    )
