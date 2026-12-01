"""House rule 1: no new tables, no schema changes; every model managed = False."""

import pytest
from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError

OUR_APPS = {"core", "users", "authentication", "adminconsole", "materials", "sales", "mis"}


def test_every_model_of_our_apps_is_unmanaged():
    managed = [m._meta.label for m in apps.get_models() if m._meta.app_label in OUR_APPS and m._meta.managed]
    assert managed == []


def test_migrations_are_switched_off_for_every_app_that_has_tables():
    for label in OUR_APPS | {"auth", "contenttypes", "token_blacklist"}:
        assert settings.MIGRATION_MODULES.get(label, "missing") is None, label


@pytest.mark.parametrize("command", ["migrate", "makemigrations"])
def test_schema_commands_refuse_to_run(command):
    with pytest.raises(CommandError, match="house rule 1"):
        call_command(command)


def test_no_secrets_in_settings_source():
    source = (settings.BASE_DIR / "erp_project" / "settings.py").read_text(encoding="utf-8")
    assert "DB_PASSWORD=" not in source
    assert settings.DATABASES["default"]["PASSWORD"] not in source
