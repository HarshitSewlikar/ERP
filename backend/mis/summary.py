"""MIS sheet (6.8). A tab is shown unless Module_Info.AFlag for it is present and not Y."""

from datetime import date

from django.core.cache import cache
from django.utils import timezone

from core.fy import FinancialYear
from core.models import ModuleInfo

TABS = (
    ("sales", "Sales"),
    ("material", "Material"),
    ("accounting", "Accounting"),
    ("reports", "Reports"),
    ("budget", "Budget"),
    ("budget_acc", "Budget(Acc)"),
    ("payroll", "PayRoll"),
)
BUILT = {"sales", "material", "accounting", "reports", "budget", "budget_acc", "payroll"}


def _shown() -> dict[str, bool]:
    flags = {}
    for row in ModuleInfo.objects.all():
        name = (row.module_name or "").strip().lower()
        flags[name] = (row.aflag or "").strip().upper() == "Y"
    shown = {}
    for key, label in TABS:
        wanted = label.lower()
        if wanted not in flags and key not in flags:
            shown[key] = True
        else:
            shown[key] = flags.get(wanted, flags.get(key, False))
    return shown


def summary(unit: str, fy: FinancialYear) -> dict:
    today = _as_of(fy)
    flags = _shown()
    return {
        "context": {
            "profcen": unit,
            "fy_start": fy.start,
            "fy_end": fy.end,
            "today": today,
            "fy_label": fy.label,
        },
        "tabs": [{"key": key, "label": label, "shown": flags[key]} for key, label in TABS],
    }


def tab(unit: str, fy: FinancialYear, key: str, refresh: bool) -> dict:
    label = dict(TABS).get(key)
    if label is None or not _shown().get(key):
        from core.errors import NotFound

        raise NotFound()
    cache_key = f"mis:{unit}:{fy.claim}:{key}:{_as_of(fy).isoformat()}"
    if refresh:
        cache.delete(cache_key)
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    body = _built(unit, fy, key) if key in BUILT else _unbuilt(key, label, fy)
    cache.set(cache_key, body, 300)
    return body


def _as_of(fy: FinancialYear) -> date:
    today = timezone.localdate()
    if today < fy.start:
        return fy.start
    if today > fy.end:
        return fy.end
    return today


def _unbuilt(key: str, label: str, fy: FinancialYear) -> dict:
    return {
        "key": key,
        "label": label,
        "period": f"{fy.label}, as on {_as_of(fy).strftime('%d/%m/%Y')}",
        "blocks": [],
        "notes": ["Not built in the trainee version"],
    }


def _built(unit: str, fy: FinancialYear, key: str) -> dict:
    from .extra_tabs import budget, budget_acc, payroll, reports
    from .tabs import accounting, material, sales

    builders = {
        "sales": sales,
        "material": material,
        "accounting": accounting,
        "reports": reports,
        "budget": budget,
        "budget_acc": budget_acc,
        "payroll": payroll,
    }
    return builders[key](unit, fy)
