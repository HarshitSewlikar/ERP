from django.core.management.base import CommandError
from django.core.management.commands.migrate import Command as DjangoMigrate


class Command(DjangoMigrate):
    help = "Disabled: the schema of erp_training_demo is owned by DBA scripts (house rule 1)."

    def handle(self, *args, **options):
        raise CommandError(
            "migrate is disabled. Every table already exists and no migration may create or alter one "
            "(house rule 1). Django's own migrations are already recorded in django_migrations."
        )
