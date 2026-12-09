"""Reports, Budget, Budget(Acc) and Payroll: data, mapping rules, notes and the seed command (extension of 6.8)."""

from datetime import date
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection

from core import db
from core.fy import make_financial_year
from core.models import ModuleInfo
from mis import extra_tabs

pytestmark = pytest.mark.django_db

FY = make_financial_year("04/2026", "03/2027")


def _exec(sql: str, params=()):
    with connection.cursor() as cursor:
        cursor.execute(sql, list(params))


def _insert_co(period: str, item: str, unit: str = "1") -> None:
    _exec(
        "INSERT INTO CO_Report (Period, Item_Code, Item_Desc, Qty, Rate, Tax_Per, PROFCEN_CD, Plan_Value, Tax_Amt, "
        "CUST_CODE, Cust_name, Div_Name, Sr_No, CO_Name, Cust_Group, Disp_Qty, Disp_Rate, Disp_Val, Disp_Tax, "
        "Plan_SrNo) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        [
            period,
            item,
            "Training item",
            10,
            100,
            0,
            unit,
            1000,
            0,
            "TST1",
            "Training customer",
            "DEMO",
            1,
            "Training CO",
            "Demo",
            4,
            100,
            400,
            0,
            1,
        ],
    )


def _insert_master(code: str, desc: str = "") -> None:
    _exec("INSERT INTO budget_master (budget_code, budget_desc) VALUES (%s, %s)", [code, desc])


def _insert_mapping(budget_code, acc_code) -> None:
    _exec("INSERT INTO Budget_Account (Budget_Code, Acc_Code) VALUES (%s, %s)", [budget_code, acc_code])


def _insert_detail(acc_code: str, amount: float, item: str = "IT1") -> None:
    _exec(
        "INSERT INTO Budget_detail (period, budget_flag, item_code, acc_code, dept_code, qty_budget, qty_used, "
        "amt_used, amt_budget) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        ["04/2026", "B", item, acc_code, "T01", 100, 40, 4000, amount],
    )


def _insert_gl(acc_code: str, yyyy_mm: str, amount: float, unit: str = "1") -> None:
    _exec(
        "INSERT INTO gl_master (acc_code, yyyy_mm, amount, profcen_cd) VALUES (%s, %s, %s, %s)",
        [acc_code, yyyy_mm, amount, unit],
    )


def _table(data: dict, title: str) -> dict:
    return next(block for block in data["blocks"] if block["type"] == "table" and block["title"] == title)


def _rows_by_code(data: dict) -> dict[str, list]:
    table = _table(data, "Budget vs GL actual by budget code")
    return {row[0]: row for row in table["rows"]}


def _value(cell):
    return cell.get("value") if isinstance(cell, dict) else None


def test_reports_month_set_covers_the_financial_year():
    start_only = extra_tabs._months(FY, date(2026, 4, 1), extra_tabs._mmyyyy)
    assert start_only == ["042026"]
    full = extra_tabs._months(FY, date(2027, 3, 31), extra_tabs._mmyyyy)
    assert len(full) == 12
    assert full[0] == "042026"
    assert full[-1] == "032027"
    assert "032026" not in full
    assert "042027" not in full


def test_reports_uses_mmyyyy_and_keeps_only_this_year():
    _insert_co("042026", "ZZIN1")
    _insert_co("032026", "ZZPRIOR")
    _insert_co("042027", "ZZNEXT")
    _insert_co("202604", "ZZYYYYMM")
    data = extra_tabs.reports("1", FY)
    table = _table(data, "Plan vs dispatch by customer")
    items = {row[2] for row in table["rows"]}
    assert "ZZIN1" in items
    assert "ZZPRIOR" not in items
    assert "ZZNEXT" not in items
    assert "ZZYYYYMM" not in items


def test_budget_is_company_wide_and_shows_header_as_stored():
    _insert_detail("AC0002", 200)
    _exec(
        "INSERT INTO Budget_header (period, budget_flag, item_code, acc_code, qty, amount, available, purchase, "
        "purchased) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        ["04/2026", "B", "IT1", "AC0002", 100, 10000, 6000, 10000, 4000],
    )
    data = extra_tabs.budget("1", FY)
    assert any("company-wide" in note for note in data["notes"])
    assert any("as stored" in note for note in data["notes"])
    detail = _table(data, "Budget detail by item")
    assert detail["rows"][0][3] == {"value": 200.0, "format": "money"}


def test_budget_acc_excludes_ambiguous_accounts_and_never_assigns_them():
    _insert_master("B1", "One")
    _insert_master("B2", "Two")
    _insert_mapping("B1", "AC0001")
    _insert_mapping("B2", "AC0001")
    _insert_mapping("B1", "AC0002")
    _insert_detail("AC0001", 100)
    _insert_detail("AC0002", 200)
    data = extra_tabs.budget_acc("1", FY)
    assert any("more than one budget code" in note and "AC0001" in note for note in data["notes"])
    rows = _rows_by_code(data)
    assert "B2" not in rows
    assert _value(rows["B1"][2]) == 200.0


def test_budget_acc_excludes_null_incomplete_and_orphan_mappings():
    _insert_master("B1", "One")
    _insert_mapping("B1", "AC0002")
    _insert_mapping("B1", None)
    _insert_mapping(None, "AC0005")
    _insert_mapping("B1", "AC0006")
    _insert_mapping(None, "AC0006")
    _insert_mapping("B9", "AC0009")
    _insert_detail("AC0002", 200)
    _insert_detail("AC0005", 300)
    _insert_detail("AC0006", 500)
    _insert_detail("AC0009", 700)
    data = extra_tabs.budget_acc("1", FY)
    notes = " ".join(data["notes"])
    assert "NULL account code" in notes
    assert "incomplete mapping" in notes and "AC0006" in notes
    assert "absent from budget_master" in notes and "B9" in notes
    rows = _rows_by_code(data)
    assert _value(rows["B1"][2]) == 200.0


def test_budget_acc_collapses_duplicate_mappings_and_duplicate_master_rows():
    _insert_master("B1", "One")
    _insert_master("B1", "Duplicate master row")
    _insert_mapping("B1", "AC0002")
    _insert_mapping("B1", "AC0002")
    _insert_detail("AC0002", 200)
    data = extra_tabs.budget_acc("1", FY)
    rows = _rows_by_code(data)
    assert _value(rows["B1"][2]) == 200.0


def test_budget_acc_without_gl_actuals_says_so_and_inserts_nothing():
    before = int(db.fetch_value("SELECT COUNT(*) FROM gl_master") or 0)
    _insert_master("B1", "One")
    _insert_mapping("B1", "AC0002")
    _insert_detail("AC0002", 200)
    data = extra_tabs.budget_acc("1", FY)
    assert any("No GL actuals for FY 2026-27 (unit 1)" in note for note in data["notes"])
    labels = [figure["label"] for block in data["blocks"] if block["type"] == "stats" for figure in block["figures"]]
    assert "Budget (company-wide)" in labels
    assert "GL actual (unit)" not in labels
    assert "Variance (budget - actual)" not in labels
    rows = _rows_by_code(data)
    assert rows["B1"][3] == "—"
    assert rows["B1"][4] == "—"
    assert int(db.fetch_value("SELECT COUNT(*) FROM gl_master") or 0) == before


def test_budget_acc_compares_budget_with_unit_actuals():
    _insert_master("B1", "One")
    _insert_mapping("B1", "AC0002")
    _insert_detail("AC0002", 200)
    _insert_gl("AC0002", "202604", 50)
    data = extra_tabs.budget_acc("1", FY)
    rows = _rows_by_code(data)
    assert _value(rows["B1"][2]) == 200.0
    assert _value(rows["B1"][3]) == 50.0
    assert _value(rows["B1"][4]) == 150.0


def test_payroll_monthly_cost_includes_the_archive(monkeypatch):
    monkeypatch.setattr(extra_tabs, "as_of", lambda _fy: date(2026, 5, 1))
    _exec(
        "INSERT INTO att_detail (p_Date, emp_no, presenty, profcen_cd, cost, sheetno, TransFromLeave) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        [date(2026, 4, 15), "TRN0001", "P", "1", 100, 1, "N"],
    )
    _exec(
        "INSERT INTO att_detail (p_Date, emp_no, presenty, profcen_cd, cost, sheetno, TransFromLeave) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        [date(2026, 4, 20), "TRN0002", "P", "1", 200, 1, "N"],
    )
    _exec(
        "INSERT INTO att_detail_Arch (p_Date, emp_no, presenty, profcen_cd, cost, sheetno, TransFromLeave) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        [date(2026, 4, 10), "TRN0003", "P", "1", 50, 1, "N"],
    )
    data = extra_tabs.payroll("1", FY)
    assert any("not a payslip" in note for note in data["notes"])
    table = _table(data, "Employee cost by month")
    row = next(item for item in table["rows"] if item[0] == "04/2026")
    assert row[1] == {"value": 350.0, "format": "money"}


def test_new_mis_tabs_are_served_through_the_api(api, sign_in):
    sign_in("admin")
    for key in ("reports", "budget", "budget_acc"):
        response = api.get(f"/api/mis/summary/{key}/")
        assert response.status_code == 200, (key, response.json())
        assert response.json()["data"]["key"] == key
    ModuleInfo.objects.filter(module_name__iexact="PayRoll").update(aflag="Y")
    payroll = api.get("/api/mis/summary/payroll/")
    assert payroll.status_code == 200, payroll.json()
    assert payroll.json()["data"]["key"] == "payroll"


def test_seed_dry_run_persists_nothing():
    before = {table: _count(table) for table in _TABLES}
    out = StringIO()
    call_command("seed_mis_tabs", unit="1", fy="04/2026-03/2027", stdout=out)
    assert "dry run" in out.getvalue().lower()
    assert {table: _count(table) for table in _TABLES} == before


def test_seed_commit_is_idempotent_and_can_enable_payroll():
    server, database = _identity()
    ModuleInfo.objects.filter(module_name__iexact="PayRoll").update(aflag="N")
    out = StringIO()
    call_command(
        "seed_mis_tabs",
        unit="1",
        fy="04/2026-03/2027",
        commit=True,
        expect_server=server,
        expect_database=database,
        acknowledge_training_db=True,
        enable_payroll_tab=True,
        stdout=out,
    )
    inserted = {table: _count(table) for table in _TABLES}
    assert inserted["CO_Report"] > 0
    assert inserted["att_detail"] > 0
    assert ModuleInfo.objects.get(module_name__iexact="PayRoll").aflag == "Y"
    second = StringIO()
    call_command(
        "seed_mis_tabs",
        unit="1",
        fy="04/2026-03/2027",
        commit=True,
        expect_server=server,
        expect_database=database,
        acknowledge_training_db=True,
        stdout=second,
    )
    assert {table: _count(table) for table in _TABLES} == inserted


def test_seed_leaves_payroll_flag_alone_without_the_opt_in():
    server, database = _identity()
    ModuleInfo.objects.filter(module_name__iexact="PayRoll").update(aflag="N")
    call_command(
        "seed_mis_tabs",
        unit="1",
        fy="04/2026-03/2027",
        commit=True,
        expect_server=server,
        expect_database=database,
        acknowledge_training_db=True,
        stdout=StringIO(),
    )
    assert ModuleInfo.objects.get(module_name__iexact="PayRoll").aflag == "N"


def test_seed_skips_a_partially_populated_table():
    _insert_co("042026", "ZZKEEP")
    before = _count("CO_Report")
    server, database = _identity()
    out = StringIO()
    call_command(
        "seed_mis_tabs",
        unit="1",
        fy="04/2026-03/2027",
        commit=True,
        expect_server=server,
        expect_database=database,
        acknowledge_training_db=True,
        stdout=out,
    )
    assert _count("CO_Report") == before
    assert "skipped" in out.getvalue()


def test_seed_refuses_a_server_identity_mismatch():
    with pytest.raises(CommandError, match="Server identity mismatch"):
        call_command(
            "seed_mis_tabs",
            unit="1",
            fy="04/2026-03/2027",
            commit=True,
            expect_server="WRONG-SERVER",
            expect_database=_identity()[1],
            acknowledge_training_db=True,
            stdout=StringIO(),
        )


def test_seed_refuses_a_database_mismatch():
    with pytest.raises(CommandError, match="Database mismatch"):
        call_command(
            "seed_mis_tabs",
            unit="1",
            fy="04/2026-03/2027",
            commit=True,
            expect_server=_identity()[0],
            expect_database="not_the_training_db",
            acknowledge_training_db=True,
            stdout=StringIO(),
        )


def test_seed_commit_requires_acknowledgement():
    server, database = _identity()
    with pytest.raises(CommandError, match="acknowledge-training-db"):
        call_command(
            "seed_mis_tabs",
            unit="1",
            fy="04/2026-03/2027",
            commit=True,
            expect_server=server,
            expect_database=database,
            stdout=StringIO(),
        )


_TABLES = (
    "CO_Report",
    "Budget_header",
    "Budget_detail",
    "budget_master",
    "Budget_Account",
    "att_detail",
    "mis_profcen",
)


def _count(table: str) -> int:
    return int(db.fetch_value(f"SELECT COUNT(*) FROM {table}") or 0)  # noqa: S608 - fixed names


def _identity() -> tuple[str, str]:
    server = str(db.fetch_value("SELECT CONVERT(nvarchar(256), SERVERPROPERTY('ServerName'))") or "")
    database = str(db.fetch_value("SELECT DB_NAME()") or "")
    return server, database
