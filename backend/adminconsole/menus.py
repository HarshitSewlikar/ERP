"""Menu management (menu 103). A new id is MAX(Menu_id) + 1. A child's level is greater than its parent's."""

from django.db import transaction

from core.errors import Conflict, NotFound, ValidationFailed
from users.models import Menu, RightFlags, RoleRight, UserRight

from .audit import record

_FIELDS = ("menu_name", "parent_id", "sr_no", "is_hide", "check_right", "form_name", "route_path", "is_report")


def list_menus(module: str) -> list[dict]:
    rows = Menu.objects.filter(module__iexact=module.strip()).order_by("menu_level", "sr_no", "menu_id")
    return [_row(menu) for menu in rows]


def _row(menu: Menu) -> dict:
    return {
        "menu_id": menu.menu_id,
        "menu_name": (menu.menu_name or "").strip(),
        "module": (menu.module or "").strip(),
        "menu_level": menu.menu_level,
        "parent_id": (menu.parent_id or "").strip(),
        "sr_no": menu.sr_no,
        "is_hide": (menu.is_hide or "").strip(),
        "check_right": (menu.check_right or "").strip(),
        "form_name": (menu.form_name or "").strip(),
        "route_path": (menu.route_path or "").strip(),
        "is_report": (menu.is_report or "").strip(),
    }


def _parent(parent_id: str) -> Menu:
    if not str(parent_id).strip().isdigit():
        raise ValidationFailed(details={"parent_id": ["Choose a parent menu."]})
    parent = Menu.objects.filter(menu_id=int(parent_id)).first()
    if parent is None:
        raise ValidationFailed(details={"parent_id": ["That parent menu does not exist."]})
    return parent


def add_menu(request, data: dict) -> dict:
    parent = _parent(data.get("parent_id", ""))
    level = parent.menu_level + 1
    if level <= parent.menu_level:
        raise ValidationFailed(details={"menu_level": ["A child must sit below its parent."]})
    new_id = (Menu.objects.order_by("-menu_id").values_list("menu_id", flat=True).first() or 0) + 1
    menu = Menu.objects.create(
        menu_id=new_id,
        menu_name=(data.get("menu_name") or "").strip() or "New menu",
        module=(parent.module or "").strip(),
        menu_level=level,
        parent_id=str(parent.menu_id),
        sr_no=int(data.get("sr_no") or 0),
        is_hide=(data.get("is_hide") or "N").strip()[:1],
        check_right=(data.get("check_right") or "Y").strip()[:1],
        form_name=(data.get("form_name") or "").strip(),
        route_path=(data.get("route_path") or "").strip(),
        is_report=(data.get("is_report") or "0").strip()[:1],
    )
    record(
        request,
        capability="admin.menus.manage",
        action="create",
        target_type="menu",
        target_id=menu.menu_id,
        target_label=menu.menu_name,
        reason=data["reason"],
        after=_row(menu),
    )
    return _row(menu)


def edit_menu(request, menu_id: int, data: dict) -> dict:
    menu = Menu.objects.filter(menu_id=menu_id).first()
    if menu is None:
        raise NotFound()
    before = _row(menu)
    if "parent_id" in data and str(data["parent_id"]).strip() != (menu.parent_id or "").strip():
        parent = _parent(data["parent_id"])
        if parent.menu_id == menu.menu_id:
            raise ValidationFailed(details={"parent_id": ["A menu cannot be its own parent."]})
        menu.parent_id = str(parent.menu_id)
        menu.menu_level = parent.menu_level + 1
        menu.module = (parent.module or "").strip()
    for field in _FIELDS:
        if field in data and field != "parent_id":
            value = data[field]
            setattr(menu, field, value if field == "sr_no" else str(value).strip())
    menu.save()
    record(
        request,
        capability="admin.menus.manage",
        action="edit",
        target_type="menu",
        target_id=menu.menu_id,
        target_label=menu.menu_name,
        reason=data["reason"],
        before=before,
        after=_row(menu),
    )
    return _row(menu)


def delete_leaf(request, menu_id: int, reason: str) -> None:
    menu = Menu.objects.filter(menu_id=menu_id).first()
    if menu is None:
        raise NotFound()
    if Menu.objects.filter(parent_id=str(menu.menu_id)).exists():
        raise Conflict("This menu still has children. Delete those first.")
    with transaction.atomic():
        right_ids = list(RoleRight.objects.filter(menu_id=menu.menu_id).values_list("id", flat=True))
        RightFlags.objects.filter(right_id__in=right_ids).delete()
        RoleRight.objects.filter(menu_id=menu.menu_id).delete()
        UserRight.objects.filter(menu_id=menu.menu_id).delete()
        record(
            request,
            capability="admin.menus.manage",
            action="delete",
            target_type="menu",
            target_id=menu.menu_id,
            target_label=menu.menu_name,
            reason=reason,
            before=_row(menu),
        )
        menu.delete()
