"""Sign-in is rate-limited per IP and per account (section 4.4). Rates: settings.LOGIN_THROTTLE_RATES."""

from django.conf import settings
from rest_framework.throttling import SimpleRateThrottle


class _LoginThrottle(SimpleRateThrottle):
    def get_rate(self):
        return settings.LOGIN_THROTTLE_RATES[self.scope]


class LoginIPThrottle(_LoginThrottle):
    scope = "login_ip"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": self.get_ident(request)}


class TokenRefreshThrottle(LoginIPThrottle):
    scope = "token_refresh"


class PasswordChangeThrottle(_LoginThrottle):
    scope = "password_change"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": request.user.pk}


class LoginAccountThrottle(_LoginThrottle):
    scope = "login_account"

    def get_cache_key(self, request, view):
        data = request.data if isinstance(request.data, dict) else {}
        name = str(data.get("user_name") or "").strip().lower()
        if not name:
            return None
        return self.cache_format % {"scope": self.scope, "ident": name[:150]}
