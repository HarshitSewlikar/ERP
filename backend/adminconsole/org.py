"""Profit centres, financial years, the company and the feature switches (6.6)."""

from django.utils import timezone

from core import db
from core.errors import NotFound, ValidationFailed
from core.models import AdminPolicy, FeatureFlag, FinancialYearRow, ProfitCentre

from .audit import record

_COMPANY_COLUMNS = ("COMPANY", "ADD1", "ADD2", "CITY", "STATE", "PIN", "PHONE", "EMAIL", "pan_no")


def list_profit_centres() -> list[dict]:
    return [_centre(row) for row in ProfitCentre.objects.order_by("srno", "profcen_cd")]


def _centre(row: ProfitCentre) -> dict:
    return {
        "profcen_cd": row.profcen_cd.strip(),
        "desc": (row.desc or "").strip(),
        "add1": (row.add1 or "").strip(),
        "city": (row.city or "").strip(),
        "state": (row.state or "").strip(),
        "pin": (row.pin or "").strip(),
        "gst_no": (row.gst_no or "").strip(),
        "inuse_flag": (row.inuse_flag or "").strip(),
    }


def update_profit_centre(request, code: str, data: dict) -> dict:
    row = ProfitCentre.objects.filter(profcen_cd=code).first()
    if row is None:
        raise NotFound()
    before = _centre(row)
    for field in ("desc", "add1", "city", "state", "pin", "gst_no", "inuse_flag"):
        if field in data:
            setattr(row, field, data[field])
    row.save()
    record(
        request,
        capability="admin.org.manage",
        action="edit",
        target_type="profit_centre",
        target_id=code,
        target_label=code,
        reason=data["reason"],
        before=before,
        after=_centre(row),
    )
    return _centre(row)


def list_years() -> list[dict]:
    rows = [_year(row) for row in FinancialYearRow.objects.all()]
    return sorted(rows, key=lambda row: row["from_date"], reverse=True)


def _year(row: FinancialYearRow) -> dict:
    return {"from_date": row.from_date, "to_date": row.to_date or "", "inuse_flag": (row.inuse_flag or "").strip()}


def add_next_year(request, reason: str) -> dict:
    """Only the April after the latest year may be added (6.6)."""
    latest = 0
    for row in FinancialYearRow.objects.all():
        text = (row.from_date or "").strip()
        if len(text) == 7 and text[:3] == "04/":
            latest = max(latest, int(text[3:]))
    if latest == 0:
        raise ValidationFailed(details={"from_date": ["There is no financial year to follow."]})
    from_date = f"04/{latest + 1}"
    to_date = f"03/{latest + 2}"
    if FinancialYearRow.objects.filter(from_date=from_date).exists():
        raise ValidationFailed(details={"from_date": [f"{from_date} is already there."]})
    row = FinancialYearRow.objects.create(
        from_date=from_date,
        to_date=to_date,
        user_name=request.user.user_name[:15],
        inuse_flag="Y",
    )
    record(
        request,
        capability="admin.periods.manage",
        action="create",
        target_type="financial_year",
        target_id=from_date,
        target_label=from_date,
        reason=reason,
        after=_year(row),
    )
    return _year(row)


def set_year_in_use(request, from_date: str, inuse_flag: str, reason: str) -> dict:
    row = FinancialYearRow.objects.filter(from_date=from_date).first()
    if row is None:
        raise NotFound()
    flag = (inuse_flag or "").strip().upper()
    if flag not in ("Y", "N"):
        raise ValidationFailed(details={"inuse_flag": ["Use Y or N."]})
    before = _year(row)
    row.inuse_flag = flag
    row.save(update_fields=["inuse_flag"])
    record(
        request,
        capability="admin.periods.manage",
        action="edit",
        target_type="financial_year",
        target_id=from_date,
        target_label=from_date,
        reason=reason,
        before=before,
        after=_year(row),
    )
    return _year(row)


_BEHAVIOUR = (
    ("parameter", "OA_Approval", "When Y, an order acceptance needs approval before it can be invoiced."),
    ("parameter", "duplicate_custpo", "When Y, the same customer purchase-order number may be used again."),
    ("parameter", "LOTAX_CODE", "The tax code that decides how GST amounts are rounded."),
    ("material_para", "CHKSTOCK", "When Y, a material issue checks that the stock is there."),
    ("material_para", "WIP_Dummy_Lock", "When Y, the dummy WIP stock is locked."),
)


def _text(value) -> str:
    return value.strip() if isinstance(value, str) else "" if value is None else str(value).strip()


def company() -> dict:
    row = (
        db.fetch_one(
            "SELECT TOP 1 COMPANY, ADD1, ADD2, CITY, STATE, PIN, PHONE, EMAIL, pan_no, "
            "OA_Approval, duplicate_custpo, LOTAX_CODE FROM parameter"
        )
        or {}
    )
    identity = {key.lower(): _text(row.get(key)) for key in _COMPANY_COLUMNS}
    switches = [
        {"source": "parameter", "key": key, "value": _text(row.get(key)), "explanation": text, "profcen_cd": ""}
        for source, key, text in _BEHAVIOUR
        if source == "parameter"
    ]
    material = db.fetch_all("SELECT profCen_cd, CHKSTOCK, WIP_Dummy_Lock FROM material_para")
    for item in material:
        for key, text in (("CHKSTOCK", _BEHAVIOUR[3][2]), ("WIP_Dummy_Lock", _BEHAVIOUR[4][2])):
            switches.append(
                {
                    "source": "material_para",
                    "key": key,
                    "value": _text(item.get(key)),
                    "explanation": text,
                    "profcen_cd": _text(item.get("profCen_cd")),
                }
            )
    return {**identity, "switches": switches}


def update_company(request, data: dict) -> dict:
    before = company()
    assignments = []
    params = []
    for column in _COMPANY_COLUMNS:
        key = column.lower()
        if key in data:
            assignments.append(f"{column} = %s")
            params.append(data[key])
    if assignments:
        db.execute(f"UPDATE parameter SET {', '.join(assignments)}", params)  # noqa: S608 - column names are fixed
    after = company()
    record(
        request,
        capability="admin.org.manage",
        action="edit",
        target_type="company",
        target_id="parameter",
        target_label="Company",
        reason=data["reason"],
        before=before,
        after=after,
    )
    return after


def list_switches() -> dict:
    flags = [
        {
            "id": row.id,
            "key": row.key.strip(),
            "profcen_cd": (row.profcen_cd or "").strip(),
            "enabled": bool(row.enabled),
        }
        for row in FeatureFlag.objects.order_by("key", "id")
    ]
    policies = [
        {"id": row.id, "key": row.key.strip(), "value": row.value} for row in AdminPolicy.objects.order_by("key")
    ]
    return {"feature_flags": flags, "policies": policies}


def set_feature_flag(request, flag_id: int, enabled: bool, reason: str) -> dict:
    row = FeatureFlag.objects.filter(pk=flag_id).first()
    if row is None:
        raise NotFound()
    before = bool(row.enabled)
    row.enabled = enabled
    row.updated_by = request.user.user_name[:150]
    row.updated_at = timezone.now()
    row.save(update_fields=["enabled", "updated_by", "updated_at"])
    record(
        request,
        capability="admin.system.flags",
        action="edit",
        target_type="feature_flag",
        target_id=row.id,
        target_label=row.key.strip(),
        reason=reason,
        before={"enabled": before},
        after={"enabled": enabled},
    )
    return {"id": row.id, "key": row.key.strip(), "enabled": row.enabled}


def set_policy(request, policy_id: int, value: str, reason: str) -> dict:
    row = AdminPolicy.objects.filter(pk=policy_id).first()
    if row is None:
        raise NotFound()
    text = (value or "").strip()
    if not text:
        raise ValidationFailed(details={"value": ["Enter a value."]})
    before = row.value
    row.value = text[:200]
    row.updated_by = request.user.user_name[:150]
    row.updated_at = timezone.now()
    row.reason = reason[:500]
    row.save(update_fields=["value", "updated_by", "updated_at", "reason"])
    record(
        request,
        capability="admin.system.flags",
        action="edit",
        target_type="admin_policy",
        target_id=row.id,
        target_label=row.key.strip(),
        reason=reason,
        before={"value": before},
        after={"value": row.value},
    )
    return {"id": row.id, "key": row.key.strip(), "value": row.value}
