"""The hub and the sidebar (section 4.6 and 6.5). Tiles and menus come from Menu_Master plus the session unit's rights.

A node is shown when the user holds View on it, or it is an ancestor of such a node. Hidden nodes take their
subtree with them. Superusers see every node. With show_unavailable_menus off, a non-superuser does not see a
screen that has no route; the groups above a screen they can open stay.
"""

import re

from core.errors import NotFound

from . import rights
from .models import User
from .rights import MenuNode
from .services import feature_flags

_SLUG = re.compile(r"[^a-z0-9]+")


def module_slug(module: str) -> str:
    return _SLUG.sub("-", module.strip().lower()).strip("-")


def module_path(node: MenuNode) -> str:
    if node.route_path.startswith("/"):
        return node.route_path
    return f"/{module_slug(node.module)}"


def _tile(node: MenuNode) -> dict:
    return {"module": node.module, "name": node.menu_name, "route": module_path(node), "menu_id": node.menu_id}


def catalogue() -> list[dict]:
    """Every level-0 module, name and route only, in Sr_no order. Public (6.5)."""
    roots = sorted(rights.menu_index().roots.values(), key=lambda node: (node.sr_no, node.menu_id))
    return [_tile(node) for node in roots]


def my_modules(user: User, unit: str) -> list[dict]:
    """The level-0 modules this user can open in this unit (any View below the root; superuser: all)."""
    tiles = []
    for node in sorted(rights.menu_index().roots.values(), key=lambda n: (n.sr_no, n.menu_id)):
        if user.is_superuser_any or rights.can_reach_module(user, unit, node.module):
            tiles.append(_tile(node))
    return tiles


def _show_unrouted(user: User, unit: str) -> bool:
    """Superusers see every node. Everyone else sees a screen with no route only when the switch is on (4.6)."""
    return user.is_superuser_any or feature_flags(unit).get("show_unavailable_menus", False)


def _hidden(node: MenuNode, by_id: dict[int, MenuNode]) -> bool:
    seen: set[int] = set()
    current: MenuNode | None = node
    while current is not None and current.menu_id not in seen:
        if current.hidden:
            return True
        seen.add(current.menu_id)
        if not current.parent_id.isdigit():
            return False
        current = by_id.get(int(current.parent_id))
    return False


def _viewable(node: MenuNode, granted: dict[int, rights.Rights], show_unrouted: bool) -> bool:
    if node.level == 0:
        return False
    flags = granted.get(node.menu_id, rights.NOTHING)
    if not (flags.can_view or not node.check_right):
        return False
    return show_unrouted or node.level < 2 or bool(node.route_path)


def menu_tree(user: User, unit: str, module: str) -> dict:
    index = rights.menu_index()
    root = index.roots.get(module.strip().lower())
    if root is None:
        raise NotFound("There is no such module.")
    by_id = {node.menu_id: node for node in index.nodes.values() if node.module == root.module}
    granted = rights.rights_map(user, unit)
    show_unrouted = _show_unrouted(user, unit)

    visible: set[int] = set()
    for node in by_id.values():
        if _hidden(node, by_id) or not _viewable(node, granted, show_unrouted):
            continue
        visible.add(node.menu_id)
        parent_key = node.parent_id
        while parent_key.isdigit() and int(parent_key) != root.menu_id:
            parent = by_id.get(int(parent_key))
            if parent is None or _hidden(parent, by_id) or parent.menu_id in visible:
                break
            visible.add(parent.menu_id)
            parent_key = parent.parent_id

    def permissions(node: MenuNode) -> dict:
        flags = granted.get(node.menu_id, rights.NOTHING)
        if not node.check_right:
            flags = flags | rights.Rights(can_view=True)
        return flags.as_dict()

    def children(parent_id: int) -> list[dict]:
        rows = [node for node in by_id.values() if node.menu_id in visible and node.parent_id == str(parent_id)]
        rows.sort(key=lambda node: (node.sr_no, node.menu_id))
        return [
            {
                "menu_id": node.menu_id,
                "menu_name": node.menu_name,
                "route_path": node.route_path,
                "is_report": node.is_report,
                "form_name": node.form_key,
                "permissions": permissions(node),
                "children": children(node.menu_id),
            }
            for node in rows
        ]

    return {"module": root.module, "module_root_menu_id": root.menu_id, "menus": children(root.menu_id)}
