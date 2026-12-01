"""Wall 2 of section 4.5: the form check. The endpoint's module_code + form_name name its menu rows; the HTTP
method (or action_flags for a custom action) names the right; 403 when the session unit's rights lack it.
"""

import logging

from rest_framework.permissions import BasePermission

from users import rights

from . import scoping
from .errors import Forbidden

log = logging.getLogger(__name__)

METHOD_FLAGS = {
    "GET": "can_view",
    "HEAD": "can_view",
    "OPTIONS": "can_view",
    "POST": "can_add",
    "PUT": "can_edit",
    "PATCH": "can_edit",
    "DELETE": "can_delete",
}
FLAG_LABELS = {
    "can_view": "View",
    "can_add": "Add",
    "can_edit": "Edit",
    "can_delete": "Delete",
    "can_print": "Print",
    "can_pdf": "PDF",
    "can_excel": "Excel",
    "can_approve": "Approve",
}


class HasMenuCRUDPermission(BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        module = getattr(view, "module_code", "") or ""
        form = getattr(view, "form_name", "") or ""
        index = rights.menu_index()
        menu_ids = index.form_menus(module, form) if module and form else ()
        if not menu_ids:
            log.error("No Menu_Master row for module=%r form_name=%r on %s", module, form, type(view).__name__)
            raise Forbidden("This screen is not set up in the menu.", code="menu_not_configured")
        if not any(index.nodes[menu_id].check_right for menu_id in menu_ids):
            return True  # CheckRight off on every row: open to every signed-in user (4.5)

        flag = (getattr(view, "action_flags", None) or {}).get(getattr(view, "action", None))
        flag = flag or METHOD_FLAGS.get(request.method)
        if flag not in rights.FLAGS:
            log.error("Unknown right %r for %s %s", flag, request.method, type(view).__name__)
            raise Forbidden()
        granted = rights.form_rights(request.user, scoping.session_profcen(request), module, form)
        if not granted.has(flag):
            screen = index.nodes[menu_ids[0]].menu_name
            raise Forbidden(
                f"You do not have the {FLAG_LABELS[flag]} right on {screen}.",
                details={"right": flag, "module": module, "form_name": form},
            )
        return True
