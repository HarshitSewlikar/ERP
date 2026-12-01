"""The token pair of section 4.4.

Access (1 hour, memory only in the SPA) and refresh (7 days, HttpOnly cookie, rotated) carry:
user_id, user_name, role_name, profcen_cd, financial_year ("04/2026-03/2027"), is_superuser,
is_superuser_role, sid, and iss/aud (added by the token backend from settings).
"""

from dataclasses import dataclass
from datetime import UTC, datetime

from django.utils import timezone
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from core.fy import FinancialYear
from users.models import User

SESSION_CLAIMS = (
    "user_name",
    "role_name",
    "profcen_cd",
    "financial_year",
    "is_superuser",
    "is_superuser_role",
    "sid",
)


@dataclass(frozen=True)
class TokenPair:
    access: str
    refresh: str


class SessionRefreshToken(RefreshToken):
    @classmethod
    def for_session(cls, user: User, *, profcen_cd: str, fy: FinancialYear, sid: str) -> "SessionRefreshToken":
        """A refresh token with the session claims set before it is recorded as outstanding."""
        token = cls()
        token[api_settings.USER_ID_CLAIM] = getattr(user, api_settings.USER_ID_FIELD)
        token["user_name"] = user.user_name
        token["role_name"] = user.role.role_name if user.role else (user.role_name or "")
        token["profcen_cd"] = profcen_cd
        token["financial_year"] = fy.claim
        token["is_superuser"] = bool(user.is_superuser)
        token["is_superuser_role"] = bool(user.role and user.role.is_superuser_role)
        token["sid"] = sid
        OutstandingToken.objects.create(
            user=user,
            jti=token[api_settings.JTI_CLAIM],
            token=str(token),
            created_at=timezone.now(),
            expires_at=datetime.fromtimestamp(token["exp"], tz=UTC),
        )
        return token


def issue_pair(user: User, *, profcen_cd: str, fy: FinancialYear, sid: str) -> TokenPair:
    refresh = SessionRefreshToken.for_session(user, profcen_cd=profcen_cd, fy=fy, sid=sid)
    return TokenPair(access=str(refresh.access_token), refresh=str(refresh))
