"""B-09 change-password, B-10 /api/users/me/, D-04 /api/users/me/rights/ (6.2, 6.4)."""

import pytest
from django.conf import settings
from django.db import connection
from django.test import override_settings
from django.utils import timezone

from conftest import DEMO_PASSWORD
from core.models import FeatureFlag
from users.models import Menu, User, UserAccount

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data]

ME = "/api/users/me/"
RIGHTS = "/api/users/me/rights/"
CHANGE = "/api/users/me/change-password/"


# --- /me -----------------------------------------------------------------------------------------------------


def test_me_for_sales_in_unit_2(api, sign_in):
    sign_in("sales", unit="2", year="04/2025")
    response = api.get(ME)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["user"]["user_name"] == "sales"
    assert data["user"]["role_name"] == "SALES"
    assert data["flags"] == {
        "is_superuser": False,
        "is_superuser_role": False,
        "superuser": False,
        "must_change_password": False,
    }
    assert data["session"] == {
        "profcen_cd": "2",
        "financial_year": "04/2025-03/2026",
        "fy_label": "2025-26",
        "fy_start": "2025-04-01",
        "fy_end": "2026-03-31",
    }
    assert data["company"]["name"] == "Demo Engineering Pvt Ltd"
    assert data["company"]["pan"] == "AAGCD0001A"
    assert data["company"]["profit_centre"]["profcen_cd"] == "2"
    assert data["company"]["profit_centre"]["profcen_desc"]
    assert data["capabilities"] == ["chat.use"]
    assert data["feature_flags"]["module_dashboards"] is True
    assert data["feature_flags"]["mfa"] is False


def test_me_for_admin_lists_the_admin_capabilities(api, sign_in):
    sign_in("admin")
    data = api.get(ME).json()["data"]
    assert data["flags"]["superuser"] is True
    assert "admin.users.manage" in data["capabilities"]


def test_a_units_own_feature_flag_overrides_the_all_units_row(api, sign_in):
    FeatureFlag.objects.create(key="mfa", profcen_cd="2", enabled=True, updated_at=timezone.now())
    sign_in("sales", unit="2")
    assert api.get(ME).json()["data"]["feature_flags"]["mfa"] is True
    sign_in("sales", unit="1")
    assert api.get(ME).json()["data"]["feature_flags"]["mfa"] is False


def test_me_needs_a_session(api):
    assert api.get(ME).status_code == 401


# --- /me/rights ----------------------------------------------------------------------------------------------


def test_my_rights_for_sales_in_unit_2(api, sign_in):
    sign_in("sales", unit="2")
    data = api.get(RIGHTS).json()["data"]
    assert data["profcen_cd"] == "2"
    assert data["superuser"] is False
    invoice = {
        "can_view": True,
        "can_add": True,
        "can_edit": True,
        "can_delete": False,
        "can_print": True,
        "can_pdf": True,
        "can_excel": False,
        "can_approve": False,
    }
    assert data["menus"]["19"] == invoice
    assert data["forms"]["FRMINVOICE"] == invoice
    assert "570" not in data["menus"]


def test_my_rights_acceptance_an_sql_exception_shows_and_goes(api, sign_in):
    """6.4: give viewer add_right='Y' on 15 in unit 1 with SQL only; delete the row; both show on the next call."""
    sign_in("viewer")
    viewer = User.objects.get(user_name="viewer")
    assert api.get(RIGHTS).json()["data"]["forms"]["FRMCUSTMST"]["can_add"] is False
    with connection.cursor() as cursor:
        cursor.execute(
            "INSERT INTO erp_user_right (user_id, menu_id, profcen_cd, add_right, updated_by, updated_at) "
            "VALUES (%s, 15, '1', 'Y', 'acceptance', SYSDATETIME())",
            [viewer.id],
        )
    data = api.get(RIGHTS).json()["data"]
    assert data["menus"]["15"]["can_add"] is True
    assert data["forms"]["FRMCUSTMST"]["can_add"] is True
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM erp_user_right WHERE user_id = %s AND menu_id = 15", [viewer.id])
    assert api.get(RIGHTS).json()["data"]["menus"]["15"]["can_add"] is False


def test_my_rights_for_admin_cover_every_menu_and_approve_nothing(api, sign_in):
    sign_in("admin")
    data = api.get(RIGHTS).json()["data"]
    assert data["superuser"] is True
    assert len(data["menus"]) == Menu.objects.count()
    assert not any(flags["can_approve"] for flags in data["menus"].values())


# --- change password -----------------------------------------------------------------------------------------


def change(api, current=DEMO_PASSWORD, new="Brighter#Morning42", confirm=None):
    body = {"current_password": current, "new_password": new, "confirm_password": confirm or new}
    return api.post(CHANGE, body, format="json")


def test_change_password_then_sign_in_with_the_new_one(api, sign_in):
    sign_in("sales")
    UserAccount.objects.create(user_id=User.objects.get(user_name="sales").id, must_change_password=True)
    assert change(api).status_code == 204
    assert User.objects.get(user_name="sales").check_password("Brighter#Morning42")
    account = UserAccount.objects.get(user_id=User.objects.get(user_name="sales").id)
    assert account.must_change_password is False
    assert account.password_changed_at is not None
    body = {"user_name": "sales", "password": "Brighter#Morning42"}
    assert api.post("/api/auth/login/init/", body, format="json").status_code == 200


def test_change_password_reports_every_problem_at_once(api, sign_in):
    sign_in("sales")
    response = change(api, current="wrong", new="12345678", confirm="different")
    assert response.status_code == 400
    details = response.json()["error"]["details"]
    assert set(details) == {"current_password", "new_password", "confirm_password"}
    assert User.objects.get(user_name="sales").check_password(DEMO_PASSWORD)


@pytest.mark.parametrize("new", ["short1!", "password", "sales2026", DEMO_PASSWORD])
def test_change_password_runs_the_validators(api, sign_in, new):
    sign_in("sales")
    response = change(api, new=new)
    assert response.status_code == 400
    assert "new_password" in response.json()["error"]["details"]


def test_change_password_needs_every_field(api, sign_in):
    sign_in("sales")
    response = api.post(CHANGE, {}, format="json")
    assert response.status_code == 400
    assert set(response.json()["error"]["details"]) == {"current_password", "new_password", "confirm_password"}


def test_change_password_needs_a_session(api):
    assert change(api).status_code == 401


def test_change_password_is_rate_limited_per_user(api, sign_in):
    sign_in("sales")
    rates = {**settings.LOGIN_THROTTLE_RATES, "password_change": "2/min"}
    with override_settings(LOGIN_THROTTLE_RATES=rates):
        codes = [change(api, current="wrong").status_code for _ in range(3)]
    assert codes == [400, 400, 429]
