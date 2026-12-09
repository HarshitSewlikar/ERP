"""Reports, Budget, Budget(Acc) and Payroll tabs (an extension beyond Appendix C).

Read-only like the rest of MIS: these build a body from existing SQL Server tables and never write.
Numbers travel as numbers with a format; a missing source is a note (6.8).

Period conventions: CO_Report.Period is nvarchar(6) and holds MMYYYY. Budget_detail/Budget_header.period
is nvarchar(7) and holds the synthetic MM/YYYY. gl_master.yyyy_mm is YYYYMM. The MM/YYYY budget convention
is unverified against historical records and is used only for the training data this project seeds.
"""

from datetime import date, timedelta

from core import db
from core.dashboards import as_of, number
from core.fy import FinancialYear

# NULL-safe mapping shared by the Budget(Acc) aggregates. Valid means: both codes present, the account has no
# NULL budget-code mapping, the account has exactly one distinct budget code, and the code exists in budget_master.
_VALID_MAP_CTE = (
    ";WITH dedup AS (SELECT DISTINCT Acc_Code, Budget_Code FROM Budget_Account), "
    "bad_acct AS ("
    " SELECT Acc_Code FROM dedup WHERE Acc_Code IS NOT NULL GROUP BY Acc_Code"
    " HAVING SUM(CASE WHEN Budget_Code IS NULL THEN 1 ELSE 0 END) > 0"
    " OR COUNT(DISTINCT Budget_Code) > 1"
    "), valid_map AS ("
    " SELECT DISTINCT d.Acc_Code, d.Budget_Code FROM dedup d"
    " WHERE d.Acc_Code IS NOT NULL AND d.Budget_Code IS NOT NULL"
    " AND NOT EXISTS (SELECT 1 FROM bad_acct b WHERE b.Acc_Code = d.Acc_Code)"
    " AND EXISTS (SELECT 1 FROM budget_master bm WHERE bm.budget_code = d.Budget_Code)"
    ") "
)

# Classification of every mapping row that is not used, so the response can explain exclusions.
_MAPPING_DIAGNOSTIC = (
    ";WITH dedup AS (SELECT DISTINCT Acc_Code, Budget_Code FROM Budget_Account) "
    "SELECT 'null_acc' AS kind, Acc_Code, Budget_Code FROM dedup WHERE Acc_Code IS NULL "
    "UNION ALL "
    "SELECT 'incomplete_acct', Acc_Code, NULL FROM dedup "
    "WHERE Acc_Code IS NOT NULL AND Budget_Code IS NULL "
    "UNION ALL "
    "SELECT 'orphan_code', d.Acc_Code, d.Budget_Code FROM dedup d "
    "WHERE d.Acc_Code IS NOT NULL AND d.Budget_Code IS NOT NULL "
    "AND NOT EXISTS (SELECT 1 FROM budget_master bm WHERE bm.budget_code = d.Budget_Code) "
    "UNION ALL "
    "SELECT 'ambiguous_acct', Acc_Code, NULL FROM dedup "
    "WHERE Acc_Code IS NOT NULL GROUP BY Acc_Code HAVING COUNT(DISTINCT Budget_Code) > 1"
)


def reports(unit: str, fy: FinancialYear) -> dict:
    today = as_of(fy)
    periods = _months(fy, today, _mmyyyy)
    notes: list[str] = []
    rows = _co_rows(unit, periods)
    monthly = _co_months(unit, periods)
    if not rows:
        notes.append("No CO report rows for this year.")
    plan = sum(number(row["plan_value"]) for row in rows)
    dispatched = sum(number(row["disp_val"]) for row in rows)
    blocks = [
        {
            "type": "stats",
            "figures": [
                {"label": "Planned value", "value": plan, "format": "money"},
                {"label": "Dispatched value", "value": dispatched, "format": "money"},
                {"label": "Not yet dispatched", "value": plan - dispatched, "format": "money"},
                {"label": "Line items", "value": len(rows), "format": "count"},
            ],
        },
        {
            "type": "table",
            "title": "Plan vs dispatch by customer",
            "columns": ["Customer", "CO", "Item", "Plan", "Dispatched"],
            "rows": [
                [
                    _text(row["cust_name"]),
                    _text(row["co_name"]),
                    _text(row["item_code"]),
                    {"value": number(row["plan_value"]), "format": "money"},
                    {"value": number(row["disp_val"]), "format": "money"},
                ]
                for row in rows
            ],
            "total": {"label": "Dispatched", "value": dispatched, "format": "money"},
        },
        {
            "type": "chart",
            "title": "Dispatched value by month",
            "chart": "bar",
            "series": [{"label": _display_mmyyyy(row["period"]), "value": number(row["disp_val"])} for row in monthly],
        },
    ]
    return _body("reports", "Reports", fy, blocks, notes)


def budget(unit: str, fy: FinancialYear) -> dict:
    today = as_of(fy)
    periods = _months(fy, today, _mm_yyyy)
    notes: list[str] = ["Budget tables have no profit centre, so these amounts are company-wide."]
    items = _budget_items(periods)
    header = _budget_header(periods)
    if not items:
        notes.append("No budget detail rows for this year.")
    total_budget = sum(number(row["amt_budget"]) for row in items)
    total_used = sum(number(row["amt_used"]) for row in items)
    utilised = (total_used / total_budget * 100) if total_budget else 0.0
    item_rows = [
        [
            _text(row["item_code"]) or "(unassigned)",
            {"value": number(row["qty_budget"]), "format": "count"},
            {"value": number(row["qty_used"]), "format": "count"},
            {"value": number(row["amt_budget"]), "format": "money"},
            {"value": number(row["amt_used"]), "format": "money"},
            {"value": number(row["amt_budget"]) - number(row["amt_used"]), "format": "money"},
        ]
        for row in items
    ]
    header_rows = [
        [
            _text(row["period"]),
            _text(row["item_code"]),
            _text(row["acc_code"]),
            _text(row["budget_flag"]),
            _cell(row["amount"]),
            _cell(row["available"]),
            _cell(row["purchase"]),
            _cell(row["purchased"]),
        ]
        for row in header
    ]
    if header:
        notes.append("Budget header figures are shown exactly as stored; their business meaning is unverified.")
    blocks = [
        {
            "type": "stats",
            "figures": [
                {"label": "Budget", "value": total_budget, "format": "money"},
                {"label": "Used", "value": total_used, "format": "money"},
                {"label": "Utilised", "value": utilised, "format": "percent"},
            ],
        },
        {
            "type": "table",
            "title": "Budget detail by item",
            "columns": ["Item", "Qty budget", "Qty used", "Amount budget", "Amount used", "Variance"],
            "rows": item_rows,
            "total": {"label": "Amount budget", "value": total_budget, "format": "money"},
        },
        {
            "type": "table",
            "title": "Budget header (as stored)",
            "columns": ["Period", "Item", "Account", "Flag", "Amount", "Available", "Purchase", "Purchased"],
            "rows": header_rows,
            "total": {"label": "Rows", "value": len(header_rows), "format": "count"},
        },
    ]
    return _body("budget", "Budget", fy, blocks, notes)


def budget_acc(unit: str, fy: FinancialYear) -> dict:
    today = as_of(fy)
    budget_periods = _months(fy, today, _mm_yyyy)
    gl_periods = _months(fy, today, _yyyymm)
    notes: list[str] = _mapping_notes()
    budget_rows = _budget_by_code(budget_periods)
    actual_rows = _actual_by_code(unit, gl_periods)
    descriptions = _budget_descriptions()
    if not budget_rows:
        notes.append("No budget detail rows for this year.")
    if not actual_rows:
        notes.append(f"No GL actuals for FY {fy.label} (unit {unit}).")
    notes.append("Budget amounts are company-wide; GL actuals are for this unit.")

    codes = sorted(set(budget_rows) | set(actual_rows))
    matched_budget = sum(budget_rows[code] for code in codes if code in budget_rows and code in actual_rows)
    total_budget = sum(budget_rows.values())
    total_actual = sum(actual_rows.values())
    table_rows = []
    for code in codes:
        has_budget = code in budget_rows
        has_actual = code in actual_rows
        variance = budget_rows[code] - actual_rows[code] if has_budget and has_actual else None
        table_rows.append(
            [
                _text(code),
                _text(descriptions.get(code, "")),
                _cell(budget_rows[code]) if has_budget else "—",
                _cell(actual_rows[code]) if has_actual else "—",
                _cell(variance) if variance is not None else "—",
            ]
        )
    figures = [{"label": "Budget (company-wide)", "value": total_budget, "format": "money"}]
    if actual_rows:
        figures.append({"label": "GL actual (unit)", "value": total_actual, "format": "money"})
        variance = matched_budget - total_actual
        figures.append({"label": "Variance (budget - actual)", "value": variance, "format": "money"})
    blocks = [
        {"type": "stats", "figures": figures},
        {
            "type": "table",
            "title": "Budget vs GL actual by budget code",
            "columns": ["Budget code", "Description", "Budget (company)", "Actual (unit)", "Variance"],
            "rows": table_rows,
            "total": {"label": "Budget (company-wide)", "value": total_budget, "format": "money"},
        },
    ]
    return _body("budget_acc", "Budget(Acc)", fy, blocks, notes)


def payroll(unit: str, fy: FinancialYear) -> dict:
    today = as_of(fy)
    start = fy.start
    end = today + timedelta(days=1)
    notes: list[str] = [
        "Monthly aggregated attendance cost; not a payslip or salary statement.",
        "The attendance archive is included in the total.",
    ]
    rows = _employee_cost(unit, start, end)
    if not rows:
        notes.append("No employee cost rows for this year.")
    costs = {row["period"]: number(row["cost"]) for row in rows}
    total = sum(costs.values())
    this_key = _yyyymm(today)
    previous = today.replace(day=1) - timedelta(days=1)
    previous_key = _yyyymm(previous)
    blocks = [
        {
            "type": "stats",
            "figures": [
                {"label": "Cost so far", "value": total, "format": "money"},
                {"label": "This month", "value": costs.get(this_key, 0.0), "format": "money"},
                {"label": "Last month", "value": costs.get(previous_key, 0.0), "format": "money"},
            ],
        },
        {
            "type": "table",
            "title": "Employee cost by month",
            "columns": ["Month", "Cost"],
            "rows": [
                [_display_yyyymm(row["period"]), {"value": number(row["cost"]), "format": "money"}] for row in rows
            ],
            "total": {"label": "Cost so far", "value": total, "format": "money"},
        },
        {
            "type": "chart",
            "title": "Employee cost by month",
            "chart": "bar",
            "series": [{"label": _display_yyyymm(row["period"]), "value": number(row["cost"])} for row in rows],
        },
    ]
    return _body("payroll", "PayRoll", fy, blocks, notes)


def _co_rows(unit: str, periods: list[str]) -> list[dict]:
    marks = _marks(len(periods))
    return db.fetch_all(
        "SELECT Cust_name AS cust_name, CO_Name AS co_name, Item_Code AS item_code, "
        "SUM(Plan_Value) AS plan_value, SUM(Disp_Val) AS disp_val "
        "FROM CO_Report WHERE PROFCEN_CD = %s AND Period IN (" + marks + ") "
        "GROUP BY Cust_name, CO_Name, Item_Code ORDER BY SUM(Disp_Val) DESC",
        [unit, *periods],
    )


def _co_months(unit: str, periods: list[str]) -> list[dict]:
    marks = _marks(len(periods))
    sql = (
        "SELECT Period AS period, SUM(Disp_Val) AS disp_val FROM CO_Report "  # noqa: S608
        "WHERE PROFCEN_CD = %s AND Period IN (" + marks + ") GROUP BY Period ORDER BY Period"
    )
    return db.fetch_all(sql, [unit, *periods])


def _budget_items(periods: list[str]) -> list[dict]:
    marks = _marks(len(periods))
    return db.fetch_all(
        "SELECT item_code, SUM(ISNULL(qty_budget, 0)) AS qty_budget, SUM(ISNULL(qty_used, 0)) AS qty_used, "
        "SUM(ISNULL(amt_budget, 0)) AS amt_budget, SUM(ISNULL(amt_used, 0)) AS amt_used "
        "FROM Budget_detail WHERE period IN (" + marks + ") GROUP BY item_code ORDER BY item_code",
        [*periods],
    )


def _budget_header(periods: list[str]) -> list[dict]:
    marks = _marks(len(periods))
    return db.fetch_all(
        "SELECT period, item_code, acc_code, budget_flag, amount, available, purchase, purchased "
        "FROM Budget_header WHERE period IN (" + marks + ") ORDER BY item_code, acc_code",
        [*periods],
    )


def _budget_by_code(periods: list[str]) -> dict[str, float]:
    marks = _marks(len(periods))
    rows = db.fetch_all(
        _VALID_MAP_CTE + "SELECT m.Budget_Code AS budget_code, SUM(ISNULL(bd.amt_budget, 0)) AS budget "
        "FROM Budget_detail bd JOIN valid_map m ON bd.acc_code = m.Acc_Code "
        "WHERE bd.period IN (" + marks + ") GROUP BY m.Budget_Code",
        [*periods],
    )
    return {_text(row["budget_code"]): number(row["budget"]) for row in rows}


def _actual_by_code(unit: str, periods: list[str]) -> dict[str, float]:
    marks = _marks(len(periods))
    rows = db.fetch_all(
        _VALID_MAP_CTE + "SELECT m.Budget_Code AS budget_code, SUM(ISNULL(g.amount, 0)) AS actual "
        "FROM gl_master g JOIN valid_map m ON g.acc_code = m.Acc_Code "
        "WHERE g.profcen_cd = %s AND g.yyyy_mm IN (" + marks + ") GROUP BY m.Budget_Code",
        [unit, *periods],
    )
    return {_text(row["budget_code"]): number(row["actual"]) for row in rows}


def _budget_descriptions() -> dict[str, str]:
    rows = db.fetch_all("SELECT budget_code, MAX(budget_desc) AS budget_desc FROM budget_master GROUP BY budget_code")
    return {_text(row["budget_code"]): _text(row["budget_desc"]) for row in rows if row["budget_code"]}


def _mapping_notes() -> list[str]:
    grouped: dict[str, list[dict]] = {}
    for row in db.fetch_all(_MAPPING_DIAGNOSTIC):
        grouped.setdefault(row["kind"], []).append(row)
    notes: list[str] = []
    if grouped.get("null_acc"):
        notes.append(f"{len(grouped['null_acc'])} Budget_Account row(s) with a NULL account code were excluded.")
    incomplete = grouped.get("incomplete_acct") or []
    if incomplete:
        notes.append(
            f"{len(incomplete)} account(s) with an incomplete mapping (NULL budget code) were excluded: "
            f"{_sample(row['Acc_Code'] for row in incomplete)}."
        )
    orphans = grouped.get("orphan_code") or []
    if orphans:
        notes.append(
            f"{len(orphans)} mapping(s) reference a budget code absent from budget_master and were excluded: "
            f"{_sample(row['Budget_Code'] for row in orphans)}."
        )
    ambiguous = grouped.get("ambiguous_acct") or []
    if ambiguous:
        notes.append(
            f"{len(ambiguous)} account(s) map to more than one budget code and were excluded until resolved: "
            f"{_sample(row['Acc_Code'] for row in ambiguous)}."
        )
    return notes


def _employee_cost(unit: str, start: date, end: date) -> list[dict]:
    sql = (
        "SELECT period, SUM(cost) AS cost FROM ("
        " SELECT CONVERT(char(6), p_Date, 112) AS period, SUM(ISNULL(cost, 0)) AS cost FROM att_detail "
        " WHERE profcen_cd = %s AND p_Date >= %s AND p_Date < %s GROUP BY CONVERT(char(6), p_Date, 112)"
        " UNION ALL"
        " SELECT CONVERT(char(6), p_Date, 112) AS period, SUM(ISNULL(cost, 0)) AS cost FROM att_detail_Arch "
        " WHERE profcen_cd = %s AND p_Date >= %s AND p_Date < %s GROUP BY CONVERT(char(6), p_Date, 112)"
        ") t GROUP BY period ORDER BY period"
    )
    return db.fetch_all(sql, [unit, start, end, unit, start, end])


def _body(key: str, label: str, fy: FinancialYear, blocks: list, notes: list[str]) -> dict:
    return {
        "key": key,
        "label": label,
        "period": f"{fy.label}, as on {as_of(fy).strftime('%d/%m/%Y')}",
        "blocks": blocks,
        "notes": notes,
    }


def _months(fy: FinancialYear, today: date, fmt) -> list[str]:
    months: list[str] = []
    year, month = fy.start.year, fy.start.month
    while (year, month) <= (today.year, today.month):
        months.append(fmt(date(year, month, 1)))
        if month == 12:
            year, month = year + 1, 1
        else:
            month += 1
    return months


def _marks(count: int) -> str:
    return ", ".join(["%s"] * count)


def _mmyyyy(day: date) -> str:
    return f"{day.month:02d}{day.year}"


def _mm_yyyy(day: date) -> str:
    return f"{day.month:02d}/{day.year}"


def _yyyymm(day: date) -> str:
    return f"{day.year}{day.month:02d}"


def _display_mmyyyy(period: str) -> str:
    text = str(period or "").strip()
    return f"{text[:2]}/{text[2:]}" if len(text) == 6 else text


def _display_yyyymm(period: str) -> str:
    text = str(period or "").strip()
    return f"{text[4:]}/{text[:4]}" if len(text) == 6 else text


def _cell(value) -> dict:
    return {"value": number(value), "format": "money"}


def _text(value) -> str:
    return (value or "").strip() if isinstance(value, str) else ("" if value is None else str(value))


def _sample(values) -> str:
    unique = sorted({str(value).strip() for value in values if value is not None and str(value).strip()})
    shown = ", ".join(unique[:5])
    extra = f" (+{len(unique) - 5} more)" if len(unique) > 5 else ""
    return shown + extra
