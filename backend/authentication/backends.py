"""JWT authentication with the session rules of section 4.4 on top of simplejwt's checks.

For every signed-in request: the token's session must not have ended (logout refuses the old access token at
once), the token must carry a unit and a year (else 400), and the request must not name another unit (else 403).
A view that legitimately names a unit (switch-context) or must work for an incomplete token (logout) sets
`session_scope_exempt = True`.
"""

from rest_framework_simplejwt.authentication import JWTAuthentication

from core import scoping

from .services.sessions import SessionEnded, is_revoked


class SessionJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        result = super().authenticate(request)
        if result is None:
            return None
        user, token = result
        sid = str(token.get("sid") or "")
        if not sid or is_revoked(sid):
            raise SessionEnded()
        view = (getattr(request, "parser_context", None) or {}).get("view")
        if not getattr(view, "session_scope_exempt", False):
            context = scoping.context_from_claims(token)
            scoping.reject_other_unit(request, context.profcen_cd)
        return user, token
