"""Rights Management (6.6). A user change writes an exception only where it differs from the role."""

import json

from django.db import transaction
from django.utils import timezone

from core.errors import Forbidden, NotFound, ValidationFailed
from core.models import ProfitCentre
from users.models import Menu, RightFlags, Role, RoleRight, User, UserRight
from users.rights import crud_for, menu_index

from .audit import record, require_reason
from .models import RightsSnapshot

_FLAGS = (
    ("view", "view_right"),
    ("add", "add_right"),
    ("edit", "edit_right"),
    ("delete", "delete_right"),
    ("print", "print_right"),
    ("pdf", "pdf_right"),
    ("excel", "excel_right"),
    ("approve", "approve_right"),
)
_OUTPUT = {"print", "pdf", "excel"}
_ROLE_COLUMNS = ("view_right", "add_right", "edit_right", "delete_right")
_FLAG_COLUMNS = ("print_right", "pdf_right", "excel_right", "approve_right")


def grid(subject: str, role_id: int, user_id: int | None, module: str, unit: str, actor=None) -> dict:
    role, person = _subjects(subject, role_id, user_id)
    units = _units(unit)
    menus = _menus(module)
    shown = units[0]
    rows = []
    for node in menus:
        flags = _role_flags(role, node.menu_id, shown)
        if person is not None:
            effective = crud_for(person, node.menu_id, shown)
            flags = {name: getattr(effective, f"can_{name}") for name, _column in _FLAGS}
        rows.append(
            {
                "menu_id": node.menu_id,
                "menu_name": node.menu_name,
                "level": node.level,
                "flags": flags,
            }
        )
    latest, _body = _latest(role.id, subject, person.id if person else None)
    return {
        "subject": subject,
        "role_id": role.id,
        "role_name": role.role_name,
        "user_id": person.id if person else None,
        "module": module,
        "unit": unit,
        "units": units,
        "editable": _may_edit(actor, role, module, person, check_only=True),
        "snapshot_id": latest.id if latest else None,
        "menus": rows,
    }


def save(request, payload: dict) -> dict:
    subject = payload.get("subject") or ""
    role, person = _subjects(subject, int(payload.get("role_id") or 0), _optional_int(payload.get("user_id")))
    module = (payload.get("module") or "").strip()
    units = _units(payload.get("unit") or "")
    _may_edit(request.user, role, module, person, check_only=False)
    incoming = {int(row["menu_id"]): row.get("flags") or {} for row in payload.get("menus") or []}
    menus = _menus(module)
    _check_output(incoming, menus)
    reason = require_reason(payload.get("reason"))
    with transaction.atomic():
        _snapshot(request, role, person, subject, module, units, reason)
        if person is None:
            _save_role(role, menus, units, incoming, request.user.user_name)
        else:
            _save_user(person, role, menus, units, incoming, request.user.user_name)
        record(
            request,
            capability="admin.rights.manage",
            action="edit",
            target_type="rights",
            target_id=str(person.id if person else role.id),
            target_label=person.user_name if person else role.role_name,
            reason=reason,
            before={"module": module, "units": units},
            after={"menus": len(incoming)},
        )
    return grid(subject, role.id, person.id if person else None, module, payload.get("unit") or "", request.user)


def put_back(request, payload: dict) -> dict:
    person = User.objects.filter(pk=int(payload.get("user_id") or 0)).select_related("role").first()
    if person is None or person.role is None:
        raise NotFound()
    module = (payload.get("module") or "").strip()
    units = _units(payload.get("unit") or "")
    _may_edit(request.user, person.role, module, person, check_only=False)
    menus = _menus(module)
    reason = require_reason(payload.get("reason"))
    with transaction.atomic():
        _snapshot(request, person.role, person, "user", module, units, reason)
        UserRight.objects.filter(
            user_id=person.id, menu_id__in=[node.menu_id for node in menus], profcen_cd__in=units
        ).delete()
        record(
            request,
            capability="admin.rights.manage",
            action="put_back",
            target_type="user_right",
            target_id=str(person.id),
            target_label=person.user_name,
            reason=reason,
            before={"module": module, "units": units},
            after={"exceptions": 0},
        )
    return grid("user", person.role_id, person.id, module, payload.get("unit") or "", request.user)


def undo(request, payload: dict) -> dict:
    role = Role.objects.filter(pk=int(payload.get("role_id") or 0)).first()
    if role is None:
        raise NotFound()
    subject = payload.get("subject") or "role"
    user_id = _optional_int(payload.get("user_id"))
    person = User.objects.filter(pk=user_id).first() if user_id else None
    _may_edit(request.user, role, payload.get("module") or "", person, check_only=False)
    row, body = _latest(role.id, subject, user_id)
    if row is None or body is None:
        raise NotFound("There is no earlier snapshot to restore.")
    reason = require_reason(payload.get("reason"))
    with transaction.atomic():
        if body.get("kind") == "user":
            _restore_user(body)
        else:
            _restore_role(role, body)
        record(
            request,
            capability="admin.rights.manage",
            action="undo",
            target_type="rights_snapshot",
            target_id=str(row.id),
            target_label=role.role_name,
            reason=reason,
            before={"snapshot_id": row.id},
            after={"restored": True},
        )
    module = body.get("module") or payload.get("module") or ""
    unit = (body.get("units") or [""])[0]
    return grid(
        subject,
        role.id,
        user_id,
        module,
        unit if len(body.get("units") or []) == 1 else "all",
        request.user,
    )


def explain(user_id: int, menu_id: int, unit: str) -> dict:
    person = User.objects.filter(pk=user_id).select_related("role").first()
    node = menu_index().nodes.get(int(menu_id))
    if person is None or node is None:
        raise NotFound()
    chosen = unit.strip()
    flags = crud_for(person, node.menu_id, chosen)
    role_row = None
    if person.role_id is not None:
        role_row = RoleRight.objects.filter(role_id=person.role_id, menu_id=node.menu_id, profcen_cd=chosen).first()
    own = UserRight.objects.filter(user_id=person.id, menu_id=node.menu_id, profcen_cd=chosen).first()
    steps = [
        "A superuser receives every flag except Approve."
        if person.is_superuser_any
        else "The user is not a superuser.",
        "A role row exists for this menu and unit." if role_row else "The role has no row for this menu and unit.",
        "A user exception exists." if own else "No user exception: the role decides.",
        "Print, PDF and Excel also need View.",
        "Approve follows Edit when neither the user nor the role sets it. Superusers approve nothing.",
    ]
    return {
        "menu_id": node.menu_id,
        "menu_name": node.menu_name,
        "unit": unit.strip(),
        "effective": flags.as_dict(),
        "because": steps,
    }


def _subjects(subject: str, role_id: int, user_id: int | None) -> tuple[Role, User | None]:
    if subject == "user":
        person = User.objects.filter(pk=user_id or 0).select_related("role").first()
        if person is None or person.role is None:
            raise NotFound()
        return person.role, person
    if subject != "role":
        raise ValidationFailed(details={"subject": ["Choose a role or a user."]})
    role = Role.objects.filter(pk=role_id).first()
    if role is None:
        raise NotFound()
    return role, None


def _units(unit: str) -> list[str]:
    text = (unit or "").strip()
    in_use = [
        row.profcen_cd.strip() for row in ProfitCentre.objects.all() if row.in_use and (row.profcen_cd or "").strip()
    ]
    if text.lower() == "all":
        if not in_use:
            raise ValidationFailed(details={"unit": ["No unit is in use."]})
        return in_use
    if text not in in_use:
        raise ValidationFailed(details={"unit": ["Choose a unit that is in use, or all units."]})
    return [text]


def _menus(module: str):
    wanted = (module or "").strip().lower()
    if not wanted:
        raise ValidationFailed(details={"module": ["Choose a module."]})
    nodes = [node for node in menu_index().nodes.values() if node.module == wanted and node.level > 0]
    if not nodes:
        raise ValidationFailed(details={"module": ["That module has no menus."]})
    return sorted(nodes, key=lambda node: (node.level, node.sr_no, node.menu_id))


def _may_edit(actor, role: Role, module: str, person: User | None, check_only: bool) -> bool:
    if role.is_superuser_role or (person is not None and person.is_superuser_any):
        if check_only:
            return False
        raise Forbidden("A superuser role's rights are not edited.")
    if (module or "").strip().lower() == "admin" and actor is not None and not actor.is_superuser_any:
        if check_only:
            return False
        raise Forbidden("Only a superuser may edit rights in Admin.")
    if check_only:
        return True
    if actor is None:
        raise Forbidden()
    return True


def _check_output(incoming: dict, menus) -> None:
    known = {node.menu_id for node in menus}
    problems = []
    for menu_id, flags in incoming.items():
        if menu_id not in known:
            problems.append(f"Menu {menu_id} is not in this module.")
            continue
        view = bool(flags.get("view"))
        if any(bool(flags.get(name)) for name in _OUTPUT) and not view:
            problems.append(f"Menu {menu_id}: Print, PDF and Excel need View.")
    if problems:
        raise ValidationFailed(details={"menus": problems})


def _role_flags(role: Role, menu_id: int, unit: str) -> dict[str, bool]:
    row = RoleRight.objects.filter(role_id=role.id, menu_id=menu_id, profcen_cd=unit).first()
    extra = RightFlags.objects.filter(right_id=row.id).first() if row else None
    flags = {}
    for name, column in _FLAGS:
        source = row if column in _ROLE_COLUMNS else extra
        flags[name] = bool(source and (getattr(source, column) or "").strip().upper() == "Y")
    return flags


def _save_role(role: Role, menus, units: list[str], incoming: dict, actor: str) -> None:
    menu_by_id = {node.menu_id: node for node in menus}
    for menu_id, flags in incoming.items():
        node = menu_by_id[menu_id]
        for unit in units:
            row = RoleRight.objects.filter(role_id=role.id, menu_id=menu_id, profcen_cd=unit).first()
            if row is None:
                row = RoleRight.objects.create(
                    role_name=(role.role_name or "")[:30],
                    role_id=role.id,
                    menu_id=menu_id,
                    profcen_cd=unit,
                    module=(node.module or "")[:20],
                    view_right="N",
                    add_right="N",
                    edit_right="N",
                    delete_right="N",
                )
            for name, column in _FLAGS:
                if column in _ROLE_COLUMNS:
                    setattr(row, column, "Y" if flags.get(name) else "N")
            row.save()
            extra = RightFlags.objects.filter(right_id=row.id).first()
            if extra is None:
                extra = RightFlags(right_id=row.id, updated_by=actor[:150], updated_at=timezone.now())
            for name, column in _FLAGS:
                if column in _FLAG_COLUMNS:
                    setattr(extra, column, "Y" if flags.get(name) else "N")
            extra.updated_by = actor[:150]
            extra.updated_at = timezone.now()
            extra.save()


def _save_user(person: User, role: Role, menus, units: list[str], incoming: dict, actor: str) -> None:
    for node in menus:
        flags = incoming.get(node.menu_id)
        if flags is None:
            continue
        for unit in units:
            role_flags = _role_flags(role, node.menu_id, unit)
            differs = {
                column: ("Y" if flags.get(name) else "N")
                for name, column in _FLAGS
                if bool(flags.get(name)) != role_flags[name]
            }
            existing = UserRight.objects.filter(user_id=person.id, menu_id=node.menu_id, profcen_cd=unit).first()
            if not differs:
                if existing is not None:
                    existing.delete()
                continue
            if existing is None:
                existing = UserRight(user_id=person.id, menu_id=node.menu_id, profcen_cd=unit)
            for _name, column in _FLAGS:
                setattr(existing, column, differs.get(column))
            existing.updated_by = actor[:150]
            existing.updated_at = timezone.now()
            existing.save()


def _snapshot(
    request, role: Role, person: User | None, subject: str, module: str, units: list[str], reason: str
) -> None:
    menus = _menus(module) if module else []
    rows = []
    for node in menus:
        for unit in units:
            if person is None:
                present = RoleRight.objects.filter(role_id=role.id, menu_id=node.menu_id, profcen_cd=unit).exists()
                flags = _role_flags(role, node.menu_id, unit)
                rows.append({"menu_id": node.menu_id, "profcen_cd": unit, "present": present, **flags})
            else:
                own = UserRight.objects.filter(user_id=person.id, menu_id=node.menu_id, profcen_cd=unit).first()
                stored = {name: (getattr(own, column) if own else None) for name, column in _FLAGS}
                rows.append({"menu_id": node.menu_id, "profcen_cd": unit, **stored})
    RightsSnapshot.objects.create(
        role_id=int(role.id),
        role_name=(role.role_name or "")[:50],
        taken_at=timezone.now(),
        taken_by=request.user.user_name[:150],
        reason=(reason or "")[:500] or "snapshot",
        rows=json.dumps(
            {
                "kind": subject,
                "role_id": int(role.id),
                "user_id": person.id if person else None,
                "module": module,
                "units": units,
                "rows": rows,
            }
        ),
    )


def _latest(role_id: int, kind: str, user_id: int | None):
    for row in RightsSnapshot.objects.filter(role_id=int(role_id)).order_by("-id")[:40]:
        body = json.loads(row.rows)
        if body.get("kind") != kind:
            continue
        if kind == "user" and body.get("user_id") != user_id:
            continue
        return row, body
    return None, None


def _restore_role(role: Role, body: dict) -> None:
    for row in body.get("rows") or []:
        existing = RoleRight.objects.filter(
            role_id=role.id, menu_id=row["menu_id"], profcen_cd=row["profcen_cd"]
        ).first()
        if not row.get("present"):
            if existing is not None:
                RightFlags.objects.filter(right_id=existing.id).delete()
                existing.delete()
            continue
        node = Menu.objects.filter(pk=row["menu_id"]).first()
        if existing is None:
            existing = RoleRight.objects.create(
                role_name=(role.role_name or "")[:30],
                role_id=role.id,
                menu_id=row["menu_id"],
                profcen_cd=row["profcen_cd"],
                module=((node.module if node else "") or "")[:20],
            )
        for name, column in _FLAGS:
            if column in _ROLE_COLUMNS:
                setattr(existing, column, "Y" if row.get(name) else "N")
        existing.save()
        extra = RightFlags.objects.filter(right_id=existing.id).first() or RightFlags(right_id=existing.id)
        for name, column in _FLAGS:
            if column in _FLAG_COLUMNS:
                setattr(extra, column, "Y" if row.get(name) else "N")
        extra.updated_by = "undo"
        extra.updated_at = timezone.now()
        extra.save()


def _restore_user(body: dict) -> None:
    user_id = body.get("user_id")
    for row in body.get("rows") or []:
        values = {column: row.get(name) for name, column in _FLAGS}
        existing = UserRight.objects.filter(
            user_id=user_id, menu_id=row["menu_id"], profcen_cd=row["profcen_cd"]
        ).first()
        if all(value in (None, "") for value in values.values()):
            if existing is not None:
                existing.delete()
            continue
        if existing is None:
            existing = UserRight(user_id=user_id, menu_id=row["menu_id"], profcen_cd=row["profcen_cd"])
        for column, value in values.items():
            setattr(existing, column, value or None)
        existing.updated_by = "undo"
        existing.updated_at = timezone.now()
        existing.save()


def _optional_int(value) -> int | None:
    if value in (None, ""):
        return None
    return int(value)
