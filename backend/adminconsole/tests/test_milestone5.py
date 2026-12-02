"""Rights grid, numbering, switches and report files (6.6)."""

import pytest

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data]


def test_a_superuser_roles_rights_cannot_be_edited(api, sign_in):
    sign_in("admin")
    roles = api.get("/api/admin/roles/").json()["data"]
    superuser = next(row for row in roles if row["is_superuser_role"])
    response = api.post(
        "/api/admin/rights/grid/",
        {
            "subject": "role",
            "role_id": superuser["id"],
            "module": "sales",
            "unit": "1",
            "menus": [],
            "reason": "Try the superuser role",
        },
        format="json",
    )
    assert response.status_code == 403


def test_print_without_view_is_refused_and_an_exception_can_be_undone(api, sign_in):
    sign_in("admin")
    roles = api.get("/api/admin/roles/").json()["data"]
    sales_role = next(row for row in roles if row["role_name"].strip().upper() == "SALES")
    grid = api.get(f"/api/admin/rights/grid/?subject=role&role_id={sales_role['id']}&module=sales&unit=1")
    assert grid.status_code == 200, grid.json()
    menu = grid.json()["data"]["menus"][0]
    refused = api.post(
        "/api/admin/rights/grid/",
        {
            "subject": "role",
            "role_id": sales_role["id"],
            "module": "sales",
            "unit": "1",
            "menus": [{**menu, "flags": {**menu["flags"], "view": False, "print": True}}],
            "reason": "Print without view",
        },
        format="json",
    )
    assert refused.status_code == 400

    users = api.get("/api/admin/users/?q=sales").json()["data"]
    sales = next(row for row in users if row["user_name"] == "sales")
    user_grid = api.get(f"/api/admin/rights/grid/?subject=user&user_id={sales['id']}&module=sales&unit=1").json()[
        "data"
    ]
    target = next(row for row in user_grid["menus"] if row["menu_name"])
    flags = {**target["flags"], "view": not target["flags"]["view"]}
    if not flags["view"]:
        flags["print"] = False
        flags["pdf"] = False
        flags["excel"] = False
    saved = api.post(
        "/api/admin/rights/grid/",
        {
            "subject": "user",
            "user_id": sales["id"],
            "module": "sales",
            "unit": "1",
            "menus": [{**target, "flags": flags}],
            "reason": "Give one different right",
        },
        format="json",
    )
    assert saved.status_code == 200, saved.json()
    undone = api.post(
        "/api/admin/rights/undo/",
        {"subject": "user", "role_id": sales_role["id"], "user_id": sales["id"], "reason": "Undo the exception"},
        format="json",
    )
    assert undone.status_code == 200, undone.json()


def test_next_years_series_can_be_opened_and_a_series_closed(api, sign_in):
    sign_in("admin")
    opened = api.post(
        "/api/admin/numbering/",
        {"action": "copy_next_year", "reason": "Open next year"},
        format="json",
    )
    assert opened.status_code == 204, opened.content
    closed = api.post(
        "/api/admin/numbering/",
        {
            "action": "close",
            "register": "docsr_sales",
            "document": "EXCISE",
            "doc_type": "COMMON",
            "reason": "Close the invoice series",
        },
        format="json",
    )
    assert closed.status_code == 204, closed.content


def test_a_policy_is_edited_with_a_reason_and_a_report_downloads(api, sign_in):
    sign_in("admin")
    policies = api.get("/api/admin/feature-switches/").json()["data"]["policies"]
    policy = policies[0]
    edited = api.patch(
        f"/api/admin/feature-switches/policies/{policy['id']}/",
        {"value": "Y", "reason": "Change the policy"},
        format="json",
    )
    assert edited.status_code == 200, edited.json()
    workbook = api.get("/api/admin/reports/users/?export=xlsx")
    assert workbook.status_code == 200
    assert "spreadsheet" in workbook["Content-Type"]
    listing = api.get("/api/admin/reports/users/").json()["data"]
    assert listing["total"] == len(listing["rows"])
