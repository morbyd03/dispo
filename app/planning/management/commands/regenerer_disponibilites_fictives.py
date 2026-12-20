"""Prépare une copie de recette en préservant les comptes et les référentiels."""

import json
import sqlite3
from calendar import monthrange
from collections import Counter
from contextlib import closing
from datetime import date
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.utils import timezone

from ...migrations._declencheurs_disponibilites_0035 import NOMS, lire_declencheurs
from ...migrations import _protection_ind_0036 as protection_ind
from ...models import ConfirmationHabilitations, Disponibilite, EpoqueDisponibilites, RecuDisponibilite
from ...recette.isolation import BASE, dossier_neuf, exiger_recette_isolee, utiliser_base_isolee
from ...recette.jeu_disponibilites import Parametres, famille, fenetres, programme, verifier_base


def mois_relatif(jour, decalage):
    annee, mois = divmod(jour.year * 12 + jour.month - 1 + decalage, 12)
    return date(annee, mois + 1, min(jour.day, monthrange(annee, mois + 1)[1]))


def verifier_source(chemin):
    configuree = Path(connection.settings_dict["NAME"]).expanduser()
    if not chemin.is_file() or chemin == configuree.resolve() or (
        configuree.is_file() and chemin.samefile(configuree)
    ):
        raise CommandError("Fournissez un fichier de sauvegarde distinct de la base configurée.")
    if any(Path(f"{chemin}{suffixe}").exists() for suffixe in ("-wal", "-shm", "-journal")):
        raise CommandError("Fournissez une sauvegarde SQLite autonome, sans fichier journal annexe.")


# Migrations postérieures au statut système IND sans effet sur les tables régénérées.
MIGRATIONS_AVEC_IND = (
    "0036_statut_systeme_ind", "0037_longueur_code_statut_disponibilite",
    "0038_affichage_matrices", "0039_preference_calendrier_mobile",
    "0040_demandes_par_element",
)


def inventaire(db):
    migration = db.execute(
        "SELECT name FROM django_migrations WHERE app = 'planning' ORDER BY name DESC LIMIT 1",
    ).fetchone()
    ancienne = migration == ("0035_ecritures_disponibilites",)
    if not ancienne and migration not in {(nom,) for nom in MIGRATIONS_AVEC_IND}:
        raise CommandError("La sauvegarde doit être à la migration planning 0035, 0036, 0037, 0038, 0039 ou 0040.")
    if not ancienne:
        noms = {nom for nom, in db.execute(
            "SELECT name FROM sqlite_schema WHERE type = 'trigger' AND tbl_name = ?",
            (protection_ind.TABLE,),
        )}
        ind = db.execute(
            """SELECT 1 FROM planning_statutdisponibilite WHERE code = 'IND' AND libelle = 'Indisponible'
               AND actif = 1 AND mobilisable = 0""",
        ).fetchone()
        if not ind or not set(protection_ind.NOMS) <= noms:
            raise CommandError("La sauvegarde ne contient pas le statut système IND protégé.")
    profils = db.execute(
        """SELECT p.id, u.is_active FROM planning_profilagent p
           JOIN auth_user u ON u.id = p.utilisateur_id
           WHERE NOT u.is_staff AND NOT u.is_superuser
           ORDER BY u.is_active DESC, p.id""",
    ).fetchall()
    if not profils or not profils[0][1]:
        raise CommandError("La sauvegarde doit contenir au moins un profil opérationnel actif.")
    statuts = {"mobilisable": []}
    ordre = "priorite IS NULL, priorite, code, id"
    if not ancienne:
        ordre = "(code = 'IND') DESC, " + ordre
    for pk, mobilisable in db.execute(
        f"SELECT id, mobilisable FROM planning_statutdisponibilite WHERE actif ORDER BY {ordre}",
    ):
        if mobilisable:
            statuts["mobilisable"].append(pk)
        else:
            statuts.setdefault("non_mobilisable", pk)
    if not statuts["mobilisable"] or "non_mobilisable" not in statuts:
        raise CommandError("Il faut un statut actif mobilisable et un statut actif non mobilisable.")
    anciennes = db.execute("SELECT COUNT(*) FROM planning_disponibilite").fetchone()[0]
    return profils, statuts, anciennes


def choisir_statut(statuts, statut, profil, debut):
    if statut != "mobilisable":
        return statuts[statut]
    choix = statuts["mobilisable"]
    cle = f"{profil}:{debut.date().isoformat()}"
    indice = int(sha256(cle.encode()).hexdigest(), 16)
    return choix[indice % len(choix)]


def compter_jeu(profils, parametres, calendrier, statuts):
    digest = sha256()
    volumes, familles = Counter(), Counter()
    for numero, (pk, _) in enumerate(profils, 1):
        familles[famille(numero, parametres.agents)] += 1
        for debut, fin, statut, motif in programme(numero, parametres, calendrier, archives=False):
            volumes["creneaux"] += 1
            volumes[motif] += 1
            digest.update(f"{pk},{debut.isoformat()},{fin.isoformat()},{choisir_statut(statuts, statut, pk, debut)}\n".encode())
    return {
        "volumes": dict(volumes), "familles": dict(familles), "empreinte_disponibilites": digest.hexdigest(),
        "jours_atypiques": {
            j.isoformat(): f.duree.total_seconds() / 3600 for j, f in calendrier.items()
            if f.duree.total_seconds() != 86400
        },
    }


@transaction.atomic
def remplacer(profils, parametres, calendrier, statuts):
    if lire_declencheurs(connection) != set(NOMS):
        raise CommandError("La copie ne contient pas les déclencheurs d’intégrité des disponibilités.")
    verifier_base()
    Disponibilite.objects.all().delete()
    recus, _ = RecuDisponibilite.objects.all().delete()
    EpoqueDisponibilites.objects.update_or_create(pk=1, defaults={"version": uuid4()})
    confirmations, _ = ConfirmationHabilitations.objects.filter(operation__type="statut").delete()
    with patch("django.utils.timezone.now", return_value=calendrier[parametres.reference].debut):
        for numero, (pk, _) in enumerate(profils, 1):
            Disponibilite.objects.bulk_create([
                Disponibilite(profil_id=pk, statut_id=choisir_statut(statuts, statut, pk, debut), debut=debut, fin=fin)
                for debut, fin, statut, _ in programme(numero, parametres, calendrier, archives=False)
            ], batch_size=500)
    verifier_base()
    return {"recus_invalides": recus, "confirmations_statut_invalidees": confirmations}


class Command(BaseCommand):
    help = "Remplace les disponibilités uniquement dans une nouvelle copie de sauvegarde de recette."
    requires_system_checks = []

    def add_arguments(self, parser):
        parser.add_argument("--source", required=True, help="Fichier SQLite autonome issu d’une sauvegarde fictive.")
        parser.add_argument("--graine", type=int, default=502026)
        parser.add_argument("--reference", type=date.fromisoformat)
        parser.add_argument("--debut", type=date.fromisoformat)
        parser.add_argument("--fin", type=date.fromisoformat, help="Date civile exclue.")
        parser.add_argument("--fuseau", default=settings.TIME_ZONE)
        parser.add_argument("--remplacer-disponibilites", action="store_true")
        mode = parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--dossier", help="Dossier neuf à créer, dont le parent existe.")
        mode.add_argument("--apercu", action="store_true")

    def handle(self, **options):
        exiger_recette_isolee()
        if options["dossier"] and not options["remplacer_disponibilites"]:
            raise CommandError("Confirmez le remplacement dans la copie avec --remplacer-disponibilites.")
        chemin = Path(options["source"]).expanduser().resolve()
        verifier_source(chemin)
        try:
            fuseau = ZoneInfo(options["fuseau"])
            reference = options["reference"] or timezone.localdate(timezone=fuseau)
            debut = options["debut"] or mois_relatif(reference, -6)
            fin = options["fin"] or mois_relatif(reference, 12)
            if not debut <= reference < fin or (fin - debut).days > 2000:
                raise CommandError("La période doit contenir la référence et compter au plus 2 000 jours.")
            with closing(sqlite3.connect(f"{chemin.as_uri()}?mode=ro&immutable=1", uri=True)) as source:
                profils, statuts, anciennes = inventaire(source)
                parametres = Parametres(len(profils), options["graine"], reference, debut, fin, fuseau)
                calendrier = fenetres(parametres)
                rapport = {
                    "parametres": parametres.dictionnaire(), "anciennes_disponibilites": anciennes,
                    "profils_actifs": sum(actif for _, actif in profils),
                    **compter_jeu(profils, parametres, calendrier, statuts),
                }
                if options["dossier"]:
                    dossier = dossier_neuf(options["dossier"])
                    cible = dossier / BASE
                    with closing(sqlite3.connect(cible)) as destination:
                        source.backup(destination)
                    verifier_source(chemin)
                    with utiliser_base_isolee(cible):
                        rapport.update(remplacer(profils, parametres, calendrier, statuts))
                    (dossier / "jeu-c0.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=2) + "\n")
        except (sqlite3.Error, OSError, OverflowError, ValueError, ZoneInfoNotFoundError) as erreur:
            raise CommandError("Sauvegarde ou paramètres invalides. Utilisez une sauvegarde SQLite autonome et une période civile valide.") from erreur
        self.stdout.write(json.dumps(rapport, ensure_ascii=False, indent=2))
