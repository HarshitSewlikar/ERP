"""The session rule of section 4.4: the unit and the financial year of a request come only from the token.

Nothing else in the code base reads a unit or a year from a request (house rule 2; guarded by a test).
"""

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from .errors import ERPError, Forbidden, NotFound
from .fy import FinancialYear, InvalidFinancialYear, parse_claim

SESSION_INCOMPLETE = "Your session has no profit centre / financial year. Please sign in again."

# Request keys that name a unit. "unit" alone is not one: items have a unit of measure.
UNIT_KEYS = frozenset({"profcen_cd", "profcen", "profit_centre", "profit_center"})
UNIT_HEADERS = ("X-Profcen-Cd", "X-Profit-Centre", "X-Profit-Center")

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)?$")


class SessionIncomplete(ERPError):
    status = 400
    code = "session_incomplete"
    default_message = SESSION_INCOMPLETE


class OtherProfitCentre(Forbidden):
    code = "profit_centre_mismatch"
    default_message = "This request names another profit centre. Switch to it first."


@dataclass(frozen=True)
class SessionContext:
    profcen_cd: str
    fy: FinancialYear
    sid: str


def context_from_claims(claims: Mapping) -> SessionContext:
    """The unit, year and session id of a validated token; 400 when the token lacks the unit or the year."""
    unit = str(claims.get("profcen_cd") or "").strip()
    try:
        fy = parse_claim(str(claims.get("financial_year") or ""))
    except InvalidFinancialYear:
        fy = None
    if not unit or fy is None:
        raise SessionIncomplete()
    return SessionContext(profcen_cd=unit, fy=fy, sid=str(claims.get("sid") or ""))


def session_context(request) -> SessionContext:
    if request.auth is None:
        raise SessionIncomplete()
    return context_from_claims(request.auth)


def session_profcen(request) -> str:
    return session_context(request).profcen_cd


def fin_year_bounds(request) -> FinancialYear:
    return session_context(request).fy


def _unit_values(container) -> Iterable[str]:
    if isinstance(container, Mapping):
        for key, value in container.items():
            if str(key).strip().lower() in UNIT_KEYS and value not in (None, ""):
                yield str(value)
            elif isinstance(value, list | tuple):
                for item in value:
                    if isinstance(item, Mapping):
                        yield from _unit_values(item)


def named_units(request) -> set[str]:
    """Every unit a request names in its query string, its body (and its lines) or its headers."""
    found: set[str] = set()
    for key in request.query_params:
        if key.strip().lower() in UNIT_KEYS:
            found.update(v for v in request.query_params.getlist(key) if v)
    found.update(_unit_values(request.data))
    for header in UNIT_HEADERS:
        value = request.headers.get(header)
        if value:
            found.add(value)
    return {value.strip() for value in found}


def reject_other_unit(request, session_unit: str) -> None:
    """403 when a request names any unit but the session's; naming the session's own unit is harmless."""
    others = sorted(unit for unit in named_units(request) if unit != session_unit)
    if others:
        raise OtherProfitCentre(details={"profcen_cd": others})


def fy_filter(field: str, fy: FinancialYear) -> dict:
    """ORM filter for a date in the year: field >= start AND field < next day (house rules 3 and 8)."""
    return {f"{field}__gte": fy.start, f"{field}__lt": fy.next_day}


def fy_sql(column: str, fy: FinancialYear) -> tuple[str, list]:
    """Raw SQL fragment for the same filter. The column comes from code, never from a request (house rule 16)."""
    if not _IDENTIFIER.match(column):
        raise ValueError(f"Not a column name: {column!r}")
    return f"{column} >= %s AND {column} < %s", [fy.start, fy.next_day]


def get_in_session_year(queryset, date_field: str, request, **lookup):
    """A record of the session year; a record of another year answers 404 as if it did not exist (6.3)."""
    obj = queryset.filter(**lookup, **fy_filter(date_field, fin_year_bounds(request))).first()
    if obj is None:
        raise NotFound()
    return obj
