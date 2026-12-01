"""The API contract of section 4.3 and the skeleton's 'done when' of 6.1."""

import logging

import pytest
from django.db import DatabaseError, InterfaceError
from django.test import RequestFactory

from core.concurrency import compute_etag, require_if_match
from core.errors import PreconditionFailed, PreconditionRequired
from core.log_filters import RequestIdFilter
from core.request_context import current_request_id


@pytest.mark.django_db
def test_health_answers_ok_and_checks_the_database(api):
    response = api.get("/api/health/")
    assert response.status_code == 200
    assert response.json() == {"ok": True, "data": {"database": "ok"}, "meta": {}}


@pytest.mark.django_db
@pytest.mark.parametrize("failure", [DatabaseError("down"), InterfaceError("login failed")])
def test_health_reports_an_unreachable_database_as_503(api, monkeypatch, failure):
    def broken(*args, **kwargs):
        raise failure

    monkeypatch.setattr("core.views.connection.cursor", broken)
    response = api.get("/api/health/")
    assert response.status_code == 503
    body = response.json()
    assert body["ok"] is False
    assert body["error"]["code"] == "database_unavailable"


def test_every_response_carries_a_request_id(api):
    response = api.get("/api/no-such-endpoint/")
    assert len(response["X-Request-ID"]) == 32


def test_a_safe_caller_request_id_is_kept(api):
    response = api.get("/api/health/", HTTP_X_REQUEST_ID="trace-abc12345")
    assert response["X-Request-ID"] == "trace-abc12345"


def test_django_request_log_lines_carry_the_request_id(api):
    records = []

    class Capture(logging.Handler):
        def emit(self, record):
            records.append(record)

    handler = Capture()
    handler.addFilter(RequestIdFilter())
    logger = logging.getLogger("django.request")
    logger.addHandler(handler)
    try:
        response = api.get("/api/no-such-endpoint/", HTTP_X_REQUEST_ID="trace-log-12345")
    finally:
        logger.removeHandler(handler)
    assert response.status_code == 404
    assert [r.request_id for r in records] == ["trace-log-12345"]
    assert current_request_id() == "-"


@pytest.mark.parametrize("unsafe", ["short", "has space in it!", "x" * 65, "line\nbreak-1234"])
def test_an_unsafe_caller_request_id_is_replaced(api, unsafe):
    response = api.get("/api/health/", HTTP_X_REQUEST_ID=unsafe)
    assert response["X-Request-ID"] != unsafe


@pytest.mark.django_db
def test_errors_use_the_error_envelope_with_the_request_id(api):
    response = api.post("/api/auth/login/init/", {}, format="json", HTTP_X_REQUEST_ID="req-envelope-1")
    assert response.status_code == 400
    body = response.json()
    assert body["ok"] is False
    assert set(body["error"]) == {"code", "message", "details", "request_id"}
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["request_id"] == "req-envelope-1"
    assert set(body["error"]["details"]) == {"user_name", "password"}


def test_wrong_method_is_an_enveloped_405(api):
    response = api.get("/api/auth/login/init/")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"


def test_etag_changes_when_any_column_changes():
    row = {"code": "1", "desc": "Unit 1", "inuse": "Y"}
    assert compute_etag(row) == compute_etag(dict(row))
    assert compute_etag(row) != compute_etag({**row, "inuse": "N"})


def test_if_match_missing_is_428_and_stale_is_412():
    factory = RequestFactory()
    current = compute_etag({"a": 1})
    with pytest.raises(PreconditionRequired):
        require_if_match(factory.put("/x"), current)
    with pytest.raises(PreconditionFailed):
        require_if_match(factory.put("/x", HTTP_IF_MATCH='"stale"'), current)
    require_if_match(factory.put("/x", HTTP_IF_MATCH=current), current)
    require_if_match(factory.put("/x", HTTP_IF_MATCH="W/" + current), current)
