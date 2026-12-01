"""drf-spectacular: the session-aware authentication publishes the same bearer scheme as simplejwt's."""

from drf_spectacular.contrib.rest_framework_simplejwt import SimpleJWTScheme


class SessionJWTScheme(SimpleJWTScheme):
    target_class = "authentication.backends.SessionJWTAuthentication"
