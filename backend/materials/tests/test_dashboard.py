"""Milestone 5: module dashboards and MIS (6.7, 6.8)."""

import pytest

from core.models import ModuleInfo

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data]


def test_unit_1_shows_one_po_and_one_gin_awaiting(api, sign_in):
    sign_in("admin")
    response = api.get("/api/materials/dashboard/")
    assert response.status_code == 200, response.json()
    figures = {row["key"]: row["value"] for row in response.json()["data"]["figures"] if "value" in row}
    assert figures["po_awaiting"] == 1
    assert figures["gin_awaiting"] == 1


def test_a_figure_without_view_is_left_out(api, sign_in):
    """stores can open the dashboard but has no View on approval or inspection."""
    sign_in("stores")
    response = api.get("/api/materials/dashboard/")
    assert response.status_code == 200, response.json()
    keys = {row["key"] for row in response.json()["data"]["figures"]}
    assert "po_awaiting" not in keys
    assert "gin_awaiting" not in keys
    assert "po_value" in keys


def test_sales_is_refused_the_materials_dashboard(api, sign_in):
    sign_in("sales")
    response = api.get("/api/materials/dashboard/")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "module_denied"


def test_mis_summary_lists_the_demo_tabs_and_a_switched_on_payroll_tab(api, sign_in):
    sign_in("sales")
    first = api.get("/api/mis/summary/")
    assert first.status_code == 200, first.json()
    shown = {tab["key"]: tab["shown"] for tab in first.json()["data"]["tabs"]}
    assert shown["sales"] is True
    assert shown["material"] is True
    assert shown["accounting"] is True
    ModuleInfo.objects.filter(module_name__iexact="PayRoll").update(aflag="Y")
    again = {tab["key"]: tab["shown"] for tab in api.get("/api/mis/summary/").json()["data"]["tabs"]}
    assert again["payroll"] is True


def test_sales_dashboard_keeps_invoice_value_and_drops_approval(api, sign_in):
    sign_in("sales")
    response = api.get("/api/sales/dashboard/")
    assert response.status_code == 200, response.json()
    keys = {row["key"] for row in response.json()["data"]["figures"]}
    assert "invoice_value" in keys
    assert "oa_awaiting" not in keys


def test_mis_sales_material_and_accounting_follow_the_appendix(api, sign_in):
    sign_in("admin")
    sales = api.get("/api/mis/summary/sales/").json()["data"]
    titles = [block.get("title") for block in sales["blocks"]]
    assert "Cumulative sale" in titles
    assert "Current month sale" in titles
    labels = [figure["label"] for block in sales["blocks"] for figure in block.get("figures") or []]
    assert any(label.startswith("Last invoice") for label in labels)
    material = api.get("/api/mis/summary/material/").json()["data"]
    material_labels = [figure["label"] for block in material["blocks"] for figure in block.get("figures") or []]
    assert "Finished stock value" in material_labels
    assert any("WIP" in note for note in material["notes"])
    accounting = api.get("/api/mis/summary/accounting/").json()["data"]
    account_labels = [figure["label"] for block in accounting["blocks"] for figure in block.get("figures") or []]
    assert "Debtors" in account_labels
    assert "Creditors" in account_labels


def test_the_reports_mis_tab_is_built(api, sign_in):
    sign_in("sales")
    response = api.get("/api/mis/summary/reports/")
    assert response.status_code == 200, response.json()
    data = response.json()["data"]
    assert data["key"] == "reports"
    assert "Not built in the trainee version" not in data["notes"]
    assert data["blocks"]


def test_a_number_series_cannot_move_backwards(api, sign_in):
    sign_in("admin")
    response = api.post(
        "/api/admin/numbering/",
        {
            "register": "docsr_sales",
            "document": "EXCISE",
            "doc_type": "COMMON",
            "last_no": "1",
            "reason": "Try to move the series back",
        },
        format="json",
    )
    assert response.status_code == 400
    assert "last_no" in response.json()["error"]["details"]
