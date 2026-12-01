"""The two cookies of section 4.4.

erp_refresh  the refresh JWT; HttpOnly, SameSite=Strict, Path=/api/auth/
erp_csrf     a random value the SPA reads and sends back as X-CSRF-Token (double submit); SameSite=Strict, Path=/
"""

import secrets

from django.conf import settings
from rest_framework_simplejwt.settings import api_settings


def _max_age() -> int:
    return int(api_settings.REFRESH_TOKEN_LIFETIME.total_seconds())


def set_session_cookies(response, refresh: str) -> None:
    response.set_cookie(
        settings.REFRESH_COOKIE_NAME,
        refresh,
        max_age=_max_age(),
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="Strict",
        path=settings.REFRESH_COOKIE_PATH,
    )
    response.set_cookie(
        settings.CSRF_COOKIE_NAME_ERP,
        secrets.token_urlsafe(32),
        max_age=_max_age(),
        httponly=False,
        secure=settings.COOKIE_SECURE,
        samesite="Strict",
        path="/",
    )


def clear_session_cookies(response) -> None:
    response.delete_cookie(settings.REFRESH_COOKIE_NAME, path=settings.REFRESH_COOKIE_PATH, samesite="Strict")
    response.delete_cookie(settings.CSRF_COOKIE_NAME_ERP, path="/", samesite="Strict")
