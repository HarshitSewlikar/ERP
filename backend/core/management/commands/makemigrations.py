from django.core.management.base import CommandError
from django.core.management.commands.makemigrations import Command as DjangoMakeMigrations


class Command(DjangoMakeMigrations):
    help = "Disabled: models map existing tables with managed = False (house rule 1)."

    def handle(self, *args, **options):
        raise CommandError("makemigrations is disabled: every model is managed = False (house rule 1).")
