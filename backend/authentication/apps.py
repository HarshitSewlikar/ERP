from django.apps import AppConfig


class AuthenticationConfig(AppConfig):
    name = "authentication"
    verbose_name = "Sign-in, tokens and sessions"

    def ready(self):
        from . import schema  # noqa: F401 - registers the OpenAPI extension
