"""Dashboard answers (6.7). Figures are cached per unit, year and day; who may see one is decided after (D4)."""

from datetime import date, timedelta

from django.core.cache import cache
from django.utils import timezone

from core.fy import FinancialYear
from users.rights import form_rights, menu_index

CACHE_SECONDS = 300


def as_of(fy: FinancialYear) -> date:
    """Today, clamped into the financial year (6.8)."""
    today = timezone.localdate()
    if today < fy.start:
        return fy.start
    if today > fy.end:
        return fy.end
    return today


def month_pair(fy: FinancialYear) -> tuple[date, date, date, date]:
    """This month through today, and last month from the 1st through the same day."""
    today = as_of(fy)
    this_start = today.replace(day=1)
    prev_end = this_start - timedelta(days=1)
    prev_start = prev_end.replace(day=1)
    prev_until = date(prev_start.year, prev_start.month, min(today.day, prev_end.day)) + timedelta(days=1)
    return this_start, today + timedelta(days=1), prev_start, prev_until


def week_starts(day: date) -> list[date]:
    monday = day - timedelta(days=day.weekday())
    return [monday - timedelta(weeks=offset) for offset in range(7, -1, -1)]


def route_for(module: str, form_name: str) -> str:
    index = menu_index()
    for menu_id in index.form_menus(module, form_name):
        path = index.nodes[menu_id].route_path
        if path:
            return path
    return ""


def number(value) -> float:
    return float(value or 0)


def publish(user, unit: str, blocks: list[dict]) -> dict:
    """Drop a figure when the user has no View on that figure's own screen. Never send it as 0."""
    visible = []
    for block in blocks:
        form_name = block.get("form_name") or ""
        module = block.get("module") or ""
        if form_name and form_rights(user, unit, module, form_name).can_view:
            visible.append({key: value for key, value in block.items() if key not in {"form_name", "module"}})
    return {
        "figures": [row for row in visible if row["format"] in {"count", "money", "compare"}],
        "charts": [row for row in visible if row["format"] == "chart"],
        "tables": [row for row in visible if row["format"] == "table"],
    }


def cached(key: str, build):
    found = cache.get(key)
    if found is not None:
        return found
    built = build()
    cache.set(key, built, CACHE_SECONDS)
    return built


def cache_key(module: str, unit: str, fy: FinancialYear) -> str:
    return f"dash:{module}:{unit}:{fy.claim}:{as_of(fy).isoformat()}"
