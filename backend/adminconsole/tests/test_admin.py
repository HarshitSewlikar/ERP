"""Admin dashboard, users and roles (section 6.6)."""

import pytest

from adminconsole.models import AdminAudit
from users.models import User

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data]


def test_the_dashboard_returns_real_figures(api, sign_in):
    sign_in("admin")
    response = api.get("/api/admin/dashboard/")
    assert response.status_code == 200, response.json()
    data = response.json()["data"]
    keys = {figure["key"] for figure in data["figures"]}
    assert "active_users" in keys
    assert "signins_today" in keys
    assert any(role["role_name"] == "SALES" and role["users"] >= 1 for role in data["roles"])


def test_sales_cannot_open_admin(api, sign_in):
    sign_in("sales")
    response = api.get("/api/admin/dashboard/")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "module_denied"


def test_user_search_is_empty_until_there_is_a_query(api, sign_in):
    sign_in("admin")
    assert api.get("/api/admin/users/").json()["data"] == []
    found = api.get("/api/admin/users/?q=sales").json()["data"]
    assert found[0]["user_name"] == "sales"


def test_creating_a_user_needs_a_reason_and_writes_the_audit(api, sign_in):
    sign_in("admin")
    refused = api.post(
        "/api/admin/users/",
        {"user_name": "new.clerk", "role_id": 4, "units": ["1"], "reason": "no"},
        format="json",
    )
    assert refused.status_code == 400
    created = api.post(
        "/api/admin/users/",
        {
            "user_name": "new.clerk",
            "email": "clerk@example.com",
            "role_id": 4,
            "units": ["1"],
            "reason": "New stores clerk",
        },
        format="json",
    )
    assert created.status_code == 201, created.json()
    body = created.json()["data"]
    assert body["temporary_password"]
    assert body["units"] == ["1"]
    assert AdminAudit.objects.filter(target_label="new.clerk", action="create").exists()
    assert User.objects.get(user_name="new.clerk").profcen_cd == "1"


def test_a_user_is_deactivated_not_deleted(api, sign_in):
    sign_in("admin")
    user = User.objects.get(user_name="viewer")
    response = api.post(f"/api/admin/users/{user.id}/deactivate/", {"reason": "Left the company"}, format="json")
    assert response.status_code == 200
    assert User.objects.filter(pk=user.id, is_active=False).exists()


def test_only_the_next_financial_year_can_be_added(api, sign_in):
    sign_in("admin")
    created = api.post("/api/admin/financial-years/", {"reason": "Open the following year"}, format="json")
    assert created.status_code == 201, created.json()
    assert created.json()["data"]["from_date"] == "04/2027"
    assert created.json()["data"]["to_date"] == "03/2028"


def test_a_feature_switch_records_the_reason(api, sign_in):
    from core.models import FeatureFlag

    sign_in("admin")
    flag = FeatureFlag.objects.get(key="mfa", profcen_cd__isnull=True)
    response = api.patch(
        f"/api/admin/feature-switches/{flag.id}/",
        {"enabled": True, "reason": "Turn on MFA for the trial"},
        format="json",
    )
    assert response.status_code == 200, response.json()
    assert response.json()["data"]["enabled"] is True


def test_login_history_is_the_session_unit(api, sign_in):
    sign_in("admin", unit="1")
    rows = api.get("/api/admin/reports/login-history/?user_name=admin").json()["data"]["rows"]
    assert rows
    assert {row["profcen_cd"].strip() for row in rows} == {"1"}


def test_the_company_screen_returns_the_name(api, sign_in):
    sign_in("admin")
    assert api.get("/api/admin/company/").json()["data"]["company"] == "Demo Engineering Pvt Ltd"


def test_a_role_can_be_renamed_and_described(api, sign_in):
    sign_in("admin")
    created = api.post(
        "/api/admin/roles/",
        {"role_name": "Temp role", "role_desc": "Old", "reason": "Try a rename"},
        format="json",
    )
    role_id = created.json()["data"]["id"]
    renamed = api.patch(
        f"/api/admin/roles/{role_id}/",
        {"role_name": "Temp role 2", "role_desc": "New description", "reason": "The name was unclear"},
        format="json",
    )
    assert renamed.status_code == 200, renamed.json()
    assert renamed.json()["data"]["role_desc"] == "New description"


def test_a_new_menu_sits_below_its_parent_and_a_parent_cannot_be_deleted(api, sign_in):
    sign_in("admin")
    created = api.post(
        "/api/admin/menus/",
        {"parent_id": "10", "menu_name": "Gate menu", "route_path": "/sales/gate-menu", "reason": "Acceptance menu"},
        format="json",
    )
    assert created.status_code == 201, created.json()
    body = created.json()["data"]
    assert body["menu_level"] == 2
    assert body["menu_id"] > 10
    blocked = api.delete("/api/admin/menus/10/?reason=Remove+the+group")
    assert blocked.status_code == 409
    assert api.delete(f"/api/admin/menus/{body['menu_id']}/?reason=Remove+the+leaf").status_code == 204


def test_the_company_screen_includes_the_read_only_switches(api, sign_in):
    sign_in("admin")
    switches = api.get("/api/admin/company/").json()["data"]["switches"]
    keys = {row["key"] for row in switches}
    assert {"OA_Approval", "duplicate_custpo", "CHKSTOCK", "WIP_Dummy_Lock"} <= keys
    assert all(row["explanation"] for row in switches)


def test_a_role_with_users_cannot_be_deleted(api, sign_in):
    sign_in("admin")
    sales = next(role for role in api.get("/api/admin/roles/").json()["data"] if role["role_name"] == "SALES")
    response = api.delete(f"/api/admin/roles/{sales['id']}/?reason=Not+needed")
    assert response.status_code == 409
