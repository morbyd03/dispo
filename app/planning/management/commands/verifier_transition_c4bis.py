from django.core.management.base import BaseCommand, CommandError

from ...models import DemandeProfil


class Command(BaseCommand):
    help = "Vérifie si des demandes administratives bloquent la migration C4-bis."

    def handle(self, *args, **options):
        nombre = DemandeProfil.objects.filter(etat=DemandeProfil.Etat.ATTENTE).count()
        if nombre:
            raise CommandError(
                f"{nombre} demande(s) administrative(s) en attente. "
                "Traitez-les ou faites-les annuler dans C4 avant de migrer."
            )
        self.stdout.write("Aucune demande administrative en attente.")
