import re
import uuid

from .request_context import request_id_var, request_scope_var

_SAFE_ID = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


class RequestIdMiddleware:
    """Gives every request an id: the caller's X-Request-ID when it is safe to log, else a new one.

    The id stays set until request_finished (core.apps), because Django logs 4xx/5xx responses after the
    middleware chain has returned.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        incoming = request.headers.get("X-Request-ID", "")
        request_id = incoming if _SAFE_ID.match(incoming) else uuid.uuid4().hex
        request.request_id = request_id
        request_id_var.set(request_id)
        request_scope_var.set({})
        response = self.get_response(request)
        response["X-Request-ID"] = request_id
        return response


def clear_request_id(**kwargs) -> None:
    request_id_var.set("-")
    request_scope_var.set(None)
