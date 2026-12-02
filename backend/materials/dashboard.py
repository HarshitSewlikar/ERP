"""Materials dashboard (6.7). A query that fails raises; it is never reported as zero."""

from datetime import datetime, timedelta

from core import db
from core.dashboards import cache_key, cached, month_pair, number, publish, route_for, week_starts
from core.fy import FinancialYear

_PO_AWAITING = "frmPurchaseOrderApproval"
_PO_VALUE = "purchase order"
_GIN = "frmGin"
_GIN_INSPECT = "frmGinInspection"


def figures(user, unit: str, fy: FinancialYear) -> dict:
    blocks = cached(cache_key("materials", unit, fy), lambda: _blocks(unit, fy))
    return publish(user, unit, blocks)


def _blocks(unit: str, fy: FinancialYear) -> list[dict]:
    this_start, this_until, prev_start, prev_until = month_pair(fy)
    po_awaiting = db.fetch_value(
        "SELECT COUNT(*) FROM Po_head WHERE PROFCEN_CD = %s AND LEFT(PO_NO, 1) = 'D' "
        "AND approval_flag IN ('T', 'H') AND PO_DATE >= %s AND PO_DATE < %s",
        [unit, fy.start, fy.next_day],
    )
    gin_awaiting = db.fetch_value(
        "SELECT COUNT(*) FROM Gin_head WHERE PROFCEN_CD = %s AND INSPECT_DATE IS NULL "
        "AND BILLABLE = 'Y' AND GIN_DATE >= %s AND GIN_DATE < %s",
        [unit, fy.start, fy.next_day],
    )
    receipts = db.fetch_all(
        "SELECT GIN_DATE FROM Gin_head WHERE PROFCEN_CD = %s AND BILLABLE = 'Y' AND GIN_DATE >= %s AND GIN_DATE < %s",
        [unit, week_starts(this_until - timedelta(days=1))[0], this_until],
    )
    return [
        _count("po_awaiting", "Purchase orders awaiting approval", po_awaiting, "materials", _PO_AWAITING),
        _count("gin_awaiting", "GINs awaiting inspection", gin_awaiting, "materials", _GIN_INSPECT),
        _compare(
            "po_value",
            "Purchase order value, this month against last month to the same day",
            _po_value(unit, this_start, this_until),
            _po_value(unit, prev_start, prev_until),
            "materials",
            _PO_VALUE,
        ),
        _compare(
            "gin_value",
            "GIN value, this month against last month to the same day",
            _gin_value(unit, this_start, this_until),
            _gin_value(unit, prev_start, prev_until),
            "materials",
            _GIN,
        ),
        _chart(
            "receipts_weekly",
            "Receipts per week, last 8 weeks",
            _weeks(receipts, this_until - timedelta(days=1)),
            "materials",
            _GIN,
        ),
    ]


def _po_value(unit: str, start, until) -> float:
    total = db.fetch_value(
        "SELECT SUM(BASIC_AMT) FROM Po_head WHERE PROFCEN_CD = %s AND PRINT_FLAG = 'Y' "
        "AND LEFT(PO_NO, 1) <> 'D' AND PO_DATE >= %s AND PO_DATE < %s",
        [unit, start, until],
    )
    return number(total)


def _gin_value(unit: str, start, until) -> float:
    total = db.fetch_value(
        "SELECT SUM(inv_amt) FROM Gin_head g WHERE g.PROFCEN_CD = %s AND g.BILLABLE = 'Y' "
        "AND g.GIN_DATE >= %s AND g.GIN_DATE < %s "
        "AND NOT EXISTS (SELECT 1 FROM [audit] a WHERE a.eventid = 'CANCEL' "
        "AND a.profcen_cd = g.PROFCEN_CD AND a.doc_no = g.GIN_NO)",
        [unit, start, until],
    )
    return number(total)


def _weeks(rows: list[dict], end) -> list[dict]:
    series = []
    for start in week_starts(end):
        stop = start + timedelta(days=7)
        count = 0
        for row in rows:
            day = row["GIN_DATE"]
            if isinstance(day, datetime):
                day = day.date()
            if start <= day < stop:
                count += 1
        series.append({"label": start.isoformat(), "value": count})
    return series


def _count(key: str, label: str, value, module: str, form_name: str) -> dict:
    return {
        "key": key,
        "label": label,
        "format": "count",
        "value": int(value or 0),
        "route": route_for(module, form_name),
        "module": module,
        "form_name": form_name,
    }


def _compare(key: str, label: str, current: float, previous: float, module: str, form_name: str) -> dict:
    return {
        "key": key,
        "label": label,
        "format": "compare",
        "current": current,
        "previous": previous,
        "route": route_for(module, form_name),
        "module": module,
        "form_name": form_name,
    }


def _chart(key: str, label: str, series: list[dict], module: str, form_name: str) -> dict:
    return {
        "key": key,
        "label": label,
        "format": "chart",
        "chart": "bar",
        "series": series,
        "route": route_for(module, form_name),
        "module": module,
        "form_name": form_name,
    }
