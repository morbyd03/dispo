from django.core.management.base import BaseCommand, CommandError
from django.db import OperationalError

from ...services.imports_temporaires import (
    purger_imports_temporaires,
)


from ...services.qualifications_collectives import purger_previsualisations_qualifications


class Command(BaseCommand):
    help = (
        "Supprime les imports temporaires expires, "
        "revoques ou devenus non autorises, et les previsualisations "
        "de qualifications expirees."
    )

    def handle(self, *args, **options):
        try:
            nombre = purger_imports_temporaires()
            qualifications = purger_previsualisations_qualifications()

        except OperationalError as erreur:
            raise CommandError(
                "Impossible de terminer la purge des brouillons."
            ) from erreur

        self.stdout.write(
            self.style.SUCCESS(
                f"Imports temporaires supprimes : {nombre}"
            )
        )
        self.stdout.write(
            self.style.SUCCESS(f"Previsualisations de qualifications supprimees : {qualifications}")
        )
