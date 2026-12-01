"""Sign-in step 2 (6.2 rules 3, 4, 5, 8 and its acceptance checks) on the demo data of section 5.3."""

import pytest
from django.test import override_settings
from rest_framework.test import APIClient
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from authentication.models import LoginEvent
from conftest import DEMO_PASSWORD
from core.models import FinancialYearRow, ProfitCentre
from users.models import User, UserAccount

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data]

FINALIZE = "/api/auth/login/finalize/"


def finalize(api, user_name, unit="1", year="04/2026", password=DEMO_PASSWORD, **extra):
    body = {"user_name": user_name, "password": password, "profcen_cd": unit, "financial_year": year, **extra}
    return api.post(FINALIZE, body, format="json")


@pytest.mark.parametrize("user_name", ["admin", "md", "stores", "sales", "viewer"])
def test_each_demo_user_signs_in_to_unit_1_fy_2026_27(api, user_name):
    response = finalize(api, user_name)
    assert response.status_code == 200, response.json()
    data = response.json()["data"]
    assert data["refresh_in_cookie"] is True
    assert data["session_timeout"] == 28800
    assert set(data) == {"access", "refresh_in_cookie", "session_timeout"}


def test_access_token_carries_the_session_claims(api):
    access = AccessToken(finalize(api, "sales", unit="2").json()["data"]["access"])
    user = User.objects.get(user_name="sales")
    assert access["user_id"] == user.id
    assert access["user_name"] == "sales"
    assert access["role_name"] == "SALES"
    assert access["profcen_cd"] == "2"
    assert access["financial_year"] == "04/2026-03/2027"
    assert access["is_superuser"] is False
    assert access["is_superuser_role"] is False
    assert len(access["sid"]) == 32
    assert access["iss"] == "sanjeevani-mini"
    assert access["aud"] == "sanjeevani-mini-spa"
    assert access["exp"] - access["iat"] == 3600


def test_superuser_claims_for_admin(api):
    access = AccessToken(finalize(api, "admin").json()["data"]["access"])
    assert access["is_superuser"] is True
    assert access["is_superuser_role"] is True


def test_the_year_claim_is_from_date_dash_to_date(api):
    access = AccessToken(finalize(api, "sales", year="04/2025").json()["data"]["access"])
    assert access["financial_year"] == "04/2025-03/2026"


def test_refresh_token_is_only_in_an_httponly_strict_cookie(api):
    response = finalize(api, "sales")
    assert "refresh" not in response.json()["data"]
    refresh = response.cookies["erp_refresh"]
    assert refresh["httponly"] is True
    assert refresh["samesite"] == "Strict"
    assert refresh["path"] == "/api/auth/"
    assert int(refresh["max-age"]) == 7 * 24 * 3600
    token = RefreshToken(refresh.value)
    assert token["sid"] == AccessToken(response.json()["data"]["access"])["sid"]
    assert token["profcen_cd"] == "1"


def test_csrf_cookie_is_readable_by_javascript(api):
    csrf = finalize(api, "sales").cookies["erp_csrf"]
    assert not csrf["httponly"]
    assert csrf["samesite"] == "Strict"
    assert csrf["path"] == "/"
    assert len(csrf.value) >= 32


def test_the_answer_is_not_cached(api):
    assert finalize(api, "sales")["Cache-Control"] == "no-store"


def test_refresh_token_is_recorded_as_outstanding(api):
    token = RefreshToken(finalize(api, "sales").cookies["erp_refresh"].value)
    row = OutstandingToken.objects.get(jti=token["jti"])
    assert row.user_id == User.objects.get(user_name="sales").id


def test_success_writes_a_login_event_with_the_session(api):
    response = finalize(api, "sales", unit="2")
    sid = AccessToken(response.json()["data"]["access"])["sid"]
    event = LoginEvent.objects.get(event="success", session_id=sid)
    assert event.user_name == "sales"
    assert event.profcen_cd == "2"
    assert event.financial_year == "04/2026-03/2027"
    assert event.ip == "10.0.0.1"
    assert event.user_agent == "pytest"
    assert len(event.request_id) == 32


def test_success_updates_last_login(api):
    before = User.objects.get(user_name="sales").last_login
    finalize(api, "sales")
    after = User.objects.get(user_name="sales").last_login
    assert after is not None
    assert before is None or after > before


def test_every_sign_in_gets_its_own_session(api):
    first = AccessToken(finalize(api, "sales").json()["data"]["access"])["sid"]
    second = AccessToken(finalize(api, "sales").json()["data"]["access"])["sid"]
    assert first != second


def test_stores_cannot_choose_unit_2(api):
    response = finalize(api, "stores", unit="2")
    assert response.status_code == 403
    assert response.json()["error"]["message"] == "You are not authorized for this profit center."
    event = LoginEvent.objects.get(user_name="stores", event="failure")
    assert event.detail == "unit_not_allowed"
    assert event.profcen_cd == "2"
    assert not response.cookies


def test_a_unit_that_does_not_exist_is_403_too(api):
    assert finalize(api, "sales", unit="9").status_code == 403


def test_a_superuser_is_also_limited_to_their_units(api):
    assert finalize(api, "admin", unit="9").status_code == 403


def test_a_year_switched_off_is_refused_with_400(api):
    FinancialYearRow.objects.filter(from_date="04/2025").update(inuse_flag="N")
    response = finalize(api, "sales", year="04/2025")
    assert response.status_code == 400
    assert "financial_year" in response.json()["error"]["details"]
    assert LoginEvent.objects.filter(user_name="sales", event="failure", detail="invalid_choice").exists()


@pytest.mark.parametrize("year", ["04/2030", "03/2026", "2026-27", "04/2026-03/2027"])
def test_a_year_that_is_not_offered_is_refused(api, year):
    assert finalize(api, "sales", year=year).status_code == 400


def test_a_unit_switched_off_is_refused_for_sales(api):
    ProfitCentre.objects.filter(profcen_cd="2").update(inuse_flag="N")
    response = finalize(api, "sales", unit="2")
    assert response.status_code == 400
    assert "profcen_cd" in response.json()["error"]["details"]


def test_all_problems_are_reported_together(api):
    ProfitCentre.objects.filter(profcen_cd="2").update(inuse_flag="N")
    details = finalize(api, "sales", unit="2", year="04/2030").json()["error"]["details"]
    assert set(details) == {"profcen_cd", "financial_year"}


def test_finalize_checks_the_password_again(api):
    response = finalize(api, "sales", password="wrong")
    assert response.status_code == 401
    assert not response.cookies


def test_finalize_refuses_a_locked_account(api):
    for _ in range(10):
        finalize(api, "viewer", password="wrong")
    assert finalize(api, "viewer").status_code == 423


@pytest.mark.parametrize("missing", ["user_name", "password", "profcen_cd", "financial_year"])
def test_missing_fields_are_400(api, missing):
    body = {"user_name": "sales", "password": DEMO_PASSWORD, "profcen_cd": "1", "financial_year": "04/2026"}
    del body[missing]
    response = api.post(FINALIZE, body, format="json")
    assert response.status_code == 400
    assert missing in response.json()["error"]["details"]


class TestMustChangePassword:
    @pytest.fixture(autouse=True)
    def _flag(self):
        user = User.objects.get(user_name="viewer")
        UserAccount.objects.create(user_id=user.id, must_change_password=True)

    def test_finalize_without_a_new_password_is_400(self, api):
        details = finalize(api, "viewer").json()["error"]["details"]
        assert set(details) >= {"new_password", "confirm_password"}

    @pytest.mark.parametrize(
        "new_password",
        ["short1!", "12345678901", "password123", "viewer2026"],
        ids=["too-short", "numeric-only", "common", "like-the-user-name"],
    )
    def test_weak_passwords_are_refused(self, api, new_password):
        response = finalize(api, "viewer", new_password=new_password, confirm_password=new_password)
        assert response.status_code == 400
        assert "new_password" in response.json()["error"]["details"]

    def test_the_two_passwords_must_match(self, api):
        response = finalize(api, "viewer", new_password="Quartz!Lamp42", confirm_password="Quartz!Lamp43")
        assert response.json()["error"]["details"]["confirm_password"] == ["The two passwords do not match."]

    def test_the_new_password_must_differ_from_the_current_one(self, api):
        response = finalize(api, "viewer", new_password=DEMO_PASSWORD, confirm_password=DEMO_PASSWORD)
        assert (
            "Choose a password different from the current one." in response.json()["error"]["details"]["new_password"]
        )

    def test_a_valid_change_signs_in_and_clears_the_flag(self, api):
        response = finalize(api, "viewer", new_password="Quartz!Lamp42", confirm_password="Quartz!Lamp42")
        assert response.status_code == 200, response.json()
        user = User.objects.get(user_name="viewer")
        assert user.check_password("Quartz!Lamp42")
        account = UserAccount.objects.get(user_id=user.id)
        assert account.must_change_password is False
        assert account.password_changed_at is not None
        assert finalize(api, "viewer").status_code == 401

    def test_unit_and_password_problems_come_together(self, api):
        details = finalize(api, "viewer", year="04/2030").json()["error"]["details"]
        assert set(details) >= {"financial_year", "new_password", "confirm_password"}


class TestThrottling:
    @override_settings(LOGIN_THROTTLE_RATES={"login_ip": "3/min", "login_account": "1000/min"})
    def test_sign_in_is_rate_limited_per_ip(self, api):
        codes = [finalize(api, "sales", password="wrong").status_code for _ in range(4)]
        assert codes == [401, 401, 401, 429]
        body = finalize(api, "sales").json()
        assert body["error"]["code"] == "throttled"
        assert body["error"]["details"]["retry_after_seconds"] > 0

    @override_settings(LOGIN_THROTTLE_RATES={"login_ip": "1000/min", "login_account": "2/min"})
    def test_sign_in_is_rate_limited_per_account_whatever_the_ip(self):
        clients = [APIClient(REMOTE_ADDR=f"10.0.0.{n}") for n in range(1, 4)]
        codes = [finalize(c, "Sales", password="wrong").status_code for c in clients]
        assert codes == [401, 401, 429]
        assert finalize(clients[0], "stores", password="wrong").status_code == 401

    @override_settings(LOGIN_THROTTLE_RATES={"login_ip": "2/min", "login_account": "1000/min"})
    def test_init_shares_the_ip_budget(self, api):
        api.post("/api/auth/login/init/", {"user_name": "sales", "password": "x"}, format="json")
        finalize(api, "sales", password="wrong")
        assert finalize(api, "sales").status_code == 429
