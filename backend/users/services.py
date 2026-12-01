"""The signed-in user's own data: /api/users/me/, /me/rights/ and /me/change-password/ (6.2, 6.4)."""

from django.db import transaction
from django.utils import timezone

from authentication.services.signin import must_change_password, password_change_problems
from core import db
from core.errors import ValidationFailed
from core.models import FeatureFlag, ProfitCentre
from core.scoping import SessionContext

from . import rights
from .models import CapabilityGrant, User, UserAccount


def _text(value) -> str:
    return (value or "").strip() if isinstance(value, str) or value is None else str(value)


def company(unit: str) -> dict:
    """The company (parameter) and the session unit (profcen), for the header and prints (4.7)."""
    row = db.fetch_one("SELECT TOP 1 COMPANY, ADD1, ADD2, CITY, STATE, PIN, PHONE, EMAIL, pan_no FROM parameter") or {}
    pc = ProfitCentre.objects.filter(profcen_cd=unit).first()
    return {
        "name": _text(row.get("COMPANY")),
        "address": ", ".join(_text(row.get(col)) for col in ("ADD1", "ADD2", "CITY") if _text(row.get(col))),
        "state": _text(row.get("STATE")),
        "pin": _text(row.get("PIN")),
        "phone": _text(row.get("PHONE")),
        "email": _text(row.get("EMAIL")),
        "pan": _text(row.get("pan_no")),
        "profit_centre": {
            "profcen_cd": unit,
            "profcen_desc": _text(pc.desc) if pc else "",
            "gst_no": _text(pc.gst_no) if pc else "",
            "state": _text(pc.state) if pc else "",
        },
    }


def feature_flags(unit: str) -> dict[str, bool]:
    """erp_feature_flag: a NULL-unit row applies to all units; the unit's own row overrides it (4.7)."""
    flags: dict[str, bool] = {}
    rows = FeatureFlag.objects.filter(profcen_cd__isnull=True) | FeatureFlag.objects.filter(profcen_cd=unit)
    for row in sorted(rows, key=lambda r: (r.profcen_cd is not None, r.id)):
        flags[row.key.strip()] = bool(row.enabled)
    return flags


def capabilities(user: User) -> list[str]:
    if user.role_id is None:
        return []
    return sorted(set(CapabilityGrant.objects.filter(role_id=user.role_id).values_list("capability", flat=True)))


def me(user: User, context: SessionContext) -> dict:
    role = user.role
    return {
        "user": {
            "id": user.id,
            "user_name": user.user_name,
            "email": _text(user.email),
            "emp_no": _text(user.emp_no),
            "role_id": user.role_id,
            "role_name": role.role_name if role else _text(user.role_name),
        },
        "flags": {
            "is_superuser": bool(user.is_superuser),
            "is_superuser_role": bool(role and role.is_superuser_role),
            "superuser": user.is_superuser_any,
            "must_change_password": must_change_password(user),
        },
        "session": {
            "profcen_cd": context.profcen_cd,
            "financial_year": context.fy.claim,
            "fy_label": context.fy.label,
            "fy_start": context.fy.start,
            "fy_end": context.fy.end,
        },
        "company": company(context.profcen_cd),
        "capabilities": capabilities(user),
        "feature_flags": feature_flags(context.profcen_cd),
    }


def my_rights(user: User, unit: str) -> dict:
    """{profcen_cd, superuser, menus: {"19": flags}, forms: {"FRMINVOICE": flags}} for the session unit (6.4)."""
    granted = rights.rights_map(user, unit)
    index = rights.menu_index()
    forms: dict[str, rights.Rights] = {}
    for menu_id, flags in granted.items():
        node = index.nodes.get(menu_id)
        if node is not None and node.form_key:
            forms[node.form_key] = forms.get(node.form_key, rights.NOTHING) | flags
    return {
        "profcen_cd": unit,
        "superuser": user.is_superuser_any,
        "menus": {str(menu_id): flags.as_dict() for menu_id, flags in sorted(granted.items())},
        "forms": {form: flags.as_dict() for form, flags in sorted(forms.items())},
    }


def change_password(user: User, current: str, new: str, confirm: str) -> None:
    """All problems together (house rule 7); the current password must be right and the new one valid."""
    problems: dict[str, list[str]] = {}
    if not user.check_password(current or ""):
        problems["current_password"] = ["Your current password is not correct."]
    problems.update(password_change_problems(user, current or "", new, confirm))
    if problems:
        raise ValidationFailed(details=problems)
    now = timezone.now()
    with transaction.atomic():
        user.set_password(new)
        user.save(update_fields=["password"])
        UserAccount.objects.filter(user_id=user.id).update(
            must_change_password=False, password_changed_at=now, updated_at=now
        )
