"""Sales, Material and Accounting tabs (Appendix C). Numbers travel as numbers. Nothing is written."""

from datetime import date, timedelta

from core import db
from core.dashboards import as_of, number
from core.fy import FinancialYear

_PO_NAMES = {
    "S": "Supplier",
    "J": "Jobwork",
    "V": "Service",
    "R": "Repair",
    "T": "Transport",
    "D": "Draft",
}


def sales(unit: str, fy: FinancialYear) -> dict:
    today = as_of(fy)
    previous = _previous_month(today)
    notes: list[str] = []
    blocks = [
        _sale_table(unit, fy.period, None, "Cumulative sale", notes, "this year"),
        _sale_table(unit, _period_of(previous), f"{previous.month:02d}", "Last month sale", notes, "last month"),
        _sale_table(unit, _period_of(today), f"{today.month:02d}", "Current month sale", notes, "this month"),
        _numbers(unit, fy, notes),
    ]
    return _body("sales", "Sales", fy, blocks, notes)


def material(unit: str, fy: FinancialYear) -> dict:
    notes: list[str] = []
    categories = db.fetch_all(
        "SELECT c.[DESC] AS category, "
        "SUM((s.OP_BALANCE + s.TOT_RECEIPT + s.TOT_ADJUST - (s.TOT_ISSUE - s.TOT_RESERVED)) "
        "* s.CURRWT_AVG_PRICE) AS value "
        "FROM Stock s JOIN Item i ON i.ITEM_CODE = s.ITEM_CODE "
        "JOIN Category c ON c.CATG_CODE = i.CATG_CODE "
        "WHERE s.PERIOD = %s AND s.profcen_cd = %s GROUP BY c.[DESC]",
        [fy.period, unit],
    )
    if not categories:
        notes.append("No stock rows for this year.")
    total = sum(number(row["value"]) for row in categories)
    wip, vendor, finished = _wip_values(unit, fy, notes)
    blocks = [
        {
            "type": "table",
            "title": "Stock value by category",
            "columns": ["Category", "Value"],
            "rows": [[row["category"], {"value": number(row["value"]), "format": "money"}] for row in categories],
            "total": {"label": "Inventory cost", "value": total, "format": "money"},
        },
        {
            "type": "chart",
            "title": "Stock value by category",
            "chart": "bar",
            "series": [{"label": row["category"], "value": number(row["value"])} for row in categories],
        },
        {
            "type": "stats",
            "figures": [
                {"label": "WIP stock", "value": wip, "format": "money"},
                {"label": "Vendor stock", "value": vendor, "format": "money"},
                {"label": "Finished stock value", "value": finished, "format": "money"},
                {"label": "Inventory cost", "value": total, "format": "money"},
            ],
        },
        _registers(unit, fy),
    ]
    return _body("material", "Material", fy, blocks, notes)


def accounting(unit: str, fy: FinancialYear) -> dict:
    today = as_of(fy)
    first = f"{fy.start.year}{fy.start.month:02d}"
    last = f"{today.year}{today.month:02d}"
    codes = db.fetch_one("SELECT CASH, DBTR, CRED, ADVN FROM FAPARA") or {}
    notes: list[str] = []
    figures = []
    labels = (("CASH", "Cash"), ("DBTR", "Debtors"), ("CRED", "Creditors"), ("ADVN", "Advances"))
    any_row = False
    for column, label in labels:
        code = (codes.get(column) or "").strip()
        if not code:
            notes.append(f"No account code for {label.lower()}.")
            continue
        balance = _balance(unit, code, first, last)
        if balance is None:
            continue
        any_row = True
        shown = -balance if column == "CRED" else balance
        figures.append({"label": label, "value": shown, "format": "money"})
    if not any_row:
        notes.append("No ledger month this year.")
    banks = _banks(unit, first, last)
    if not banks:
        notes.append("No bank ledger this year.")
    gins = _unbooked_gins(unit, fy)
    blocks = [
        {"type": "stats", "figures": figures},
        {
            "type": "table",
            "title": "Bank balances",
            "columns": ["Bank", "Balance"],
            "rows": [[row["bank"], {"value": number(row["balance"]), "format": "money"}] for row in banks],
            "total": {"label": "Banks", "value": sum(number(row["balance"]) for row in banks), "format": "money"},
        },
        {
            "type": "table",
            "title": "GINs inspected, not booked",
            "columns": ["GIN type", "Count"],
            "rows": [[row["gin_type"], {"value": int(row["nos"] or 0), "format": "count"}] for row in gins],
            "total": {"label": "GINs", "value": sum(int(row["nos"] or 0) for row in gins), "format": "count"},
        },
    ]
    return _body("accounting", "Accounting", fy, blocks, notes)


def _sale_table(unit: str, period: str, month: str | None, title: str, notes: list[str], when: str) -> dict:
    sql = (
        "SELECT LTRIM(RTRIM(invtype)) AS invtype, LTRIM(RTRIM(salestype)) AS salestype, "
        "SUM(before_tax) AS before_tax, SUM(after_tax) AS after_tax, SUM(rejection) AS rejection "
        "FROM sales_summary WHERE profcen_cd = %s AND period = %s "
    )
    params: list = [unit, period]
    if month is not None:
        sql += "AND month = %s "
        params.append(month)
    sql += "GROUP BY LTRIM(RTRIM(invtype)), LTRIM(RTRIM(salestype))"
    rows = db.fetch_all(sql, params)
    if not rows:
        notes.append(f"No sales summary rows for {when}.")
    body = [
        [
            f"{row['invtype']} {row['salestype']}".strip(),
            {"value": number(row["before_tax"]), "format": "money"},
            {"value": number(row["after_tax"]), "format": "money"},
            {"value": number(row["rejection"]), "format": "money"},
        ]
        for row in rows
    ]
    return {
        "type": "table",
        "title": title,
        "columns": ["Type", "Before tax", "After tax", "Rej before tax"],
        "rows": body,
        "total": {
            "label": "After tax",
            "value": sum(number(row["after_tax"]) for row in rows),
            "format": "money",
        },
    }


def _numbers(unit: str, fy: FinancialYear, notes: list[str]) -> dict:
    types = db.fetch_all(
        "SELECT LTRIM(RTRIM(INV_TYPE)) AS inv_type, LTRIM(RTRIM(Series)) AS series FROM Inv_type WHERE profcen_cd = %s",
        [unit],
    )
    figures = []
    seen = set()
    for row in types:
        inv_type = row["inv_type"]
        if not inv_type or inv_type in seen:
            continue
        seen.add(inv_type)
        doc_type = inv_type if (row["series"] or "").upper() == "Y" else "COMMON"
        for document, label in ((inv_type, "Last invoice no"), (f"P{inv_type}", "Last packing slip no")):
            series = db.fetch_one(
                "SELECT START_NO, LAST_NO FROM docsr_sales "
                "WHERE profcen_cd = %s AND PERIOD = %s AND DOCUMENT = %s AND DOC_TYPE = %s",
                [unit, fy.period, document, doc_type],
            )
            if series is None:
                notes.append(f"No number series {document} / {doc_type} this year.")
                continue
            if _digits(series["LAST_NO"]) < _digits(series["START_NO"]):
                continue
            figures.append({"label": f"{label} ({document})", "value": _digits(series["LAST_NO"]), "format": "count"})
    return {"type": "stats", "figures": figures}


def _wip_values(unit: str, fy: FinancialYear, notes: list[str]) -> tuple[float, float, float]:
    rates = db.fetch_value("SELECT COUNT(*) FROM Wip_rate_master")
    if not int(rates or 0):
        notes.append("No WIP rates in the demo, so WIP value is 0.")
        wip = 0.0
    else:
        wip = _stock_value(unit, fy, ("Y", "W"), with_percent=True)
    vendor = _stock_value(unit, fy, ("V",), with_percent=False)
    finished = _stock_value(unit, fy, ("F",), with_percent=False)
    return wip, vendor, finished


def _stock_value(unit: str, fy: FinancialYear, flags: tuple[str, ...], with_percent: bool) -> float:
    marks = ", ".join("%s" for _ in flags)
    percent = " * ISNULL(wr.rate_percent, 0) / 100.0" if with_percent else ""
    join = (
        "LEFT JOIN Wip_rate_master wr ON wr.item_code = w.Item_code AND wr.dept_code = w.Dept_Code "
        if with_percent
        else ""
    )
    total = db.fetch_value(
        "SELECT SUM((ISNULL(w.OP_BALANCE, 0) + ISNULL(w.Receipt, 0) - ISNULL(w.Issue, 0) "
        "+ ISNULL(w.Adjust_Qty, 0)) * ISNULL(r.rate, 0)" + percent + ") "
        "FROM WorkInProcessMaster w "
        "JOIN DEPT d ON d.DEPT_CODE = w.Dept_Code AND d.WIPFLAG IN (" + marks + ") "
        "LEFT JOIN item_rate_mast r ON r.item_code = w.Item_code " + join + " "
        "WHERE w.Period = %s AND w.profcen_cd = %s",
        [*flags, fy.period, unit],
    )
    return number(total)


def _registers(unit: str, fy: FinancialYear) -> dict:
    rows = db.fetch_all(
        "SELECT DOCUMENT, START_NO, LAST_NO FROM docsr_material "
        "WHERE profcen_cd = %s AND PERIOD = %s AND (LEFT(DOCUMENT, 2) = 'PO' OR LEFT(DOCUMENT, 3) = 'GIN')",
        [unit, fy.period],
    )
    body = []
    for row in rows:
        document = str(row["DOCUMENT"]).strip()
        start = str(row["START_NO"] or "")
        kind = "GIN" if document.upper().startswith("GIN") else _PO_NAMES.get(start[:1].upper(), document)
        used = _digits(row["LAST_NO"]) - _digits(row["START_NO"]) + 1
        body.append([f"{kind} ({document})", {"value": used, "format": "count"}])
    return {
        "type": "table",
        "title": "Purchase orders and GINs used this year",
        "columns": ["Series", "Numbers used"],
        "rows": body,
        "total": {"label": "Numbers used", "value": sum(_cell_value(row[1]) for row in body), "format": "count"},
    }


def _balance(unit: str, code: str, first: str, last: str) -> float | None:
    found = db.fetch_value(
        "SELECT COUNT(*) FROM gl_master WHERE profcen_cd = %s AND acc_code = %s AND yyyy_mm >= %s AND yyyy_mm <= %s",
        [unit, code, first, last],
    )
    if not int(found or 0):
        return None
    total = db.fetch_value(
        "SELECT SUM(amount) FROM gl_master WHERE profcen_cd = %s AND acc_code = %s AND yyyy_mm >= %s AND yyyy_mm <= %s",
        [unit, code, first, last],
    )
    return number(total)


def _banks(unit: str, first: str, last: str) -> list[dict]:
    return db.fetch_all(
        "SELECT b.Bank_name AS bank, SUM(g.amount) AS balance FROM gl_master g "
        "JOIN Bank_master b ON b.Acc_code = g.acc_code "
        "WHERE g.profcen_cd = %s AND g.yyyy_mm >= %s AND g.yyyy_mm <= %s GROUP BY b.Bank_name",
        [unit, first, last],
    )


def _unbooked_gins(unit: str, fy: FinancialYear) -> list[dict]:
    return db.fetch_all(
        "SELECT GIN_TYPE AS gin_type, COUNT(*) AS nos FROM Gin_head g "
        "WHERE g.PROFCEN_CD = %s AND g.GIN_DATE >= %s AND g.GIN_DATE < %s "
        "AND g.INSPECT_DATE IS NOT NULL AND ISNULL(g.ACC_VOUCHER_NO, '') = '' AND g.BILLABLE = 'Y' "
        "AND NOT EXISTS (SELECT 1 FROM [audit] a WHERE a.eventid = 'CANCEL' "
        "AND a.profcen_cd = g.PROFCEN_CD AND a.doc_no = g.GIN_NO) "
        "GROUP BY GIN_TYPE",
        [unit, fy.start, fy.next_day],
    )


def _body(key: str, label: str, fy: FinancialYear, blocks: list, notes: list[str]) -> dict:
    return {
        "key": key,
        "label": label,
        "period": f"{fy.label}, as on {as_of(fy).strftime('%d/%m/%Y')}",
        "blocks": blocks,
        "notes": notes,
    }


def _previous_month(day: date) -> date:
    return day.replace(day=1) - timedelta(days=1)


def _period_of(day: date) -> str:
    year = day.year if day.month >= 4 else day.year - 1
    return f"04/{year}"


def _digits(value) -> int:
    text = "".join(character for character in str(value or "") if character.isdigit())
    return int(text or "0")


def _cell_value(cell) -> float:
    if isinstance(cell, dict):
        return number(cell.get("value"))
    return number(cell)
