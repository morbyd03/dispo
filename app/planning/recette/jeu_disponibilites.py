"""Construction d'un jeu initial dans une base de recette neuve."""

import json
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta
from hashlib import sha256
from random import Random
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.db import connection, transaction

from ..models import (
    CategorieQualification, Competence, CompetenceAgent, Disponibilite,
    FonctionAgent, Grade, ProfilAgent, StatutDisponibilite,
)
from ..services.temps_disponibilites import intervalle_jour


JOUR = timedelta(days=1)
FORMAT_JEU = 1


@dataclass(frozen=True)
class Parametres:
    agents: int
    graine: int
    reference: date
    debut: date
    fin: date
    fuseau: ZoneInfo

    def dictionnaire(self):
        return {
            "agents": self.agents, "graine": self.graine,
            "reference": self.reference.isoformat(), "debut": self.debut.isoformat(),
            "fin": self.fin.isoformat(), "fuseau": self.fuseau.key,
        }


def jours(debut, fin):
    return [debut + i * JOUR for i in range((fin - debut).days)]


def fenetres(parametres):
    dates = jours(parametres.debut, parametres.fin)
    # Inclure la frontière de fin pour les motifs continus.
    return {jour: intervalle_jour(jour, parametres.fuseau) for jour in dates}


def famille(numero, total):
    if numero == 1:
        return "pilote"
    if numero == total or numero % 10 == 0:
        return "sans_declaration"
    return "peu_disponible" if numero % 3 == 0 else "tres_disponible"


def est_actif(numero, total):
    return numero != total - 1 and numero % 17 != 0


def programme(numero, parametres, calendrier, *, archives=True):
    """Produit des instants semi-ouverts et des rôles de statut."""
    profil = famille(numero, parametres.agents)
    if profil == "sans_declaration":
        return
    hasard = Random(f"{parametres.graine}:{numero}")
    reprise = None
    for jour, fenetre in calendrier.items():
        debut, fin = fenetre.debut, fenetre.fin
        if archives and numero == 2 and jour == parametres.debut and fenetre.duree != JOUR:
            yield debut, fin, "archive", "archive"
            continue
        if reprise is not None and debut < reprise:
            continue
        decalage = (jour - parametres.reference).days
        motif = hasard.randrange(14)
        if profil == "pilote" and decalage == 2 and fenetre.duree >= timedelta(hours=18):
            motif = 5
        elif profil == "pilote" and decalage in (1, 4):
            motif = 0
        elif profil == "pilote" and fenetre.duree != JOUR:
            motif = 4
        elif profil == "pilote" and decalage in (9, 11, 701):
            motif = 3
        elif profil == "pilote" and jour == parametres.debut:
            motif = 6
        elif profil == "peu_disponible" and motif >= 4:
            motif = 0
        if motif < 3:
            continue
        if motif == 4:
            yield debut, fin, "mobilisable", "journee_complete"
            continue

        def a(minute):
            return debut + timedelta(minutes=minute)

        suivant = calendrier.get(jour + JOUR)
        surlendemain = calendrier.get(jour + 2 * JOUR)
        # Le pilote n'a pas de créneau interjour. Les copies de référence
        # isolent les coûts de copie des cas d'ajustement à un saut horaire.
        if profil != "pilote" and motif == 9 and suivant:
            fin_nuit = min(suivant.debut + timedelta(hours=6), suivant.fin)
            yield max(debut, fin - timedelta(hours=3)), fin_nuit, "mobilisable", "nocturne"
            reprise = fin_nuit
        elif profil != "pilote" and motif == 10 and surlendemain:
            fin_longue = min(surlendemain.debut + timedelta(hours=10), surlendemain.fin)
            yield debut, fin_longue, "mobilisable", "multijour"
            reprise = fin_longue
        else:
            plages = {
                3: ((8 * 60, 8 * 60 + 5, "mobilisable", "court"),),
                5: ((480, 600, "mobilisable", "contigu_identique"),
                    (600, 720, "mobilisable", "contigu_identique"),
                    (780, 960, "non_mobilisable", "partiel")),
                6: ((510, 750, "archive", "archive") if archives else (510, 750, "non_mobilisable", "partiel"),),
                7: ((480, 720, "non_mobilisable", "contigu_different"),
                    (720, 990, "mobilisable", "contigu_different")),
            }
            for d, f, statut, type_plage in plages.get(motif, ((540, 1020, "mobilisable", "partiel"),)):
                if a(f) <= fin:
                    yield a(d), a(f), statut, type_plage


def caracteristiques(parametres, calendrier):
    volumes = Counter()
    profils = Counter()
    debut_reference = calendrier[parametres.reference].debut
    for numero in range(1, parametres.agents + 1):
        profils[famille(numero, parametres.agents)] += 1
        profils["actifs" if est_actif(numero, parametres.agents) else "desactives"] += 1
        for debut, fin, statut, type_plage in programme(numero, parametres, calendrier):
            volumes["creneaux"] += 1
            volumes[type_plage] += 1
            volumes["avant_reference" if fin <= debut_reference else "avec_futur"] += 1
    return {
        "profils": dict(profils), "volumes": dict(volumes),
        "jours_civils": len(calendrier),
        "jours_atypiques": {
            j.isoformat(): f.duree.total_seconds() / 3600 for j, f in calendrier.items() if f.duree != JOUR
        },
    }


@transaction.atomic
def peupler(parametres, calendrier):
    mobilisable = StatutDisponibilite.objects.filter(actif=True, mobilisable=True).first()
    non_mobilisables = StatutDisponibilite.objects.filter(actif=True, mobilisable=False)
    non_mobilisable = non_mobilisables.exclude(code=StatutDisponibilite.CODE_IND).first() or non_mobilisables.first()
    if not mobilisable or not non_mobilisable:
        raise ValueError("Il faut un statut actif mobilisable et un statut actif non mobilisable.")
    archive = StatutDisponibilite.objects.create(
        code="B4-ARCHIVE", libelle="Déclaration fictive archivée", couleur="#65558f",
        mobilisable=mobilisable.mobilisable,
    )
    statuts = {"mobilisable": mobilisable, "non_mobilisable": non_mobilisable, "archive": archive}
    grades = [Grade.objects.create(code=f"B4G{i}", nom=f"Grade fictif {i}", ordre=i) for i in range(1, 4)]
    fonctions = [FonctionAgent.objects.create(nom=f"Fonction fictive {i}") for i in range(1, 5)]
    categories = [CategorieQualification.objects.create(nom=f"Famille fictive {i}") for i in range(1, 4)]
    qualifications = [
        Competence.objects.create(code=f"b4-q{i}", nom=f"Qualification fictive {i}", categorie=categories[i % 3])
        for i in range(1, 9)
    ]
    utilisateur = get_user_model()
    hasard = Random(parametres.graine)
    reference = calendrier[parametres.reference].debut
    with patch("django.utils.timezone.now", return_value=reference):
        for numero in range(1, parametres.agents + 1):
            identite = f"b4-agent-{numero:04d}"
            profil = ProfilAgent.objects.create(
                utilisateur=utilisateur.objects.create_user(
                    username=identite, first_name="Profil fictif", last_name=f"B4-{numero:04d}",
                    email=f"{identite}@example.test", is_active=est_actif(numero, parametres.agents),
                ),
                grade=hasard.choice(grades) if numero % 4 else None,
            )
            profil.fonctions.set(hasard.sample(fonctions, numero % 4))
            CompetenceAgent.objects.bulk_create([
                CompetenceAgent(
                    profil=profil, competence=qualification, date_validation=parametres.reference - 120 * JOUR,
                    date_expiration=parametres.reference + (15 if i % 2 else -15) * JOUR if i % 3 else None,
                )
                for i, qualification in enumerate(hasard.sample(qualifications, numero % 6))
            ])
            Disponibilite.objects.bulk_create([
                Disponibilite(profil=profil, statut=statuts[statut], debut=debut, fin=fin)
                for debut, fin, statut, _ in programme(numero, parametres, calendrier)
            ], batch_size=500)
    # Les déclarations sont chargées avec un statut actif. La preuve
    # d'utilisation est produite par le déclencheur SQL avant l'archivage.
    archive.actif = False
    archive.save(update_fields=["actif"])
    return {
        "statuts": {cle: statut.code for cle, statut in statuts.items()},
        "referentiels_fictifs": {
            "grades": len(grades), "fonctions": len(fonctions), "familles": len(categories),
            "qualifications": len(qualifications),
            "attributions_fonctions": ProfilAgent.fonctions.through.objects.count(),
            "attributions_qualifications": CompetenceAgent.objects.count(),
        },
    }


def verifier_base():
    with connection.cursor() as curseur:
        assert_sqlite = [
            ("PRAGMA integrity_check", [("ok",)]),
            ("PRAGMA foreign_key_check", []),
            ("""SELECT 1 FROM (
                 SELECT debut, fin, MAX(fin) OVER (
                   PARTITION BY profil_id ORDER BY debut, id ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
                 ) AS fin_precedente FROM planning_disponibilite
               ) WHERE debut >= fin OR debut < fin_precedente LIMIT 1""", []),
        ]
        for sql, attendu in assert_sqlite:
            curseur.execute(sql)
            if curseur.fetchall() != attendu:
                raise ValueError(f"Échec du contrôle SQLite : {sql.splitlines()[0]}")


def empreinte_jeu():
    """Empreinte logique, sans les UUID et métadonnées des migrations."""
    ensembles = (
        ProfilAgent.objects.order_by("pk").values_list(
            "utilisateur__username", "utilisateur__first_name", "utilisateur__last_name",
            "utilisateur__email", "utilisateur__is_active", "grade__code",
        ),
        ProfilAgent.fonctions.through.objects.order_by("profilagent_id", "fonctionagent_id").values_list(
            "profilagent_id", "fonctionagent_id",
        ),
        CompetenceAgent.objects.order_by("profil_id", "competence_id").values_list(
            "profil_id", "competence__code", "date_validation", "date_expiration",
        ),
        StatutDisponibilite.objects.order_by("code").values_list(
            "code", "libelle", "couleur", "priorite", "mobilisable", "actif", "deja_utilise",
        ),
        Disponibilite.objects.order_by("profil_id", "debut").values_list("profil_id", "debut", "fin", "statut__code"),
    )
    empreinte = sha256()
    for ensemble in ensembles:
        empreinte.update(b"\n")
        for ligne in ensemble.iterator(chunk_size=2000):
            empreinte.update(json.dumps(ligne, default=str, ensure_ascii=False).encode())
            empreinte.update(b"\n")
    return empreinte.hexdigest()
