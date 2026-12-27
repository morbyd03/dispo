"""Scénarios et instrumentation du moteur réel, uniquement pour la recette."""

import json
import sqlite3
import time
import tracemalloc
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from shutil import copyfile
from statistics import median
from tempfile import TemporaryDirectory
from threading import Event
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.core import signing
from django.core.exceptions import ValidationError
from django.db import connection, transaction
from django.utils import timezone

from ..models import Disponibilite, JournalAction, ProfilAgent, RecuDisponibilite, StatutDisponibilite
from ..services import ecritures_disponibilites as service
from ..services.temps_disponibilites import intervalle_jour
from .isolation import BASE, utiliser_base_isolee
from .jeu_disponibilites import JOUR, jours


def mesurer(action, *, avant_begin=None, memoire=False):
    """Compte les instructions Django et isole l'attente de BEGIN IMMEDIATE."""
    temps = {"sql": 0, "attente": 0., "journal_insert": 0., "journal_select": 0., "recu_insert": 0.}
    debut_transaction = fin_transaction = None

    def executer(execute, sql, params, many, context):
        nonlocal debut_transaction
        type_sql = sql.split(maxsplit=1)[0].upper()
        begin = type_sql == "BEGIN"
        if begin and avant_begin:
            avant_begin()
        debut = time.perf_counter()
        try:
            return execute(sql, params, many, context)
        finally:
            fin = time.perf_counter()
            temps["sql"] += 1
            if begin:
                temps["attente"] = fin - debut
                debut_transaction = fin
            for table, op, cle in (
                ("planning_journalaction", "INSERT", "journal_insert"),
                ("planning_journalaction", "SELECT", "journal_select"),
                ("planning_recudisponibilite", "INSERT", "recu_insert"),
            ):
                if type_sql == op and f'"{table}"' in sql:
                    temps[cle] += fin - debut

    commit = connection.commit

    def finir_transaction():
        nonlocal fin_transaction
        commit()
        fin_transaction = time.perf_counter()

    if memoire:
        tracemalloc.start()
    try:
        with connection.execute_wrapper(executer), patch.object(connection, "commit", finir_transaction):
            debut = time.perf_counter()
            resultat = action()
            fin = time.perf_counter()
        donnees = {
            "total_ms": (fin - debut) * 1000, "sql": temps.pop("sql"),
            **{cle + "_ms": valeur * 1000 for cle, valeur in temps.items()},
        }
        if fin_transaction is not None and debut_transaction is not None:
            donnees["transaction_ms"] = (fin_transaction - debut_transaction) * 1000
        if memoire:
            donnees["pic_python_octets"] = tracemalloc.get_traced_memory()[1]
        return resultat, donnees
    finally:
        if memoire:
            tracemalloc.stop()


def statistiques(mesures):
    return {
        cle: {
            "min": round(min(m[cle] for m in mesures), 3),
            "mediane": round(median(m[cle] for m in mesures), 3),
            "max": round(max(m[cle] for m in mesures), 3),
        }
        for cle in mesures[0]
    }


@contextmanager
def copie_jetable(base):
    with TemporaryDirectory(prefix="dispo-b4-mesure-") as dossier:
        cible = Path(dossier) / BASE
        copyfile(base, cible)
        with utiliser_base_isolee(cible):
            # La connexion et ses PRAGMA sont hors mesure, comme dans un
            # processus Django déjà démarré.
            connection.ensure_connection()
            yield


def declarer(jour, debut, fin, statut):
    return {"type": "declarer", "debut": [jour.isoformat(), debut], "fin": [jour.isoformat(), fin], "statut": statut}


def supprimer(dates):
    return {"type": "supprimer_jours", "jours": [j.isoformat() for j in dates]}


def copier(debut, duree, ancres, substitutions):
    return {
        "type": "copier", "sources": [j.isoformat() for j in jours(debut, debut + duree * JOUR)],
        "ancres": [j.isoformat() for j in ancres], "substitutions": substitutions,
    }


def commandes(reference, statut, archive, origine):
    jour_modifie = reference + 2 * JOUR
    return {
        "declaration": declarer(reference + JOUR, "08:00", "10:00", statut),
        "recouvrement": {
            **declarer(jour_modifie, "09:00", "15:00", statut),
            "type": "modifier", "pk": origine, "jour": jour_modifie.isoformat(),
        },
        "suppression_28_jours": supprimer(jours(reference + 7 * JOUR, reference + 35 * JOUR)),
        "copie_7_jours_2_ancres": copier(
            reference - 56 * JOUR, 7, (reference + 35 * JOUR, reference + 63 * JOUR), {str(archive): statut},
        ),
        "copie_21_jours_2_ancres": copier(
            reference - 56 * JOUR, 21, (reference + 70 * JOUR, reference + 105 * JOUR), {str(archive): statut},
        ),
        "copie_90_jours_2_ancres": copier(
            reference - 112 * JOUR, 90, (reference + 105 * JOUR, reference + 210 * JOUR), {str(archive): statut},
        ),
        "copie_366_jours_2_ancres": copier(
            reference - 366 * JOUR, 366, (reference + 32 * JOUR, reference + 402 * JOUR), {str(archive): statut},
        ),
    }


def volumes_apercu(apercu, auteur, commande, fuseau):
    plan = apercu.plan
    portee = (*plan.portee.lectures, *plan.portee.ecritures)
    requete = Disponibilite.objects.filter(
        profil=auteur, debut__lt=max(f.fin for f in portee), fin__gt=min(f.debut for f in portee),
    ) if portee else Disponibilite.objects.none()
    if commande["type"] == "supprimer_jours":
        fenetres = [intervalle_jour(date.fromisoformat(j), fuseau) for j in commande["jours"]]
        utiles = sum(
            any(d < f.fin and fin > f.debut for f in fenetres)
            for d, fin in requete.values_list("debut", "fin")
        )
    else:
        utiles = None
    return {
        "creations": len(plan.crees), "modifications": len(plan.modifies), "suppressions": len(plan.supprimes),
        "lignes_enveloppe": requete.count(), "lignes_jours_selectionnes": utiles,
        "octets_preuve": len(apercu.preuve.encode()),
    }


def confirmer(auteur, apercu):
    # Les copies de référence modélisent une confirmation volontaire, accusé de décalage compris (Q4).
    return service.confirmer_disponibilites(
        auteur_id=auteur.utilisateur_id, preuve=apercu.preuve, accuse_decalage=True,
    )


def preparer(auteur, commande):
    return service.preparer_disponibilites(auteur_id=auteur.utilisateur_id, profil_id=auteur.pk, commande=commande)


def operation(auteur, commande, fuseau, *, memoire=False):
    apercu, mesure_preparer = mesurer(lambda: preparer(auteur, commande), memoire=memoire)
    volumes = volumes_apercu(apercu, auteur, commande, fuseau)
    resultat, mesure_confirmer = mesurer(lambda: confirmer(auteur, apercu), memoire=memoire)
    if not isinstance(resultat, dict) or resultat["sans_effet"]:
        raise RuntimeError(f"L'opération de référence doit modifier la base : {commande['type']}.")
    recu_id = signing.loads(apercu.preuve, salt=service.SEL)["id"]
    details = JournalAction.objects.filter(objet_id=auteur.pk, action__startswith="disponibilite.").first().details
    volumes["octets_journal_json"] = len(json.dumps(details).encode())
    volumes["octets_recu_json"] = len(json.dumps(RecuDisponibilite.objects.get(pk=recu_id).resultat).encode())
    mesures = {"preparer": mesure_preparer, "confirmer": mesure_confirmer}
    if commande["type"] == "declarer":
        rejeu, mesures["rejouer"] = mesurer(lambda: confirmer(auteur, apercu))
        if rejeu != resultat or JournalAction.objects.count() != 1 or RecuDisponibilite.objects.count() != 1:
            raise RuntimeError("Le rejeu a modifié la base ou changé le résultat.")
    return mesures, volumes


def concurrence(auteur, reference, statut, fuseau, cas):
    cible = preparer(auteur, declarer(reference + JOUR, "08:00", "10:00", statut))
    autre = None
    if cas == "disjoint":
        autre = preparer(auteur, declarer(reference + 4 * JOUR, "08:00", "10:00", statut))
    elif cas == "incompatible":
        autre = preparer(auteur, declarer(reference + JOUR, "09:00", "11:00", statut))
    commence = Event()

    def confirmer_depuis_autre_connexion():
        try:
            with timezone.override(fuseau):
                connection.ensure_connection()
                return mesurer(lambda: confirmer(auteur, cible), avant_begin=commence.set)
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=1) as executeur:
        with transaction.atomic():
            if autre is not None and not isinstance(confirmer(auteur, autre), dict):
                raise RuntimeError("La première écriture concurrente devait aboutir.")
            futur = executeur.submit(confirmer_depuis_autre_connexion)
            if not commence.wait(5):
                raise RuntimeError("La seconde connexion SQLite n'a pas essayé de démarrer.")
            time.sleep(0.100)
        resultat, mesures = futur.result(timeout=25)
    attendu = service.ConflitDisponibilites if cas == "incompatible" else dict
    if not isinstance(resultat, attendu) or mesures["attente_ms"] < 75:
        raise RuntimeError(f"Contention ou résultat inattendu pour le scénario {cas}.")
    return mesures


def journal_depuis_preuve(auteur, reference, statut, nombre):
    cible = preparer(auteur, declarer(reference + JOUR, "08:00", "10:00", statut))
    for i in range(nombre):
        commande = declarer(reference + (30 + i) * JOUR, "02:00", "02:05", statut)
        apercu = preparer(auteur, commande)
        if apercu.plan.sans_effet:
            commande["fin"][1] = "02:06"
            apercu = preparer(auteur, commande)
        if confirmer(auteur, apercu)["sans_effet"]:
            raise RuntimeError("Une mutation est nécessaire pour mesurer la lecture du journal.")
    parcourir = service._conflit_intermediaire
    duree_parcours = None

    def mesurer_parcours(*args):
        nonlocal duree_parcours
        debut = time.perf_counter()
        resultat = parcourir(*args)
        duree_parcours = (time.perf_counter() - debut) * 1000
        return resultat

    with patch.object(service, "_conflit_intermediaire", mesurer_parcours):
        resultat, mesures = mesurer(lambda: confirmer(auteur, cible))
    if not isinstance(resultat, dict) or resultat["sans_effet"]:
        raise RuntimeError("Les mutations disjointes doivent laisser confirmer la preuve.")
    if duree_parcours is None:
        raise RuntimeError("Le contrôle du journal a été omis.")
    mesures["journal_parcours_ms"] = duree_parcours
    return mesures


def verifier_echeance(auteur, reference, statut):
    commande = declarer(reference + JOUR, "14:00", "15:00", statut)
    origine = time.time()
    with patch("django.core.signing.time.time", return_value=origine):
        apercu = preparer(auteur, commande)
    with patch("django.core.signing.time.time", return_value=origine + service.DUREE_PREUVE + 1):
        resultat = confirmer(auteur, apercu)
    if not isinstance(resultat, service.ConflitDisponibilites) or resultat.apercu is None:
        raise RuntimeError("Une preuve expirée doit demander une nouvelle confirmation.")
    if RecuDisponibilite.objects.exists():
        raise RuntimeError("Une preuve expirée ne doit pas produire de reçu.")
    with patch("django.core.signing.time.time", return_value=origine + service.DUREE_PREUVE - 1):
        if not isinstance(confirmer(auteur, apercu), dict):
            raise RuntimeError("Une preuve valide avant l'échéance doit être acceptée.")


def bornes_lecture(reference, fuseau):
    jour = reference + 7 * JOUR
    lundi = jour - jour.weekday() * JOUR
    mois = (reference.replace(day=1) + 32 * JOUR).replace(day=1)
    mois_suivant = (mois + 32 * JOUR).replace(day=1)
    for nom, d, f, collectif in (
        ("personnel_jour", reference + 2 * JOUR, reference + 3 * JOUR, False),
        ("personnel_jour_vide", reference + JOUR, reference + 2 * JOUR, False),
        ("personnel_semaine", lundi, lundi + 7 * JOUR, False),
        ("personnel_mois", mois, mois_suivant, False),
        ("collectif_semaine", lundi, lundi + 7 * JOUR, True),
        ("collectif_mois", mois, mois_suivant, True),
    ):
        yield nom, intervalle_jour(d, fuseau).debut, intervalle_jour(f, fuseau).debut, collectif


def mesurer_lectures(base, auteur, reference, fuseau, repetitions):
    analyses = {}
    with copie_jetable(base):
        for nom, debut, fin, collectif in bornes_lecture(reference, fuseau):
            mesures = []
            for _ in range(repetitions):
                lignes, mesure = mesurer(lambda: service.lire_disponibilites(
                    auteur_id=auteur.utilisateur_id, debut=debut, fin=fin, collectif=collectif,
                ))
                mesures.append(mesure)
            analyses[nom] = {"lignes": len(lignes), "mesures": statistiques(mesures)}
    return analyses


def mesurer_jeu(base, manifeste, repetitions):
    parametres = manifeste["parametres"]
    reference = date.fromisoformat(parametres["reference"])
    fuseau = ZoneInfo(parametres["fuseau"])
    debut, fin = date.fromisoformat(parametres["debut"]), date.fromisoformat(parametres["fin"])
    if debut > reference - 366 * JOUR or fin < reference + 768 * JOUR:
        raise ValueError("Le banc complet exige 366 jours avant la référence et 768 jours après.")
    horloge = intervalle_jour(reference, fuseau).debut
    with timezone.override(fuseau), patch("django.utils.timezone.now", return_value=horloge):
        return _mesurer_reference(base, manifeste, reference, fuseau, repetitions)


def _mesurer_reference(base, manifeste, reference, fuseau, repetitions):
    with copie_jetable(base):
        auteur = ProfilAgent.objects.get(utilisateur__username="b4-agent-0001")
        statut = StatutDisponibilite.objects.get(code=manifeste["statuts"]["mobilisable"]).pk
        archive = StatutDisponibilite.objects.get(code=manifeste["statuts"]["archive"]).pk
        jour_modifie = intervalle_jour(reference + 2 * JOUR, fuseau)
        requete = Disponibilite.objects.filter(
            profil=auteur, debut__lt=jour_modifie.fin, fin__gt=jour_modifie.debut,
        ).order_by("debut")
        origine = requete.first().pk
        plans_sql = {
            "intervalle_par_profil": requete.explain(),
            "intervalle_collectif": Disponibilite.objects.filter(
                debut__lt=jour_modifie.fin, fin__gt=jour_modifie.debut, profil__utilisateur__is_active=True,
            ).order_by("debut", "pk").explain(),
            "journal_apres_curseur": JournalAction.objects.filter(
                type_objet="planning.profilagent", objet_id=auteur.pk, action__startswith="disponibilite.", pk__gt=0,
            ).explain(),
        }
        with connection.cursor() as curseur:
            curseur.execute("PRAGMA journal_mode")
            journal_mode = curseur.fetchone()[0]
            curseur.execute("PRAGMA busy_timeout")
            attente_max = curseur.fetchone()[0]

    operations = {}
    commandes_reference = commandes(reference, statut, archive, origine)
    commandes_reference |= {
        "suppression_2_jours_proches": supprimer([reference + 9 * JOUR, reference + 11 * JOUR]),
        "suppression_2_jours_eloignes": supprimer([reference + 9 * JOUR, reference + 701 * JOUR]),
        "suppression_1500_jours": supprimer(jours(reference + 7 * JOUR, reference + 1507 * JOUR)),
    }
    for nom, commande in commandes_reference.items():
        phases = {}
        for _ in range(repetitions):
            with copie_jetable(base):
                mesures, volumes = operation(auteur, commande, fuseau)
            for phase, mesure in mesures.items():
                phases.setdefault(phase, []).append(mesure)
        operations[nom] = {"volumes": volumes, "mesures": {p: statistiques(m) for p, m in phases.items()}}
    with copie_jetable(base):
        memoire, _ = operation(auteur, commandes_reference["copie_366_jours_2_ancres"], fuseau, memoire=True)
        ancres = jours(reference + JOUR, reference + 1502 * JOUR)
        copie_limite = copier(reference - 366 * JOUR, 1, ancres[:-1], {str(archive): statut})
        if len(preparer(auteur, copie_limite).plan.apercus_jours) != 1500:
            raise RuntimeError("L'aperçu de 1 500 jours doit couvrir toutes les cibles.")
        for nom, commande in (
            ("suppression", supprimer(jours(reference + JOUR, reference + 1502 * JOUR))),
            ("copie", copier(reference - 366 * JOUR, 1, ancres, {str(archive): statut})),
        ):
            try:
                preparer(auteur, commande)
            except ValidationError as erreur:
                if "1 500" not in erreur.messages[0]:
                    raise
            else:
                raise RuntimeError(f"Le plafond de {nom} n'a pas été appliqué.")
    with copie_jetable(base):
        verifier_echeance(auteur, reference, statut)

    mesures_concurrence, mesures_journal = {}, {}
    for cas in ("verrou_seul", "disjoint", "incompatible"):
        mesures = []
        for _ in range(repetitions):
            with copie_jetable(base):
                mesures.append(concurrence(auteur, reference, statut, fuseau, cas))
        mesures_concurrence[cas] = statistiques(mesures)
    for nombre in (0, 100):
        mesures = []
        for _ in range(repetitions):
            with copie_jetable(base):
                mesures.append(journal_depuis_preuve(auteur, reference, statut, nombre))
        mesures_journal[str(nombre)] = statistiques(mesures)

    return {
        "agents": manifeste["parametres"]["agents"], "repetitions": repetitions,
        "sqlite": sqlite3.sqlite_version, "journal_mode": journal_mode, "busy_timeout_ms": attente_max,
        "validite_preuve_s": service.DUREE_PREUVE, "plans_sql": plans_sql,
        "lectures": mesurer_lectures(base, auteur, reference, fuseau, repetitions),
        "operations": operations, "concurrence": mesures_concurrence, "journal_depuis_curseur": mesures_journal,
        "copie_annuelle_pic_python_octets": {k: v["pic_python_octets"] for k, v in memoire.items()},
    }
