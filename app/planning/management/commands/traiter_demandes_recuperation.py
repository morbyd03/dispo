import fcntl
import os
import signal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import OperationalError

from ...recuperation_compte import traiter_demandes_recuperation


def chemin_verrou():
    base = Path(settings.DATABASES["default"]["NAME"]).resolve()
    return base.with_name(f"{base.name}.recuperation.lock")


class Command(BaseCommand):
    help = "Traite un lot de demandes de récupération de mot de passe en attente."
    arret_demande = False

    def run_from_argv(self, argv):
        precedent = signal.signal(signal.SIGTERM, self.demander_arret)
        try:
            super().run_from_argv(argv)
        finally:
            signal.signal(signal.SIGTERM, precedent)

    def demander_arret(self, numero, cadre):
        self.arret_demande = True

    def handle(self, *args, **options):
        try:
            # L’inode reste en place pour tous les processus utilisant cette base.
            descripteur = os.open(chemin_verrou(), os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
            with os.fdopen(descripteur, "rb") as verrou:
                try:
                    fcntl.flock(verrou, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    return
                traiter_demandes_recuperation(arret_demande=lambda: self.arret_demande)
        except (OSError, OperationalError):
            if not self.arret_demande:
                raise CommandError("Impossible de traiter la file de récupération.") from None
