"""Errors a service raises. The exception handler turns each into the error envelope of section 4.3."""

from typing import Any


class ERPError(Exception):
    status = 400
    code = "bad_request"
    default_message = "The request could not be processed."

    def __init__(
        self,
        message: str | None = None,
        *,
        code: str | None = None,
        details: Any = None,
        status: int | None = None,
    ):
        super().__init__(message or self.default_message)
        self.message = message or self.default_message
        if code:
            self.code = code
        if status:
            self.status = status
        self.details = details if details is not None else {}


class ValidationFailed(ERPError):
    """All problems of one request, together (house rule 7). details: {field: [messages]} or per line."""

    status = 400
    code = "validation_error"
    default_message = "Please correct the highlighted fields."


class NotAuthenticated(ERPError):
    status = 401
    code = "not_authenticated"
    default_message = "Please sign in."


class Forbidden(ERPError):
    status = 403
    code = "permission_denied"
    default_message = "You do not have permission to do this."


class NotFound(ERPError):
    status = 404
    code = "not_found"
    default_message = "Not found."


class Conflict(ERPError):
    status = 409
    code = "conflict"
    default_message = "The request conflicts with the current state."


class PreconditionFailed(ERPError):
    status = 412
    code = "precondition_failed"
    default_message = "This record was changed by someone else. Reload it and try again."


class Locked(ERPError):
    status = 423
    code = "account_locked"
    default_message = "This account is locked."


class PreconditionRequired(ERPError):
    status = 428
    code = "precondition_required"
    default_message = "This change needs the record's version (If-Match header)."


class ServiceUnavailable(ERPError):
    status = 503
    code = "service_unavailable"
    default_message = "The service is not available."
