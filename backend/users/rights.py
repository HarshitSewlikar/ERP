"""Effective rights (section 4.5), implemented once. The permission class, the module gate, the menu tree,
/me/rights/ and the admin "explain" all read rights through this module.

Caching (decisions D1 and D2): rights maps and the menu index are cached under an epoch made of an app-side
version, bumped on every rights / role / user / menu write the app makes, and a fingerprint of those tables taken
once per request, so a change made with SQL alone shows on the next request (6.4 acceptance).
"""

from dataclasses import asdict, dataclass, fields

from django.core.cache import cache
from django.db import connection

from authentication.services.eligibility import user_unit_codes
from core.request_context import current_request_scope

from .models import Menu, RightFlags, Role, RoleRight, User, UserProfcen, UserRight

CACHE_SECONDS = 300
_VERSION_KEY = "rights:version"
_FINGERPRINT_TABLES = tuple(
    model._meta.db_table for model in (Menu, RoleRight, RightFlags, UserRight, Role, User, UserProfcen)
)


@dataclass(frozen=True)
class Rights:
    can_view: bool = False
    can_add: bool = False
    can_edit: bool = False
    can_delete: bool = False
    can_print: bool = False
    can_pdf: bool = False
    can_excel: bool = False
    can_approve: bool = False

    def as_dict(self) -> dict[str, bool]:
        return asdict(self)

    def __or__(self, other: "Rights") -> "Rights":
        return Rights(**{f.name: getattr(self, f.name) or getattr(other, f.name) for f in fields(self)})

    def has(self, flag: str) -> bool:
        return bool(getattr(self, flag))


FLAGS = tuple(f.name for f in fields(Rights))
NOTHING = Rights()
SUPERUSER = Rights(**{flag: flag != "can_approve" for flag in FLAGS})  # step 2: everything except Approve


# --- the epoch -----------------------------------------------------------------------------------------------


def bump_rights_version() -> None:
    """Call after any write to rights, roles, users, user units or menus."""
    try:
        cache.incr(_VERSION_KEY)
    except ValueError:
        cache.set(_VERSION_KEY, 1, None)


def _db_fingerprint() -> str:
    # Table names come from the models, never from a request.
    parts = ", ".join(
        f"(SELECT CHECKSUM_AGG(BINARY_CHECKSUM(*)) FROM [{table}]), (SELECT COUNT_BIG(*) FROM [{table}])"  # noqa: S608
        for table in _FINGERPRINT_TABLES
    )
    with connection.cursor() as cursor:
        cursor.execute(f"SELECT {parts}")
        return ".".join("" if value is None else str(value) for value in cursor.fetchone())


def rights_epoch() -> str:
    """The cache epoch; the fingerprint is read at most once per request (and on every call outside one)."""
    scope = current_request_scope()
    if scope is not None and "rights_epoch" in scope:
        return scope["rights_epoch"]
    epoch = f"{cache.get_or_set(_VERSION_KEY, 0, None)}:{_db_fingerprint()}"
    if scope is not None:
        scope["rights_epoch"] = epoch
    return epoch


# --- the menu index ------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class MenuNode:
    menu_id: int
    menu_name: str
    module: str  # lower case
    level: int
    parent_id: str
    form_key: str  # upper case, trimmed
    check_right: bool  # 'Y' or '1' = enforced (4.6)
    hidden: bool
    sr_no: int
    is_report: bool
    route_path: str


@dataclass(frozen=True)
class MenuIndex:
    nodes: dict[int, MenuNode]
    by_form: dict[tuple[str, str], tuple[int, ...]]
    roots: dict[str, MenuNode]  # module -> its level-0 row

    def form_menus(self, module: str, form_name: str) -> tuple[int, ...]:
        return self.by_form.get((module.strip().lower(), form_key(form_name)), ())

    def module_menus(self, module: str) -> list[int]:
        """The menus inside a module: its rows below the level-0 root (the root is the module itself)."""
        wanted = module.strip().lower()
        return [node.menu_id for node in self.nodes.values() if node.module == wanted and node.level > 0]


def form_key(form_name: str | None) -> str:
    return (form_name or "").strip().upper()


def _node(menu: Menu) -> MenuNode:
    return MenuNode(
        menu_id=menu.menu_id,
        menu_name=(menu.menu_name or "").strip(),
        module=(menu.module or "").strip().lower(),
        level=menu.menu_level,
        parent_id=(menu.parent_id or "").strip(),
        form_key=form_key(menu.form_name),
        check_right=(menu.check_right or "").strip().upper() in ("Y", "1"),
        hidden=(menu.is_hide or "").strip().upper() == "Y",
        sr_no=menu.sr_no or 0,
        is_report=(menu.is_report or "").strip() == "1",
        route_path=(menu.route_path or "").strip(),
    )


def menu_index() -> MenuIndex:
    key = f"rights:menus:{rights_epoch()}"
    index = cache.get(key)
    if index is None:
        nodes = {menu.menu_id: _node(menu) for menu in Menu.objects.all()}
        by_form: dict[tuple[str, str], list[int]] = {}
        roots: dict[str, MenuNode] = {}
        for node in nodes.values():
            if node.form_key:
                by_form.setdefault((node.module, node.form_key), []).append(node.menu_id)
            if node.level == 0 and node.module and node.module not in roots:
                roots[node.module] = node
        index = MenuIndex(nodes, {k: tuple(sorted(v)) for k, v in by_form.items()}, roots)
        cache.set(key, index, CACHE_SECONDS)
    return index


# --- crud_for ------------------------------------------------------------------------------------------------


def _yn(value: str | None) -> str | None:
    value = (value or "").strip().upper()
    return value if value in ("Y", "N") else None


def _own_else_role(own: str | None, role: str | None) -> bool:
    mine = _yn(own)
    return mine == "Y" if mine else _yn(role) == "Y"


def combine(role: RoleRight | None, flags: RightFlags | None, own: UserRight | None) -> Rights:
    """Steps 3 to 6 for one menu in one unit: the role row, its flags row and the user's own exception row."""
    if role is None and own is None:
        return NOTHING

    def given(source, name):
        return getattr(source, name) if source is not None else None

    view, add, edit, delete = (
        _own_else_role(given(own, name), given(role, name))
        for name in ("view_right", "add_right", "edit_right", "delete_right")
    )
    printing, pdf, excel = (
        _own_else_role(given(own, name), given(flags, name)) and view
        for name in ("print_right", "pdf_right", "excel_right")
    )
    approve = _yn(given(own, "approve_right")) or _yn(given(flags, "approve_right"))
    return Rights(
        can_view=view,
        can_add=add,
        can_edit=edit,
        can_delete=delete,
        can_print=printing,
        can_pdf=pdf,
        can_excel=excel,
        can_approve=approve == "Y" if approve else edit,
    )


def _compute_map(user: User, unit: str) -> dict[int, Rights]:
    if unit not in user_unit_codes(user):  # step 1, superusers included
        return {}
    if user.is_superuser_any:  # step 2
        return dict.fromkeys(menu_index().nodes, SUPERUSER)
    roles: dict[int, RoleRight] = {}
    if user.role_id is not None:
        role_rows = RoleRight.objects.filter(role_id=user.role_id, profcen_cd=unit).order_by("id")
        for row in role_rows:
            roles.setdefault(row.menu_id, row)  # one row per (role, menu, unit); a duplicate is ignored
        flags = {f.right_id: f for f in RightFlags.objects.filter(right_id__in=role_rows.values("id"))}
    else:
        flags = {}
    own = {row.menu_id: row for row in UserRight.objects.filter(user_id=user.id, profcen_cd=unit).order_by("id")}
    result = {}
    for menu_id in roles.keys() | own.keys():
        role = roles.get(menu_id)
        result[menu_id] = combine(role, flags.get(role.id) if role else None, own.get(menu_id))
    return result


def rights_map(user: User, unit: str) -> dict[int, Rights]:
    """Effective rights of `user` on every menu in `unit`; menus not in the map have none."""
    unit = (unit or "").strip()
    key = f"rights:map:{rights_epoch()}:{user.pk}:{unit}"
    result = cache.get(key)
    if result is None:
        result = _compute_map(user, unit)
        cache.set(key, result, CACHE_SECONDS)
    return result


def crud_for(user: User, menu_id: int, unit: str) -> Rights:
    """Section 4.5 for one menu."""
    return rights_map(user, unit).get(int(menu_id), NOTHING)


def form_rights(user: User, unit: str, module: str, form_name: str) -> Rights:
    """The rights on a form: any of its menu rows in the unit that gives a flag gives it."""
    granted = NOTHING
    rights = rights_map(user, unit)
    for menu_id in menu_index().form_menus(module, form_name):
        granted = granted | rights.get(menu_id, NOTHING)
    return granted


def can_reach_module(user: User, unit: str, module: str) -> bool:
    """Any View right in the module (the module gate and the hub tiles, 4.5 / 4.6). View on the root row alone
    does not count: 6.4 takes MIS away by removing View on the MIS screen while the role keeps View on the root."""
    rights = rights_map(user, unit)
    return any(rights.get(menu_id, NOTHING).can_view for menu_id in menu_index().module_menus(module))
