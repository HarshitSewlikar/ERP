"""Sales dashboard (6.7). Cancelled invoices are those with a CANCEL audit row (decision D6)."""

from datetime import datetime, timedelta

from core import db
from core.dashboards import as_of, cache_key, cached, month_pair, number, publish, route_for, week_starts
from core.fy import FinancialYear

_INVOICE = "frmInvoice"
_OA = "frmOrderAcceptanceLogin"
_OA_APPROVAL = "frmOAApproval"
_CUSTOMERS = "rptCustomerwise"

_NOT_CANCELLED = (
    "AND i.INV_TYPE <> 'RCMINV' "
    "AND NOT EXISTS (SELECT 1 FROM [audit] a WHERE a.eventid = 'CANCEL' "
    "AND a.profcen_cd = i.profcen_cd AND a.doc_no = i.INV_NO) "
    "AND NOT EXISTS (SELECT 1 FROM erp_audit_diff d WHERE d.event = 'CANCEL' "
    "AND d.profcen_cd = i.profcen_cd AND d.doc_no = i.INV_NO) "
)


def figures(user, unit: str, fy: FinancialYear) -> dict:
    shared = cached(cache_key("sales", unit, fy), lambda: _shared(unit, fy))
    blocks = [*shared, _unprinted(user, unit, fy)]
    return publish(user, unit, blocks)


def _shared(unit: str, fy: FinancialYear) -> list[dict]:
    this_start, this_until, prev_start, prev_until = month_pair(fy)
    today = as_of(fy)
    invoices = db.fetch_all(
        "SELECT INV_DT, NET_AMT FROM INVOICE_HED i "  # noqa: S608
        "WHERE i.profcen_cd = %s AND i.INV_DT >= %s AND i.INV_DT < %s " + _NOT_CANCELLED,
        [unit, week_starts(today)[0], today + timedelta(days=1)],
    )
    return [
        _compare(
            "invoice_value",
            "Invoice value including GST, this month against last month to the same day",
            _invoice_value(unit, this_start, this_until),
            _invoice_value(unit, prev_start, prev_until),
            _INVOICE,
        ),
        _money("order_book", "Order book (open quantity times rate)", _order_book(unit, fy), _OA),
        _table("top_customers", "Top 5 customers this year", _top_customers(unit, fy), _CUSTOMERS),
        _count("oa_awaiting", "Order acceptances awaiting approval", _oa_awaiting(unit, fy), _OA_APPROVAL),
        _chart("billing_weekly", "Billing per week, last 8 weeks", _weeks(invoices, today), _INVOICE),
    ]


def _unprinted(user, unit: str, fy: FinancialYear) -> dict:
    total = db.fetch_value(
        "SELECT COUNT(*) FROM INVOICE_HED i WHERE i.profcen_cd = %s AND i.INV_DT >= %s AND i.INV_DT < %s "  # noqa: S608
        "AND ISNULL(i.PRINT_FLG, 'N') <> 'Y' AND i.user_name = %s " + _NOT_CANCELLED,
        [unit, fy.start, fy.next_day, (user.user_name or "")[:15]],
    )
    return _count("unprinted", "My unprinted invoices", total, _INVOICE)


def _invoice_value(unit: str, start, until) -> float:
    total = db.fetch_value(
        "SELECT SUM(i.NET_AMT) FROM INVOICE_HED i "  # noqa: S608
        "WHERE i.profcen_cd = %s AND i.INV_DT >= %s AND i.INV_DT < %s " + _NOT_CANCELLED,
        [unit, start, until],
    )
    return number(total)


def _order_book(unit: str, fy: FinancialYear) -> float:
    total = db.fetch_value(
        "SELECT SUM((d.QUANTITY - ISNULL(d.DISPATCH_QTY, 0)) * ISNULL(d.RATE, 0)) "
        "FROM Custpo_det d WHERE d.profcen_cd = %s AND d.PO_ID_DT >= %s AND d.PO_ID_DT < %s "
        "AND d.QUANTITY > ISNULL(d.DISPATCH_QTY, 0)",
        [unit, fy.start, fy.next_day],
    )
    return number(total)


def _top_customers(unit: str, fy: FinancialYear) -> dict:
    rows = db.fetch_all(
        "SELECT TOP 5 c.Cust_name AS customer, SUM(i.NET_AMT) AS amount "
        "FROM INVOICE_HED i JOIN Cust_mst c ON c.Cust_code = i.CUST_CODE "
        "WHERE i.profcen_cd = %s AND i.INV_DT >= %s AND i.INV_DT < %s " + _NOT_CANCELLED + " "
        "GROUP BY c.Cust_name ORDER BY SUM(i.NET_AMT) DESC",
        [unit, fy.start, fy.next_day],
    )
    return {
        "columns": ["Customer", "Amount"],
        "rows": [[row["customer"], {"value": number(row["amount"]), "format": "money"}] for row in rows],
    }


def _oa_awaiting(unit: str, fy: FinancialYear) -> int:
    """The same waiting marks as a purchase order. A blank flag is not waiting."""
    total = db.fetch_value(
        "SELECT COUNT(DISTINCT PO_ID) FROM Custpo_det WHERE profcen_cd = %s "
        "AND PO_ID_DT >= %s AND PO_ID_DT < %s AND approve_flag IN ('T', 'H')",
        [unit, fy.start, fy.next_day],
    )
    return int(total or 0)


def _weeks(rows: list[dict], end) -> list[dict]:
    series = []
    for start in week_starts(end):
        stop = start + timedelta(days=7)
        amount = 0.0
        for row in rows:
            day = row["INV_DT"]
            if isinstance(day, datetime):
                day = day.date()
            if start <= day < stop:
                amount += number(row["NET_AMT"])
        series.append({"label": start.isoformat(), "value": amount})
    return series


def _shell(key: str, label: str, form_name: str) -> dict:
    return {
        "key": key,
        "label": label,
        "route": route_for("sales", form_name),
        "module": "sales",
        "form_name": form_name,
    }


def _count(key: str, label: str, value, form_name: str) -> dict:
    return {**_shell(key, label, form_name), "format": "count", "value": int(value or 0)}


def _money(key: str, label: str, value: float, form_name: str) -> dict:
    return {**_shell(key, label, form_name), "format": "money", "value": value}


def _compare(key: str, label: str, current: float, previous: float, form_name: str) -> dict:
    return {**_shell(key, label, form_name), "format": "compare", "current": current, "previous": previous}


def _chart(key: str, label: str, series: list[dict], form_name: str) -> dict:
    return {**_shell(key, label, form_name), "format": "chart", "chart": "bar", "series": series}


def _table(key: str, label: str, body: dict, form_name: str) -> dict:
    return {**_shell(key, label, form_name), "format": "table", **body}
