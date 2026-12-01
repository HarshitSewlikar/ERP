"""The JSON contract of section 4.3.

Success: {"ok": true, "data": ..., "meta": {...}}
Error:   {"ok": false, "error": {"code", "message", "details", "request_id"}}
"""

import logging

from django.core.exceptions import PermissionDenied
from django.http import Http404
from rest_framework import exceptions as drf
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response

from .errors import ERPError
from .request_context import current_request_id

log = logging.getLogger(__name__)


def error_body(code: str, message: str, details=None) -> dict:
    return {
        "ok": False,
        "error": {
            "code": code,
            "message": message,
            "details": details if details is not None else {},
            "request_id": current_request_id(),
        },
    }


class EnvelopeJSONRenderer(JSONRenderer):
    """Wraps a successful body as {"ok": true, "data": ...}; bodies that already carry "ok" pass through."""

    def render(self, data, accepted_media_type=None, renderer_context=None):
        response = (renderer_context or {}).get("response")
        if response is not None and response.status_code == 204:
            return b""
        if not (isinstance(data, dict) and "ok" in data):
            data = {"ok": True, "data": data, "meta": {}}
        return super().render(data, accepted_media_type, renderer_context)


_DRF_CODES = {
    drf.NotAuthenticated: "not_authenticated",
    drf.AuthenticationFailed: "authentication_failed",
    drf.PermissionDenied: "permission_denied",
    drf.NotFound: "not_found",
    drf.MethodNotAllowed: "method_not_allowed",
    drf.NotAcceptable: "not_acceptable",
    drf.UnsupportedMediaType: "unsupported_media_type",
    drf.Throttled: "throttled",
    drf.ParseError: "parse_error",
    drf.ValidationError: "validation_error",
}


def exception_handler(exc, context):
    # rest_framework.views reads DEFAULT_RENDERER_CLASSES (this module) when it is first imported.
    from rest_framework.views import exception_handler as drf_exception_handler

    if isinstance(exc, ERPError):
        return Response(error_body(exc.code, exc.message, exc.details), status=exc.status)

    if isinstance(exc, Http404):
        exc = drf.NotFound()
    elif isinstance(exc, PermissionDenied):
        exc = drf.PermissionDenied()

    response = drf_exception_handler(exc, context)
    if response is None:
        log.exception("Unhandled error")
        return Response(
            error_body("server_error", "Something went wrong. Quote the request id to support."), status=500
        )

    code = next((c for cls, c in _DRF_CODES.items() if isinstance(exc, cls)), "error")
    if isinstance(exc, drf.ValidationError):
        details = exc.detail if isinstance(exc.detail, dict) else {"non_field_errors": exc.detail}
        message = "Please correct the highlighted fields."
    else:
        details = {}
        message = str(exc.detail) if hasattr(exc, "detail") else str(exc)
    if isinstance(exc, drf.Throttled) and exc.wait:
        details = {"retry_after_seconds": int(exc.wait)}
        message = "Too many attempts. Please wait and try again."
    response.data = error_body(code, message, details)
    return response
