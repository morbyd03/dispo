"""Mesure le moteur de disponibilités sur des copies de jeux B4."""

import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from ...recette.isolation import BASE, MANIFESTE, exiger_recette_isolee, sha256_fichier
from ...recette.jeu_disponibilites import FORMAT_JEU
from ...recette.mesures_disponibilites import mesurer_jeu


class Command(BaseCommand):
    help = "Mesure B1/B2/B3 sur des copies SQLite jetables d’un jeu B4."
    requires_system_checks = []

    def add_arguments(self, parser):
        parser.add_argument("--jeu", required=True, help="Dossier contenant la base intacte et son manifeste B4.")
        parser.add_argument("--repetitions", type=int, default=3)

    def handle(self, **options):
        exiger_recette_isolee()
        repetitions = options["repetitions"]
        if not 1 <= repetitions <= 20:
            raise CommandError("Choisissez entre 1 et 20 répétitions.")
        dossier = Path(options["jeu"]).expanduser()
        base = dossier / BASE
        try:
            manifeste = json.loads((dossier / MANIFESTE).read_text())
            if not isinstance(manifeste, dict) or manifeste.get("format_b4") != FORMAT_JEU:
                raise ValueError("Le manifeste doit provenir du générateur B4.")
            if sha256_fichier(base) != manifeste["sha256_base"]:
                raise ValueError("L’empreinte de la base doit correspondre au manifeste B4.")
        except (OSError, ValueError, KeyError) as erreur:
            raise CommandError(f"Jeu B4 illisible ou modifié : {erreur}") from erreur
        try:
            resultat = mesurer_jeu(base, manifeste, repetitions)
        except (RuntimeError, ValueError) as erreur:
            raise CommandError(str(erreur)) from erreur
        self.stdout.write(json.dumps(resultat, indent=2, ensure_ascii=False))
