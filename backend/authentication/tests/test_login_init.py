"""Sign-in step 1 (6.2 rules 1, 2, 6, 8) on the demo data of section 5.3."""

from datetime import timedelta

import pytest
from django.utils import timezone

from authentication.models import LoginEvent, LoginLockout
from authentication.services import signin
from conftest import DEMO_PASSWORD
from core.models import AdminPolicy, FinancialYearRow, ProfitCentre
from users.models import User, UserAccount

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data]

INIT = "/api/auth/login/init/"


def init(api, user_name, password=DEMO_PASSWORD):
    return api.post(INIT, {"user_name": user_name, "password": password}, format="json")


@pytest.mark.parametrize(
    ("user_name", "role", "units"),
    [
        ("admin", "administrator", ["1", "2"]),
        ("md", "MD", ["1", "2"]),
        ("stores", "MATERIALS", ["1"]),
        ("sales", "SALES", ["1", "2"]),
        ("viewer", "VIEWER", ["1"]),
    ],
)
def test_each_demo_user_gets_their_role_units_and_both_years(api, user_name, role, units):
    response = init(api, user_name)
    assert response.status_code == 200, response.json()
    data = response.json()["data"]
    assert data["available_roles"] == [role]
    assert [u["profcen_cd"] for u in data["eligible_profit_centers"]] == units
    assert data["financial_years"] == [
        {"from_date": "04/2026", "to_date": "03/2027", "display_value": "04/2026-03/2027"},
        {"from_date": "04/2025", "to_date": "03/2026", "display_value": "04/2025-03/2026"},
    ]
    assert data["must_change_password"] is False


def test_units_carry_their_description(api):
    data = init(api, "sales").json()["data"]
    assert data["eligible_profit_centers"] == [
        {"profcen_cd": "1", "profcen_desc": "Unit 1 - Bhosari"},
        {"profcen_cd": "2", "profcen_desc": "Unit 2 - Chakan"},
    ]


def test_init_issues_no_token_and_sets_no_cookie(api):
    response = init(api, "sales")
    assert "access" not in response.json()["data"]
    assert not response.cookies


def test_user_name_is_case_insensitive_and_trimmed(api):
    assert init(api, "  SALES ").status_code == 200


def test_wrong_password_is_401_with_the_fixed_text(api):
    response = init(api, "sales", "wrong-password")
    assert response.status_code == 401
    assert response.json()["error"]["message"] == "Invalid username or password."
    assert LoginEvent.objects.filter(user_name="sales", event="failure", detail="bad_password").count() == 1


def test_unknown_user_gets_the_same_answer_as_a_wrong_password(api):
    unknown = init(api, "nobody-here", "whatever")
    wrong = init(api, "sales", "whatever")
    assert unknown.status_code == wrong.status_code == 401
    assert unknown.json()["error"]["message"] == wrong.json()["error"]["message"]
    assert unknown.json()["error"]["code"] == wrong.json()["error"]["code"]
    assert LoginEvent.objects.filter(user_name="nobody-here", detail="unknown_user").exists()


def test_unknown_user_still_spends_a_password_check(api, monkeypatch):
    calls = []
    real = signin.check_password
    monkeypatch.setattr(signin, "check_password", lambda raw, encoded: calls.append(1) or real(raw, encoded))
    init(api, "nobody-here", "whatever")
    assert calls == [1]


def test_unknown_user_creates_no_lockout_row(api):
    init(api, "nobody-here", "whatever")
    assert not LoginLockout.objects.filter(user_name="nobody-here").exists()


def test_inactive_user_with_the_right_password_is_403(api):
    User.objects.filter(user_name="viewer").update(is_active=False)
    response = init(api, "viewer")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "account_inactive"


def test_inactive_user_with_a_wrong_password_is_401_not_403(api):
    User.objects.filter(user_name="viewer").update(is_active=False)
    assert init(api, "viewer", "wrong").status_code == 401


def test_ten_wrong_passwords_lock_the_account_for_fifteen_minutes(api):
    before = timezone.now()
    for attempt in range(1, 10):
        assert init(api, "viewer", "wrong").status_code == 401, attempt
    tenth = init(api, "viewer", "wrong")
    assert tenth.status_code == 423
    row = LoginLockout.objects.get(user_name="viewer")
    assert row.failures == 10
    assert (
        before + timedelta(minutes=14, seconds=59)
        < row.locked_until
        < timezone.now() + timedelta(minutes=15, seconds=1)
    )
    assert LoginEvent.objects.filter(user_name="viewer", event="lockout").count() == 1


def test_a_locked_account_refuses_even_the_right_password(api):
    LoginLockout.objects.create(
        user_name="viewer",
        failures=10,
        locked_until=timezone.now() + timedelta(minutes=5),
        updated_at=timezone.now(),
    )
    response = init(api, "viewer")
    assert response.status_code == 423
    assert response.json()["error"]["code"] == "account_locked"
    assert "locked_until" in response.json()["error"]["details"]


def test_a_success_clears_the_failure_count(api):
    for _ in range(3):
        init(api, "viewer", "wrong")
    assert LoginLockout.objects.get(user_name="viewer").failures == 3
    assert init(api, "viewer").status_code == 200
    row = LoginLockout.objects.get(user_name="viewer")
    assert row.failures == 0
    assert row.locked_until is None


def test_an_expired_lock_lets_the_user_in_and_restarts_the_count(api):
    LoginLockout.objects.create(
        user_name="viewer",
        failures=10,
        locked_until=timezone.now() - timedelta(seconds=1),
        updated_at=timezone.now(),
    )
    assert init(api, "viewer", "wrong").status_code == 401
    assert LoginLockout.objects.get(user_name="viewer").failures == 1
    assert init(api, "viewer").status_code == 200


def test_lockout_threshold_comes_from_the_admin_policy(api):
    AdminPolicy.objects.create(key="password.lockout_threshold", value="5", updated_by="test", reason="test")
    AdminPolicy.objects.create(key="password.lockout_minutes", value="2", updated_by="test", reason="test")
    for _ in range(4):
        assert init(api, "viewer", "wrong").status_code == 401
    assert init(api, "viewer", "wrong").status_code == 423
    row = LoginLockout.objects.get(user_name="viewer")
    assert row.locked_until < timezone.now() + timedelta(minutes=2, seconds=1)


@pytest.mark.parametrize("bad_value", ["abc", "0", "-3", ""])
def test_a_broken_policy_value_falls_back_to_the_default(api, bad_value):
    AdminPolicy.objects.create(key="password.lockout_threshold", value=bad_value, updated_by="t", reason="t")
    for _ in range(9):
        assert init(api, "viewer", "wrong").status_code == 401
    assert init(api, "viewer", "wrong").status_code == 423


def test_lockout_of_one_user_does_not_affect_another(api):
    for _ in range(10):
        init(api, "viewer", "wrong")
    assert init(api, "sales").status_code == 200


def test_a_year_switched_off_disappears(api):
    FinancialYearRow.objects.filter(from_date="04/2025").update(inuse_flag="N")
    years = init(api, "sales").json()["data"]["financial_years"]
    assert [y["from_date"] for y in years] == ["04/2026"]


def test_a_unit_switched_off_disappears(api):
    ProfitCentre.objects.filter(profcen_cd="2").update(inuse_flag="N")
    units = init(api, "sales").json()["data"]["eligible_profit_centers"]
    assert [u["profcen_cd"] for u in units] == ["1"]


def test_a_user_with_no_open_unit_gets_an_empty_list(api):
    ProfitCentre.objects.filter(profcen_cd="1").update(inuse_flag="N")
    response = init(api, "stores")
    assert response.status_code == 200
    assert response.json()["data"]["eligible_profit_centers"] == []


def test_must_change_password_is_reported(api):
    user = User.objects.get(user_name="viewer")
    UserAccount.objects.create(user_id=user.id, must_change_password=True)
    assert init(api, "viewer").json()["data"]["must_change_password"] is True


@pytest.mark.parametrize("body", [{}, {"user_name": "sales"}, {"password": "x"}, {"user_name": "", "password": ""}])
def test_missing_fields_are_one_400_listing_every_field(api, body):
    response = api.post(INIT, body, format="json")
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "validation_error"
    assert not LoginEvent.objects.filter(event="success").exists()
