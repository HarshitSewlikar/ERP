"""C-01: the unit and the year come only from the token (section 4.4, 6.3)."""

import uuid
from datetime import date

import pytest
from rest_framework_simplejwt.tokens import AccessToken

from core import scoping
from core.fy import parse_claim
from users.models import User

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data, pytest.mark.urls("core.tests.scoping_urls")]

SCOPE = "/api/test/scope/"


def test_scope_comes_from_the_token(api, sign_in):
    sign_in("sales", unit="2", year="04/2025")
    response = api.get(SCOPE)
    assert response.status_code == 200
    assert response.json()["data"] == {"profcen_cd": "2", "start": "2025-04-01", "end": "2026-03-31"}


@pytest.mark.parametrize(
    "request_kwargs",
    [
        {"path": SCOPE + "?profcen_cd=2"},
        {"path": SCOPE + "?PROFCEN_CD=2"},
        {"path": SCOPE + "?profit_centre=2"},
        {"path": SCOPE, "HTTP_X_PROFCEN_CD": "2"},
        {"path": SCOPE, "HTTP_X_PROFIT_CENTRE": "2"},
    ],
)
def test_naming_another_unit_in_query_or_header_is_403(api, sign_in, request_kwargs):
    sign_in("sales", unit="1")
    response = api.get(**request_kwargs)
    assert response.status_code == 403
    error = response.json()["error"]
    assert error["code"] == "profit_centre_mismatch"
    assert error["details"] == {"profcen_cd": ["2"]}


@pytest.mark.parametrize(
    "body",
    [
        {"profcen_cd": "2"},
        {"Profcen": "2"},
        {"lines": [{"item": "x"}, {"profcen_cd": "2"}]},
    ],
)
def test_naming_another_unit_in_the_body_or_a_line_is_403(api, sign_in, body):
    sign_in("sales", unit="1")
    response = api.post(SCOPE, body, format="json")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "profit_centre_mismatch"


def test_naming_the_session_unit_itself_is_harmless(api, sign_in):
    sign_in("sales", unit="1")
    assert api.get(SCOPE + "?profcen_cd=1").status_code == 200
    assert api.post(SCOPE, {"profcen_cd": " 1 "}, format="json").status_code == 200


def test_a_unit_of_measure_is_not_a_unit(api, sign_in):
    sign_in("sales", unit="1")
    assert api.post(SCOPE, {"unit": "KG", "lines": [{"unit": "NOS"}]}, format="json").status_code == 200


def _token_without(claim: str) -> str:
    user = User.objects.get(user_name="sales")
    token = AccessToken.for_user(user)
    token["sid"] = uuid.uuid4().hex
    token["profcen_cd"] = "1"
    token["financial_year"] = "04/2026-03/2027"
    del token[claim]
    return str(token)


@pytest.mark.parametrize("claim", ["profcen_cd", "financial_year"])
def test_a_token_without_unit_or_year_is_400(api, claim):
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {_token_without(claim)}")
    response = api.get(SCOPE)
    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "session_incomplete"
    assert error["message"] == "Your session has no profit centre / financial year. Please sign in again."


def test_a_token_without_a_session_id_is_refused(api):
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {_token_without('sid')}")
    assert api.get(SCOPE).status_code == 401


def test_no_token_is_401(api):
    response = api.get(SCOPE)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"


def test_fy_filter_and_sql_use_start_and_next_day():
    fy = parse_claim("04/2026-03/2027")
    assert scoping.fy_filter("inv_date", fy) == {"inv_date__gte": date(2026, 4, 1), "inv_date__lt": date(2027, 4, 1)}
    sql, params = scoping.fy_sql("h.inv_date", fy)
    assert sql == "h.inv_date >= %s AND h.inv_date < %s"
    assert params == [date(2026, 4, 1), date(2027, 4, 1)]


@pytest.mark.parametrize("column", ["inv_date; drop table x", "a b", "", "1abc"])
def test_fy_sql_refuses_anything_but_a_column_name(column):
    with pytest.raises(ValueError):
        scoping.fy_sql(column, parse_claim("04/2026-03/2027"))
