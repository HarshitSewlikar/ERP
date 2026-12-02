"""Admin reports (6.6). Filters, a table, and a server total. Excel and PDF are separate responses."""

from datetime import datetime, timedelta

from django.utils import timezone
from django.utils.dateparse import parse_date

from authentication.models import LoginEvent, LoginLockout
from core import db
from core.errors import ValidationFailed
from users.models import RoleRight, User, UserProfcen
from users.rights import crud_for

from .models import AdminAudit

_USER_COLUMNS = ["user_name", "role_name", "units", "is_active", "last_login", "locked"]
_LOGIN_COLUMNS = ["at", "user_name", "event", "profcen_cd", "financial_year", "detail"]
_RIGHTS_COLUMNS = ["who", "menu_id", "can_view", "can_add", "can_edit", "can_delete"]
_LOG_COLUMNS = ["at", "user_name", "module", "action", "target", "reason"]


def user_list(query) -> dict:
    now = timezone.now()
    wanted_role = (query.get("role_name") or "").strip().lower()
    wanted_name = (query.get("user_name") or "").strip().lower()
    active = (query.get("active") or "").strip().upper()
    locked_only = (query.get("locked") or "").strip().upper()
    rows = []
    for user in User.objects.select_related("role").order_by("user_name"):
        role_name = user.role.role_name if user.role else (user.role_name or "")
        if wanted_role and wanted_role not in role_name.lower():
            continue
        if wanted_name and wanted_name not in user.user_name.lower():
            continue
        if active == "Y" and not user.is_active:
            continue
        if active == "N" and user.is_active:
            continue
        units = [
            code.strip() for code in UserProfcen.objects.filter(user_id=user.id).values_list("profcen_cd", flat=True)
        ]
        lock = LoginLockout.objects.filter(user_name=user.user_name).first()
        locked = bool(lock and lock.locked_until and lock.locked_until > now)
        if locked_only == "Y" and not locked:
            continue
        rows.append(
            {
                "user_name": user.user_name,
                "role_name": role_name,
                "units": ", ".join(units),
                "is_active": user.is_active,
                "last_login": user.last_login,
                "locked": locked,
            }
        )
    return _table(_USER_COLUMNS, rows)


def login_history(unit: str, query) -> dict:
    _refuse_other_unit(unit, query.get("profcen_cd"))
    rows = LoginEvent.objects.filter(profcen_cd=unit).order_by("-at")
    user_name = (query.get("user_name") or "").strip()
    event = (query.get("event") or "").strip()
    if user_name:
        rows = rows.filter(user_name__iexact=user_name)
    if event:
        rows = rows.filter(event=event)
    start = _day(query.get("date_from"), "date_from")
    end = _day(query.get("date_to"), "date_to")
    if start:
        rows = rows.filter(at__gte=start)
    if end:
        rows = rows.filter(at__lt=end + timedelta(days=1))
    body = [
        {
            "at": row.at,
            "user_name": row.user_name,
            "event": row.event,
            "profcen_cd": row.profcen_cd,
            "financial_year": row.financial_year,
            "detail": row.detail,
        }
        for row in rows[:500]
    ]
    return _table(_LOGIN_COLUMNS, body)


def rights_report(unit: str, query) -> dict:
    """Who holds what: by role, by user (effective) or by menu. The unit is the session unit."""
    _refuse_other_unit(unit, query.get("profcen_cd"))
    by = (query.get("by") or "role").strip().lower()
    role_name = (query.get("role_name") or "").strip()
    user_name = (query.get("user_name") or "").strip()
    menu_id = (query.get("menu_id") or "").strip()
    if by == "user":
        holder = User.objects.filter(user_name__iexact=user_name).select_related("role").first()
        rows = _effective_rows(holder, unit) if holder else []
    elif by == "menu":
        rows = _menu_rows(unit, int(menu_id) if menu_id.isdigit() else 0)
    else:
        rows = _role_rows(unit, role_name)
    return _table(_RIGHTS_COLUMNS, rows)


def system_logs(unit: str, query) -> dict:
    _refuse_other_unit(unit, query.get("profcen_cd"))
    user_name = (query.get("user_name") or "").strip()
    module = (query.get("module") or "").strip()
    document = (query.get("document") or "").strip()
    start = _day(query.get("date_from"), "date_from")
    end = _day(query.get("date_to"), "date_to")
    admin_rows = AdminAudit.objects.order_by("-at")
    if user_name:
        admin_rows = admin_rows.filter(actor_name__iexact=user_name)
    if start:
        admin_rows = admin_rows.filter(at__gte=start)
    if end:
        admin_rows = admin_rows.filter(at__lt=end + timedelta(days=1))
    admin = [
        {
            "at": row.at,
            "user_name": row.actor_name,
            "module": "admin",
            "action": row.action,
            "target": row.target_label,
            "reason": row.reason,
        }
        for row in admin_rows[:200]
        if not module or module.lower() in "admin"
    ]
    documents = _document_audit(unit, user_name, module, document, start, end)
    combined = admin + documents
    return _table(_LOG_COLUMNS, combined)


def _document_audit(unit, user_name, module, document, start, end) -> list[dict]:
    sql = "SELECT TOP 200 created_at, user_id, module, event, doc_no FROM erp_audit_diff WHERE profcen_cd = %s"
    params: list = [unit]
    if user_name:
        sql += " AND user_id = %s"
        params.append(user_name)
    if module:
        sql += " AND module = %s"
        params.append(module)
    if document:
        sql += " AND doc_no = %s"
        params.append(document)
    if start:
        sql += " AND created_at >= %s"
        params.append(start)
    if end:
        sql += " AND created_at < %s"
        params.append(end + timedelta(days=1))
    sql += " ORDER BY created_at DESC"
    return [
        {
            "at": row["created_at"],
            "user_name": row["user_id"],
            "module": row["module"],
            "action": row["event"],
            "target": row["doc_no"],
            "reason": "",
        }
        for row in db.fetch_all(sql, params)
    ]


def _role_rows(unit: str, role_name: str) -> list[dict]:
    rows = RoleRight.objects.filter(profcen_cd=unit).order_by("role_name", "menu_id")
    if role_name:
        rows = rows.filter(role_name__iexact=role_name)
    return [
        {
            "who": row.role_name,
            "menu_id": row.menu_id,
            "can_view": (row.view_right or "").strip().upper() == "Y",
            "can_add": (row.add_right or "").strip().upper() == "Y",
            "can_edit": (row.edit_right or "").strip().upper() == "Y",
            "can_delete": (row.delete_right or "").strip().upper() == "Y",
        }
        for row in rows[:500]
    ]


def _effective_rows(holder: User, unit: str) -> list[dict]:
    granted = []
    for row in RoleRight.objects.filter(role_id=holder.role_id, profcen_cd=unit).order_by("menu_id")[:300]:
        flags = crud_for(holder, row.menu_id, unit)
        if flags.can_view:
            granted.append(
                {
                    "who": holder.user_name,
                    "menu_id": row.menu_id,
                    "can_view": flags.can_view,
                    "can_add": flags.can_add,
                    "can_edit": flags.can_edit,
                    "can_delete": flags.can_delete,
                }
            )
    return granted


def _menu_rows(unit: str, menu_id: int) -> list[dict]:
    if not menu_id:
        return []
    body = []
    holders = User.objects.filter(is_active=True).select_related("role")
    for holder in holders:
        flags = crud_for(holder, menu_id, unit)
        if flags.can_view:
            body.append(
                {
                    "who": holder.user_name,
                    "menu_id": menu_id,
                    "can_view": True,
                    "can_add": flags.can_add,
                    "can_edit": flags.can_edit,
                    "can_delete": flags.can_delete,
                }
            )
    return body


def _table(columns: list[str], rows: list[dict]) -> dict:
    return {"columns": columns, "rows": rows, "total": len(rows)}


def _refuse_other_unit(session_unit: str, requested) -> None:
    text = (requested or "").strip()
    if text and text != session_unit.strip():
        raise ValidationFailed(details={"profcen_cd": ["Reports use the unit you signed in to."]})


def _day(value: str | None, field: str) -> datetime | None:
    text = (value or "").strip()
    if not text:
        return None
    parsed = parse_date(text)
    if parsed is None:
        raise ValidationFailed(details={field: ["Use a date like 2026-04-01."]})
    return timezone.make_aware(datetime(parsed.year, parsed.month, parsed.day))
