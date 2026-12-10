"""Fabrique une base de démonstration autonome pour la mission 05."""

import json
from datetime import date
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError

from ...recette.isolation import BASE, MANIFESTE, dossier_neuf, exiger_recette_isolee, sha256_fichier, utiliser_base_isolee
from ...recette.jeu_disponibilites import (
    FORMAT_JEU, Parametres, caracteristiques, empreinte_jeu, fenetres, peupler, verifier_base,
)


class Command(BaseCommand):
    help = "Génère un jeu fictif B4 dans un dossier neuf, avec sa propre base SQLite."
    requires_system_checks = []

    def add_arguments(self, parser):
        parser.add_argument("--agents", type=int, default=15)
        parser.add_argument("--graine", type=int, default=502026)
        parser.add_argument("--debut", type=date.fromisoformat, default=date(2024, 1, 1))
        parser.add_argument("--fin", type=date.fromisoformat, default=date(2027, 7, 1), help="Date civile exclue.")
        parser.add_argument("--reference", type=date.fromisoformat, default=date(2025, 1, 1))
        parser.add_argument("--fuseau", default="Europe/Paris")
        mode = parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--dossier", help="Dossier neuf à créer. Son parent doit exister.")
        mode.add_argument("--apercu", action="store_true", help="Affiche le volume prévu sans créer de fichier.")

    def handle(self, **options):
        exiger_recette_isolee()
        try:
            fuseau = ZoneInfo(options["fuseau"])
        except (ValueError, ZoneInfoNotFoundError) as erreur:
            raise CommandError("Indiquez un fuseau IANA connu.") from erreur
        parametres = Parametres(
            options["agents"], options["graine"], options["reference"], options["debut"], options["fin"], fuseau,
        )
        if not 3 <= parametres.agents <= 200:
            raise CommandError("Choisissez entre 3 et 200 agents pour ce générateur de recette.")
        if not parametres.debut <= parametres.reference < parametres.fin:
            raise CommandError("La période doit contenir la référence, avec une date de fin exclue.")
        if (parametres.fin - parametres.debut).days > 2000:
            raise CommandError("Le générateur est limité à 2 000 jours civils.")
        try:
            calendrier = fenetres(parametres)
        except (OverflowError, ValueError) as erreur:
            raise CommandError(f"Période civile non prise en charge : {erreur}") from erreur
        manifeste = {
            "format_b4": FORMAT_JEU, "parametres": parametres.dictionnaire(),
            **caracteristiques(parametres, calendrier),
        }
        if not options["apercu"]:
            dossier = dossier_neuf(options["dossier"])
            with utiliser_base_isolee(dossier / BASE):
                call_command("migrate", interactive=False, verbosity=0)
                manifeste.update(peupler(parametres, calendrier))
                verifier_base()
                manifeste["empreinte_logique"] = empreinte_jeu()
            manifeste["sha256_base"] = sha256_fichier(dossier / BASE)
            manifeste["octets_base"] = (dossier / BASE).stat().st_size
            (dossier / MANIFESTE).write_text(json.dumps(manifeste, indent=2, ensure_ascii=False) + "\n")
        self.stdout.write(json.dumps(manifeste, indent=2, ensure_ascii=False))
