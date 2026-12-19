from django.core.management.base import BaseCommand, CommandError
from django.core.exceptions import ValidationError, PermissionDenied
from core.releases import run_due


class Command(BaseCommand):
    help = 'Activate a due, verified static website release.'

    def handle(self, *args, **options):
        try:
            if run_due():
                self.stdout.write('Scheduled release activated.')
        except (ValidationError, PermissionDenied, OSError) as exc:
            raise CommandError(f'Release blocked: {exc}') from exc
