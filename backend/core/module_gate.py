"""Wall 1 of section 4.5: the module gate. A request under /api/<module>/, where <module> is a level-0 key of
Menu_Master, needs a View right somewhere in that module in the session unit; else 403 module_denied.

The gate decides only for a valid, live, complete session token. Anything else passes through, and the view's
own authentication answers 401 / 400 as usual. GET requests to settings.MODULE_GATE_OPEN_PATHS (the shared master
pickers) are readable from any module.
"""

import re

from django.conf import settings
from django.http import JsonResponse
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed, InvalidToken

from authentication.services.sessions import is_revoked
from users import rights

from . import scoping
from .envelope import error_body
from .errors import ERPError

_MODULE_PATH = re.compile(r"^/api/([^/]+)(/|$)")

# Our own API prefixes. They are not Menu_Master modules, so the gate never opens the menu index for them.
_NOT_A_MODULE = frozenset({"auth", "users", "health", "core"})


class ModuleGateMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.jwt = JWTAuthentication()

    def __call__(self, request):
        match = _MODULE_PATH.match(request.path)
        module = match.group(1).lower() if match else ""
        if match and module not in _NOT_A_MODULE and not self._open(request):
            header = self.jwt.get_header(request)
            raw = self.jwt.get_raw_token(header) if header else None
            if raw is not None and module in rights.menu_index().roots and not self._allowed(raw, module):
                return JsonResponse(
                    error_body("module_denied", "You do not have access to this module.", {"module": module}),
                    status=403,
                )
        return self.get_response(request)

    @staticmethod
    def _open(request) -> bool:
        if request.method not in ("GET", "HEAD"):
            return False
        return any(re.match(pattern, request.path) for pattern in settings.MODULE_GATE_OPEN_PATHS)

    def _allowed(self, raw: bytes, module: str) -> bool:
        try:
            token = self.jwt.get_validated_token(raw)
            user = self.jwt.get_user(token)
            context = scoping.context_from_claims(token)
        except (InvalidToken, AuthenticationFailed, ERPError):
            return True
        if not context.sid or is_revoked(context.sid):
            return True
        return rights.can_reach_module(user, context.profcen_cd, module)
