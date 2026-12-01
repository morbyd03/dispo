from django.core.management.base import BaseCommand, CommandError
from django.db import OperationalError
from django.utils import timezone

from ...models import ConfirmationHabilitations

from ...services.imports_temporaires import (
    purger_imports_temporaires,
)


from ...services.qualifications_collectives import purger_previsualisations_qualifications
from ...limitations_securite import purger_compteurs_securite
from ...services.fonctions_collectives import purger_previsualisations_fonctions


class Command(BaseCommand):
    help = (
        "Supprime les imports temporaires expires, "
        "revoques ou devenus non autorises, et les previsualisations "
        "de qualifications expirees. Purge les compteurs de sécurité."
    )

    def handle(self, *args, **options):
        try:
            nombre = purger_imports_temporaires()
            qualifications = purger_previsualisations_qualifications()
            fonctions = purger_previsualisations_fonctions()
            habilitations = ConfirmationHabilitations.objects.filter(expire_le__lte=timezone.now()).delete()[0]
            compteurs = purger_compteurs_securite()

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
        self.stdout.write(self.style.SUCCESS(f"Prévisualisations de fonctions supprimées : {fonctions}"))
        self.stdout.write(self.style.SUCCESS(f"Confirmations d’habilitations supprimées : {habilitations}"))
        self.stdout.write(self.style.SUCCESS(f"Compteurs de sécurité supprimés : {compteurs}"))
