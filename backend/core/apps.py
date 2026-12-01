from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = "core"
    verbose_name = "Core: scoping, permissions, envelope, numbering, audit, flags"

    def ready(self):
        from django.core.signals import request_finished

        from .middleware import clear_request_id

        request_finished.connect(clear_request_id, dispatch_uid="core.clear_request_id")
