from contextvars import ContextVar

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

# A fresh dict per request for memos that must not outlive the request. Not keyed by the caller's X-Request-ID.
request_scope_var: ContextVar[dict | None] = ContextVar("request_scope", default=None)


def current_request_id() -> str:
    return request_id_var.get()


def current_request_scope() -> dict | None:
    return request_scope_var.get()
