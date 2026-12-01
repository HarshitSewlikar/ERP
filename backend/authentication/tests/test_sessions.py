"""B-05 refresh, B-06 logout, B-07 switch-context (section 4.4 and the acceptance checks of 6.2)."""

from datetime import timedelta

import pytest
from django.conf import settings
from django.test import override_settings
from rest_framework.test import APIClient
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import AccessToken

from authentication import tokens
from authentication.models import LoginEvent
from core.fy import parse_claim
from core.models import FinancialYearRow, ProfitCentre
from users.models import User, UserProfcen

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data]

REFRESH = "/api/auth/token/refresh/"
LOGOUT = "/api/auth/logout/"
SWITCH = "/api/auth/switch-context/"


def csrf(client: APIClient) -> dict:
    return {"HTTP_X_CSRF_TOKEN": client.cookies[settings.CSRF_COOKIE_NAME_ERP].value}


def refresh_cookie(client: APIClient) -> str:
    return client.cookies[settings.REFRESH_COOKIE_NAME].value


def do_refresh(client: APIClient):
    return client.post(REFRESH, **csrf(client))


# --- refresh -------------------------------------------------------------------------------------------------


def test_refresh_issues_a_new_pair_for_the_same_session(api, sign_in):
    first = AccessToken(sign_in("sales", unit="2", year="04/2025"))
    old_refresh = refresh_cookie(api)
    response = do_refresh(api)
    assert response.status_code == 200, response.json()
    data = response.json()["data"]
    assert set(data) == {"access", "refresh_in_cookie", "session_timeout"}
    assert response["Cache-Control"] == "no-store"
    second = AccessToken(data["access"])
    for claim in ("sid", "user_id", "profcen_cd", "financial_year", "role_name"):
        assert second[claim] == first[claim]
    assert second["jti"] != first["jti"]
    assert refresh_cookie(api) != old_refresh


def test_refresh_rotates_the_old_refresh_token_is_refused(api, sign_in):
    sign_in("sales")
    old_refresh = refresh_cookie(api)
    assert do_refresh(api).status_code == 200
    api.cookies[settings.REFRESH_COOKIE_NAME] = old_refresh
    response = do_refresh(api)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "session_ended"
    assert BlacklistedToken.objects.filter(token__token=old_refresh).exists()


def test_refresh_without_the_csrf_header_is_403(api, sign_in):
    sign_in("sales")
    response = api.post(REFRESH)
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"


def test_refresh_with_a_wrong_csrf_header_is_403(api, sign_in):
    sign_in("sales")
    response = api.post(REFRESH, HTTP_X_CSRF_TOKEN="not-the-cookie")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"


def test_refresh_without_the_cookie_is_401(api):
    api.cookies[settings.CSRF_COOKIE_NAME_ERP] = "abc"
    response = api.post(REFRESH, HTTP_X_CSRF_TOKEN="abc")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "session_ended"


def test_refresh_with_a_garbage_cookie_is_401_and_clears_the_cookies(api):
    api.cookies[settings.CSRF_COOKIE_NAME_ERP] = "abc"
    api.cookies[settings.REFRESH_COOKIE_NAME] = "not.a.jwt"
    response = api.post(REFRESH, HTTP_X_CSRF_TOKEN="abc")
    assert response.status_code == 401
    assert response.cookies[settings.REFRESH_COOKIE_NAME].value == ""
    assert response.cookies[settings.REFRESH_COOKIE_NAME]["max-age"] == 0


def test_refresh_with_an_expired_refresh_token_is_401(api, sign_in):
    sign_in("sales")
    token = tokens.SessionRefreshToken(refresh_cookie(api))
    token.set_exp(lifetime=-timedelta(seconds=1))
    api.cookies[settings.REFRESH_COOKIE_NAME] = str(token)
    response = do_refresh(api)
    assert response.status_code == 401


def test_an_access_token_is_not_a_refresh_token(api, sign_in):
    access = sign_in("sales")
    api.cookies[settings.REFRESH_COOKIE_NAME] = access
    assert do_refresh(api).status_code == 401


def test_refresh_for_an_inactive_user_is_401(api, sign_in):
    sign_in("sales")
    User.objects.filter(user_name="sales").update(is_active=False)
    assert do_refresh(api).status_code == 401


def test_refresh_after_the_unit_is_closed_is_401(api, sign_in):
    sign_in("sales", unit="2")
    ProfitCentre.objects.filter(profcen_cd="2").update(inuse_flag="N")
    response = do_refresh(api)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "session_context_closed"


def test_refresh_after_the_user_loses_the_unit_is_401(api, sign_in):
    sign_in("sales", unit="2")
    user = User.objects.get(user_name="sales")
    UserProfcen.objects.filter(user_id=user.id, profcen_cd="2").delete()
    assert do_refresh(api).json()["error"]["code"] == "session_context_closed"


def test_refresh_after_the_year_is_closed_is_401(api, sign_in):
    sign_in("sales", year="04/2025")
    FinancialYearRow.objects.filter(from_date="04/2025").update(inuse_flag="N")
    assert do_refresh(api).json()["error"]["code"] == "session_context_closed"


def test_refresh_writes_no_login_event(api, sign_in):
    sign_in("sales")
    before = LoginEvent.objects.count()
    assert do_refresh(api).status_code == 200
    assert LoginEvent.objects.count() == before


def test_refresh_is_rate_limited_per_ip(api, sign_in):
    sign_in("sales")
    rates = {**settings.LOGIN_THROTTLE_RATES, "token_refresh": "2/min"}
    with override_settings(LOGIN_THROTTLE_RATES=rates):
        codes = [do_refresh(api).status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_refresh_needs_no_bearer_token(api, sign_in):
    sign_in("sales")
    api.credentials()
    assert do_refresh(api).status_code == 200


# --- logout --------------------------------------------------------------------------------------------------


def test_logout_ends_the_session_at_once(api, sign_in):
    access = sign_in("sales", unit="2")
    sid = AccessToken(access)["sid"]
    response = api.post(LOGOUT)
    assert response.status_code == 204
    assert response.cookies[settings.REFRESH_COOKIE_NAME].value == ""
    event = LoginEvent.objects.filter(session_id=sid, event=LoginEvent.LOGOUT).get()
    assert event.user_name == "sales"
    assert event.profcen_cd == "2"
    # the same access token, still within its hour, is refused at once (6.2 acceptance)
    again = api.get(SWITCH)
    assert again.status_code == 401
    assert again.json()["error"]["code"] == "session_ended"


def test_logout_blacklists_the_refresh_token(api, sign_in):
    sign_in("sales")
    old_refresh = refresh_cookie(api)
    old_csrf = csrf(api)
    assert api.post(LOGOUT).status_code == 204
    assert BlacklistedToken.objects.filter(token__token=old_refresh).exists()
    api.cookies[settings.REFRESH_COOKIE_NAME] = old_refresh
    api.cookies[settings.CSRF_COOKIE_NAME_ERP] = old_csrf["HTTP_X_CSRF_TOKEN"]
    assert api.post(REFRESH, **old_csrf).status_code == 401


def test_a_refresh_token_of_an_ended_session_is_refused_even_if_not_blacklisted(api, sign_in):
    """A second tab's refresh token is not in the first tab's cookie, but its sid is the ended one."""
    sign_in("sales")
    other_tab = refresh_cookie(api)
    assert do_refresh(api).status_code == 200  # the cookie now holds a newer token; other_tab is blacklisted
    rotated = refresh_cookie(api)
    header = csrf(api)
    assert api.post(LOGOUT).status_code == 204
    BlacklistedToken.objects.filter(token__token=rotated).delete()
    api.cookies[settings.REFRESH_COOKIE_NAME] = rotated
    api.cookies[settings.CSRF_COOKIE_NAME_ERP] = header["HTTP_X_CSRF_TOKEN"]
    response = api.post(REFRESH, **header)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "session_ended"
    assert other_tab != rotated


def test_logout_without_a_token_is_401(api):
    assert api.post(LOGOUT).status_code == 401


def test_logout_without_the_refresh_cookie_still_ends_the_session(api, sign_in):
    sign_in("sales")
    del api.cookies[settings.REFRESH_COOKIE_NAME]
    assert api.post(LOGOUT).status_code == 204
    assert api.get(SWITCH).status_code == 401


def test_another_session_of_the_same_user_survives_a_logout(api, sign_in):
    other = APIClient(REMOTE_ADDR="10.0.0.2")
    sign_in("sales", client=other)
    sign_in("sales")
    assert api.post(LOGOUT).status_code == 204
    assert other.get(SWITCH).status_code == 200


# --- switch-context ------------------------------------------------------------------------------------------


def test_switch_context_lists_the_choices_and_the_current_context(api, sign_in):
    sign_in("sales", unit="2")
    response = api.get(SWITCH)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["current"] == {"profcen_cd": "2", "financial_year": "04/2026-03/2027"}
    assert [pc["profcen_cd"] for pc in data["eligible_profit_centers"]] == ["1", "2"]
    assert data["financial_years"][0]["display_value"] == "04/2026-03/2027"


def test_switch_issues_a_new_pair_with_the_same_sid(api, sign_in):
    first = AccessToken(sign_in("sales", unit="1"))
    old_refresh = refresh_cookie(api)
    response = api.post(SWITCH, {"profcen_cd": "2", "financial_year": "04/2025"}, format="json")
    assert response.status_code == 200, response.json()
    second = AccessToken(response.json()["data"]["access"])
    assert second["sid"] == first["sid"]
    assert second["profcen_cd"] == "2"
    assert second["financial_year"] == "04/2025-03/2026"
    assert BlacklistedToken.objects.filter(token__token=old_refresh).exists()
    assert tokens.SessionRefreshToken(refresh_cookie(api))["profcen_cd"] == "2"
    event = LoginEvent.objects.filter(session_id=first["sid"], event=LoginEvent.SWITCH).get()
    assert event.profcen_cd == "2"
    assert event.financial_year == "04/2025-03/2026"
    assert event.detail == "from 1 04/2026-03/2027"


def test_after_a_switch_the_new_token_scopes_requests(api, sign_in):
    sign_in("sales", unit="1")
    data = api.post(SWITCH, {"profcen_cd": "2", "financial_year": "04/2026"}, format="json").json()["data"]
    api.credentials(HTTP_AUTHORIZATION=f"Bearer {data['access']}")
    assert api.get(SWITCH).json()["data"]["current"]["profcen_cd"] == "2"


def test_switch_to_a_unit_the_user_lacks_is_403(api, sign_in):
    sign_in("stores")
    response = api.post(SWITCH, {"profcen_cd": "2", "financial_year": "04/2026"}, format="json")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "profit_centre_denied"
    assert LoginEvent.objects.filter(user_name="stores", detail="switch_unit_not_allowed").exists()


def test_switch_to_a_closed_unit_or_year_is_400(api, sign_in):
    sign_in("sales")
    ProfitCentre.objects.filter(profcen_cd="2").update(inuse_flag="N")
    FinancialYearRow.objects.filter(from_date="04/2025").update(inuse_flag="N")
    response = api.post(SWITCH, {"profcen_cd": "2", "financial_year": "04/2025"}, format="json")
    assert response.status_code == 400
    assert set(response.json()["error"]["details"]) == {"profcen_cd", "financial_year"}


@pytest.mark.parametrize("year", ["13/2026", "", "04/1999", "garbage"])
def test_switch_to_a_bad_year_is_400(api, sign_in, year):
    sign_in("sales")
    response = api.post(SWITCH, {"profcen_cd": "2", "financial_year": year}, format="json")
    assert response.status_code == 400


def test_switch_needs_a_signed_in_session(api):
    assert api.post(SWITCH, {"profcen_cd": "1", "financial_year": "04/2026"}, format="json").status_code == 401


def test_switch_after_logout_is_refused(api, sign_in):
    sign_in("sales")
    api.post(LOGOUT)
    assert api.post(SWITCH, {"profcen_cd": "2", "financial_year": "04/2026"}, format="json").status_code == 401


def test_issue_pair_records_the_refresh_token_as_outstanding():
    user = User.objects.select_related("role").get(user_name="sales")
    pair = tokens.issue_pair(user, profcen_cd="1", fy=parse_claim("04/2026-03/2027"), sid="a" * 32)
    assert OutstandingToken.objects.filter(token=pair.refresh).exists()
