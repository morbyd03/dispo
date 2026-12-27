"""Aperçus signés et application transactionnelle des plans de B1."""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from graphlib import CycleError, TopologicalSorter
from hashlib import sha256
import json
from uuid import uuid4

from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import OperationalError, connections, transaction
from django.db.models import Q
from django.utils import timezone

from .. import catalogue_habilitations as cat
from ..autorisations import exiger_cible_operationnelle, peut_consulter_planning, provenance_habilitations
from ..models import (
    Disponibilite, EpoqueDisponibilites, JournalAction, ProfilAgent, RecuDisponibilite,
    SecuriteCompte, StatutDisponibilite,
)
from .agents import charger_auteur
from .disponibilites import (
    CalculateurDisponibilites, Creneau, ErreurPlan, PlanDisponibilites, motif_copie, nombre_journees_cibles,
)
from .journal import journaliser
from .temps_disponibilites import BorneCivile, ErreurTemporelle, Intervalle, intervalle_jour, projeter_jours, resoudre_borne


SEL = "planning.disponibilites.v1"
DUREE_PREUVE = 20 * 60


@dataclass(frozen=True)
class ApercuDisponibilites:
    preuve: str
    plan: PlanDisponibilites
    profil_id: int
    comparaison: tuple = ()


@dataclass(frozen=True)
class ConflitDisponibilites:
    apercu: ApercuDisponibilites | None
    message: str
    commande: dict
    restauration_base: bool = False


class ResultatDisponibilitesIncertain(ValidationError):
    pass


class AccuseDecalageRequis(ValidationError):
    """Copie vers un autre jour de semaine confirmée sans accusé explicite (lot E, Q4)."""


def _empreinte(donnees):
    return sha256(json.dumps(donnees, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def _profil(identifiant):
    profil = ProfilAgent.objects.select_related("utilisateur").filter(pk=identifiant).first()
    if profil is None:
        raise PermissionDenied
    return profil


def _autoriser_ecriture(auteur, profil, droits, *, reactivation=False):
    exiger_cible_operationnelle(profil.utilisateur)
    if not profil.utilisateur.is_active and not reactivation:
        raise PermissionDenied
    if auteur.pk != profil.utilisateur_id and cat.DISPONIBILITES_AUTRUI not in droits:
        raise PermissionDenied


def lire_disponibilites(*, auteur_id, debut=None, fin=None, profil_id=None, collectif=False):
    """Les appels individuels peuvent demander tout leur propre historique."""
    auteur = charger_auteur(auteur_id)
    return lire_pour_auteur(
        auteur, provenance_habilitations(auteur), debut=debut, fin=fin, profil_id=profil_id, collectif=collectif,
    )


def lire_pour_auteur(auteur, droits, *, debut=None, fin=None, profil_id=None, collectif=False, reference=None):
    """Lecture avec l'utilisateur et les droits déjà chargés par la requête."""
    if not auteur.is_active or (auteur.is_staff and not auteur.is_superuser):
        raise PermissionDenied
    requete = Disponibilite.objects.select_related("statut", "profil__utilisateur")
    if debut is not None:
        requete = requete.filter(fin__gt=debut)
    if fin is not None:
        requete = requete.filter(debut__lt=fin)
    reference = reference if reference is not None else timezone.now()
    aujourd_hui = intervalle_jour(timezone.localdate(reference), timezone.get_current_timezone())
    if collectif:
        if not peut_consulter_planning(auteur, droits=droits):
            raise PermissionDenied
        requete = requete.filter(
            profil__utilisateur__is_active=True,
            profil__utilisateur__is_staff=False, profil__utilisateur__is_superuser=False,
        )
        if cat.HISTORIQUE_DISPONIBILITES not in droits:
            requete = requete.filter(Q(profil__utilisateur=auteur) | Q(fin__gt=aujourd_hui.debut))
    elif profil_id is None:
        requete = requete.filter(profil__utilisateur=auteur)
    else:
        profil = _profil(profil_id)
        exiger_cible_operationnelle(profil.utilisateur)
        if profil.utilisateur_id != auteur.pk:
            if cat.HISTORIQUE_DISPONIBILITES in droits:
                if not profil.utilisateur.is_active:
                    requete = requete.filter(debut__lt=reference)
            elif profil.utilisateur.is_active and cat.DISPONIBILITES_AUTRUI in droits:
                requete = requete.filter(fin__gt=aujourd_hui.debut)
            else:
                raise PermissionDenied
        requete = requete.filter(profil=profil)
    resultats = []
    for ligne in requete.order_by("debut", "pk"):
        if ligne.profil.utilisateur_id != auteur.pk and cat.HISTORIQUE_DISPONIBILITES not in droits:
            ligne.debut = max(ligne.debut, aujourd_hui.debut)
        if not ligne.profil.utilisateur.is_active:
            ligne.fin = min(ligne.fin, reference)
        resultats.append(ligne)
    return resultats


def _paire(intervalle):
    return [intervalle.debut.isoformat(), intervalle.fin.isoformat()]


def _creneau(ligne):
    return Creneau(Intervalle(ligne.debut, ligne.fin), ligne.statut_id, ligne.pk)


def borne_civile_saisie(donnees, fuseau, *, fin=False):
    if donnees is None:
        return None
    return BorneCivile.depuis_saisie(
        date.fromisoformat(donnees[0]), donnees[1], fuseau,
        fin=fin, occurrence=donnees[2] if len(donnees) > 2 else None,
    )


def message_erreur_saisie(erreur):
    messages = {
        "fragment_passe": "La portion passée est accessible en lecture seule.",
        "fin_ecoulee": "La fin de la disponibilité est déjà passée.",
        "duree_invalide": "La fin doit être postérieure au début.",
        "duree_saisie_inferieure_minute": "La plage saisie doit durer au moins une minute.",
        "date_civile_inexistante": "Cette date civile n’existe pas dans le fuseau du centre.",
        "statut_archive": "Ce changement créerait une disponibilité avec un statut archivé.",
        "substitution_active_requise": "Choisissez une substitution active pour chaque statut archivé à copier.",
        "copie_invalide": "La copie contient des journées invalides ou superposées.",
        "jour_passe": "Les journées passées ne peuvent pas être supprimées.",
        "periode_invalide": "Une période de répétition se termine avant de commencer.",
        "periodes_chevauchantes": "Deux périodes de répétition se chevauchent.",
        "hors_periode": "La répétition sortirait de sa période.",
        "snapshot_superpose": "Les disponibilités enregistrées se superposent.",
    }
    message = messages.get(getattr(erreur, "code", None), "Les dates, heures ou disponibilités de cette opération sont invalides.")
    if getattr(erreur, "problemes", None):
        message += " " + ", ".join(f"{p.jour:%d/%m/%Y} ({p.code})" for p in erreur.problemes)
    validation = ValidationError(message)
    validation.statuts_archives = erreur.statuts if getattr(erreur, "code", None) == "substitution_active_requise" else ()
    return validation


def identite_ligne_classique(ligne):
    return [ligne.pk, ligne.statut_id, ligne.debut.isoformat(), ligne.fin.isoformat(),
            ligne.cree_le.isoformat(), ligne.modifie_le.isoformat()]


def touche_autre_declaration(plan):
    origine = plan.portee.origine
    autres = (*plan.supprimes, *(avant for avant, _ in plan.modifies))
    return (
        any(origine is None or creneau.pk != origine.pk for creneau in autres)
        or any(
            a.code == "recouvrement" and (
                origine is None or a.intervalle.intersection(origine.intervalle) != a.intervalle
            )
            for a in plan.avertissements
        )
    )


def apercu_classique_requis(plan):
    """Un changement du seul fragment choisi peut être validé directement."""
    return touche_autre_declaration(plan) or any(
        a.code != "recouvrement" and not (
            a.code == "debut_ecoule" and a.avant == a.apres.replace(second=0, microsecond=0)
        )
        for a in plan.avertissements
    )


def _calculer(profil, auteur, droits, commande, reference, *, origine=None):
    fuseau = timezone.get_current_timezone()
    type_operation = commande["type"]
    lignes = Disponibilite.objects.filter(profil=profil)
    if type_operation == "effacer_futur_reactivation":
        lignes = lignes.filter(fin__gt=reference)
        creneaux = tuple(_creneau(ligne) for ligne in lignes)
        # Chaque jour réellement touché, y compris le reste de la journée courante.
        from .temps_disponibilites import projeter_jours
        jours = set()
        for creneau in creneaux:
            plage = Intervalle(max(creneau.intervalle.debut, reference), creneau.intervalle.fin)
            jours.update(j for j, _ in projeter_jours(plage, fuseau))
        statuts = _statuts(creneaux, ())
        moteur = _moteur(creneaux, statuts, fuseau, reference)
        return moteur.supprimer_jours(jours) if jours else None, statuts, moteur

    jour = date.fromisoformat(commande["jour"]) if "jour" in commande else None
    debut = borne_civile_saisie(commande.get("debut"), fuseau)
    fin = borne_civile_saisie(commande.get("fin"), fuseau, fin=True)
    fenetres = [intervalle_jour(jour, fuseau)] if jour else []
    sources, ancres, periodes, jours, substitutions = [], [], [], [], {}
    if type_operation == "copier":
        sources = [date.fromisoformat(d) for d in commande["sources"]]
        ancres = [date.fromisoformat(d) for d in commande["ancres"]]
        # EC bis : périodes de répétition bornée, absentes des commandes antérieures.
        periodes = [(date.fromisoformat(d), date.fromisoformat(f)) for d, f in commande.get("periodes", ())]
        if nombre_journees_cibles(sources, ancres, periodes) > 1500:
            raise ValidationError("La copie est limitée à 1 500 journées cibles par opération.")
        aujourd_hui = reference.astimezone(fuseau).date()
        if auteur.pk != profil.utilisateur_id and cat.HISTORIQUE_DISPONIBILITES not in droits:
            if any(j < aujourd_hui for j in sources):
                raise PermissionDenied
        substitutions = {int(k): int(v) for k, v in commande.get("substitutions", {}).items()}
        motif = motif_copie(sources, ancres, periodes)
        jours = sorted({j.source for j in motif} | {j.destination for j in motif})
    elif type_operation == "supprimer_jours":
        jours = sorted({date.fromisoformat(d) for d in commande["jours"]})
        if len(jours) > 1500:
            raise ValidationError("La suppression est limitée à 1 500 journées par opération.")
    fenetres.extend(intervalle_jour(j, fuseau) for j in jours)
    if debut or fin:
        dates = [resoudre_borne(b, fuseau).instant for b in (debut, fin) if b]
        debuts = [f.debut for f in fenetres] + dates
        fins = [f.fin for f in fenetres] + dates
        if max(fins) > min(debuts):
            fenetres = [Intervalle(min(debuts), max(fins))]
    if fenetres:
        lignes = lignes.filter(debut__lt=max(f.fin for f in fenetres), fin__gt=min(f.debut for f in fenetres))
    else:
        lignes = lignes.none()
    creneaux = tuple(_creneau(ligne) for ligne in lignes)
    statuts = _statuts(creneaux, (*substitutions.values(), commande.get("statut")))
    moteur = _moteur(creneaux, statuts, fuseau, reference)
    pk = commande.get("pk")
    if origine:
        # Un fragment peut avoir changé de PK à la suite d'une scission sur un autre jour.
        ancien_debut, ancienne_fin, statut_id = origine
        fenetre_origine = Intervalle(datetime.fromisoformat(ancien_debut), datetime.fromisoformat(ancienne_fin))
        correspondances = [
            c for c in moteur.portions(fenetre_origine)
            if c.intervalle == fenetre_origine and c.statut_id == statut_id
        ]
        if correspondances:
            pk = correspondances[0].pk
        else:
            raise ErreurPlan("origine_modifiee")
    match type_operation:
        case "declarer":
            plan = moteur.declarer(debut, fin, commande["statut"])
        case "modifier":
            plan = moteur.modifier(pk, jour, commande["statut"], debut=debut, fin=fin)
        case "supprimer":
            plan = moteur.supprimer(pk, jour)
        case "supprimer_jours":
            plan = moteur.supprimer_jours(jours)
        case "copier":
            plan = moteur.copier(sources, ancres, substitutions, periodes)
        case _:
            raise ValidationError("Opération inconnue.")
    return plan, statuts, moteur


def _statuts(creneaux, supplementaires):
    ids = {c.statut_id for c in creneaux} | {pk for pk in supplementaires if pk is not None}
    return StatutDisponibilite.objects.in_bulk(ids)


def _moteur(creneaux, statuts, fuseau, reference):
    return CalculateurDisponibilites(
        creneaux, {pk: statut.actif for pk, statut in statuts.items()}, fuseau=fuseau, reference=reference,
    )


def _etat_comptes(auteur, profil, droits):
    versions = SecuriteCompte.objects.filter(utilisateur_id__in={auteur.pk, profil.utilisateur_id})
    return {
        "droits": [code for code in (cat.DISPONIBILITES_AUTRUI, cat.HISTORIQUE_DISPONIBILITES) if code in droits],
        "versions": list(versions.order_by("utilisateur_id").values_list("utilisateur_id", "version")),
        "cible_active": profil.utilisateur.is_active,
        "fuseau": str(timezone.get_current_timezone()),
    }


def _etat_plan(plan, moteur, statuts):
    return [
        [[_paire(f), [[*_paire(c.intervalle), c.statut_id] for c in moteur.portions(f)]]
         for f in (*plan.portee.lectures, *plan.portee.ecritures)],
        [[pk, str(statuts[pk].version)] for pk in plan.portee.statuts],
    ]


def _journal(profil):
    return JournalAction.objects.filter(
        type_objet="planning.profilagent", objet_id=profil.pk, action__startswith="disponibilite.",
    )


def _conflit_intermediaire(profil, curseur, plan):
    return _journal_recoupe(profil, curseur, (*plan.portee.ecritures, *plan.portee.lectures))


def _journal_recoupe(profil, curseur, fenetres):
    if not fenetres:
        return False
    for details in _journal(profil).filter(pk__gt=curseur).values_list("details", flat=True).iterator():
        if _fenetres_recoupees(details, fenetres):
            return True
    return False


def _fenetres_recoupees(details, fenetres):
    plages = tuple(Intervalle(datetime.fromisoformat(d), datetime.fromisoformat(f)) for d, f in details["plages"])
    bornes = tuple(datetime.fromisoformat(b) for b in details["bornes"])
    return tuple(f for f in fenetres if any(f.intersection(p) for p in plages) or any(
        f.debut < b < f.fin for b in bornes
    ))


def _comparaison_classique(profil, plan):
    fuseau = timezone.get_current_timezone()
    jours = {jour for plage in plan.intervalles_modifies for jour, _ in projeter_jours(plage, fuseau)}
    jours.update(borne.astimezone(fuseau).date() for borne in plan.bornes_modifiees)
    if not jours:
        return ()
    fenetres = [(jour, intervalle_jour(jour, fuseau)) for jour in sorted(jours)]
    avant = tuple(_creneau(ligne) for ligne in Disponibilite.objects.filter(
        profil=profil, fin__gt=fenetres[0][1].debut, debut__lt=fenetres[-1][1].fin,
    ))
    remplaces = {c.pk for c in plan.supprimes} | {a.pk for a, _ in plan.modifies}
    apres = (*(c for c in avant if c.pk not in remplaces), *(b for _, b in plan.modifies), *plan.crees)
    return fenetres, avant, apres


def _preparer(auteur, profil, droits, commande, reference, *, origine=None, conflit=False):
    plan, statuts, moteur = _calculer(profil, auteur, droits, commande, reference, origine=origine)
    contexte = plan.portee.origine
    preuve = signing.dumps({
        "auteur": auteur.pk, "profil": profil.pk, "id": str(uuid4()), "commande": commande,
        "reference": reference.isoformat(),
        "origine": [*_paire(contexte.intervalle), contexte.statut_id] if contexte else None,
        "etat": _empreinte(_etat_plan(plan, moteur, statuts)),
        "comptes": _empreinte(_etat_comptes(auteur, profil, droits)),
        "curseur": _journal(profil).order_by("-pk").values_list("pk", flat=True).first() or 0,
        "epoque": str(EpoqueDisponibilites.objects.get_or_create(pk=1)[0].version),
    }, salt=SEL, compress=True)
    comparer = "fuseau_classique" in commande and (
        conflit or commande["type"] == "supprimer" or apercu_classique_requis(plan)
    )
    return ApercuDisponibilites(preuve, plan, profil.pk, _comparaison_classique(profil, plan) if comparer else ())


@transaction.atomic
def preparer_disponibilites(*, auteur_id, profil_id, commande, source_classique=None):
    reference = timezone.now()
    auteur = charger_auteur(auteur_id)
    profil = _profil(profil_id)
    droits = provenance_habilitations(auteur)
    _autoriser_ecriture(auteur, profil, droits)
    if commande.get("type") == "effacer_futur_reactivation":
        raise PermissionDenied
    if source_classique is not None:
        ligne = Disponibilite.objects.filter(profil=profil, pk=commande["pk"]).first()
        if (ligne is None or identite_ligne_classique(ligne) != source_classique
                or commande["fuseau_classique"] != str(timezone.get_current_timezone())):
            raise ValidationError("Le créneau a changé depuis l’ouverture. Revenez au calendrier pour l’ouvrir à nouveau.")
    try:
        return _preparer(auteur, profil, droits, commande, reference)
    except (ErreurPlan, ErreurTemporelle, OverflowError) as erreur:
        raise message_erreur_saisie(erreur) from erreur


def _appliquer_delta(profil, plan):
    lignes = Disponibilite.objects.filter(profil=profil)
    ordre, cycles = _ordonner_modifications(plan.modifies)
    dates_creation = dict(lignes.filter(pk__in=cycles).values_list("pk", "cree_le")) if cycles else {}
    if plan.supprimes:
        lignes.filter(pk__in=[c.pk for c in plan.supprimes]).delete()
    if cycles:
        lignes.filter(pk__in=cycles).delete()
    maintenant = timezone.now()
    for apres in ordre:
        lignes.filter(pk=apres.pk).update(
            debut=apres.intervalle.debut, fin=apres.intervalle.fin,
            statut_id=apres.statut_id, modifie_le=maintenant,
        )
    if cycles:
        _reinserer_cycles(lignes.db, profil.pk, cycles, dates_creation, maintenant)
    Disponibilite.objects.bulk_create([
        Disponibilite(profil=profil, debut=c.intervalle.debut, fin=c.intervalle.fin, statut_id=c.statut_id)
        for c in plan.crees
    ])


def _ordonner_modifications(modifies):
    """Un arc impose la libération de l'ancienne plage d'une autre ligne."""
    modifies = sorted(modifies, key=lambda paire: paire[0].intervalle)
    debuts = [avant.intervalle.debut for avant, _ in modifies]
    fins = [avant.intervalle.fin for avant, _ in modifies]
    destinations = {apres.pk: apres for _, apres in modifies}
    dependances = {}
    for apres in destinations.values():
        d = bisect_right(fins, apres.intervalle.debut)
        f = bisect_left(debuts, apres.intervalle.fin, lo=d)
        dependances[apres.pk] = {avant.pk for avant, _ in modifies[d:f] if avant.pk != apres.pk}

    cycles = {}
    while True:
        try:
            ordre = tuple(TopologicalSorter(dependances).static_order())
        except CycleError as erreur:
            # Libérer une ligne du cycle réel. Les lignes qui en dépendent
            # pourront ensuite être mises à jour sur place.
            pk = min(erreur.args[1])
            cycles[pk] = destinations[pk]
            del dependances[pk]
            for voisins in dependances.values():
                voisins.discard(pk)
        else:
            return tuple(destinations[pk] for pk in ordre), cycles


def _reinserer_cycles(alias, profil_id, cycles, dates_creation, modification):
    # L'insertion ORM applique auto_now_add. Préparer les valeurs par les
    # champs Django puis insérer explicitement le PK et la date d'origine.
    connexion = connections[alias]
    modele = Disponibilite._meta
    champs = tuple(modele.get_field(nom) for nom in ("id", "profil", "debut", "fin", "statut", "cree_le", "modifie_le"))
    table = connexion.ops.quote_name(modele.db_table)
    colonnes = ", ".join(connexion.ops.quote_name(champ.column) for champ in champs)
    parametres = ", ".join(["%s"] * len(champs))
    valeurs = [
        tuple(champ.get_db_prep_save(valeur, connexion) for champ, valeur in zip(champs, (
            pk, profil_id, apres.intervalle.debut, apres.intervalle.fin,
            apres.statut_id, dates_creation[pk], modification,
        ), strict=True))
        for pk, apres in cycles.items()
    ]
    with connexion.cursor() as curseur:
        curseur.executemany(f"INSERT INTO {table} ({colonnes}) VALUES ({parametres})", valeurs)


def _journaliser_plan(auteur, profil, type_operation, plan, reference):
    def lignes(creneaux):
        return [[*_paire(c.intervalle), c.statut_id] for c in creneaux]
    journaliser(auteur=auteur, action=f"disponibilite.{type_operation}", objet=profil, details={
        "avant": lignes((*plan.supprimes, *(a for a, _ in plan.modifies))),
        "apres": lignes((*plan.crees, *(b for _, b in plan.modifies))),
        "plages": [_paire(f) for f in plan.intervalles_modifies],
        "bornes": [b.isoformat() for b in plan.bornes_modifiees],
        "frontiere_reference": reference.isoformat() if reference in plan.bornes_modifiees else None,
    })


def _renouveler(auteur, profil, droits, commande, reference, origine):
    apercu = None
    for selection in (origine, None) if origine else (None,):
        try:
            apercu = _preparer(auteur, profil, droits, commande, reference, origine=selection, conflit=True)
            break
        except (ErreurPlan, ErreurTemporelle, ValidationError, OverflowError):
            continue
    return ConflitDisponibilites(
        apercu, "La situation a changé. Vérifiez le nouvel aperçu avant de confirmer.", commande,
    )


@transaction.atomic
def _confirmer(auteur_id, donnees, preuve, profil_id, *, automatique=False, accuse_decalage=False):
    reference = timezone.now()
    auteur = charger_auteur(auteur_id)
    if donnees["auteur"] != auteur.pk or (profil_id is not None and donnees["profil"] != profil_id):
        raise PermissionDenied
    profil = _profil(donnees["profil"])
    droits = provenance_habilitations(auteur)
    _autoriser_ecriture(auteur, profil, droits)
    commande = donnees["commande"]
    empreinte = _empreinte(commande)
    recu = RecuDisponibilite.objects.filter(pk=donnees["id"]).first()
    if recu:
        if (recu.auteur_id, recu.profil_id, recu.empreinte) != (auteur.pk, profil.pk, empreinte):
            raise PermissionDenied
        if commande["type"] == "copier" and auteur.pk != profil.utilisateur_id and (
            cat.HISTORIQUE_DISPONIBILITES not in droits
            and any(date.fromisoformat(j) < timezone.localdate(reference) for j in commande["sources"])
        ):
            raise PermissionDenied
        return recu.resultat
    origine = donnees["origine"]
    # Une restauration peut avoir effacé un reçu qui existait après la sauvegarde.
    if donnees["epoque"] != str(EpoqueDisponibilites.objects.get_or_create(pk=1)[0].version):
        return ConflitDisponibilites(
            None, "La base a été restaurée. L’ancien résultat ne peut être confirmé.", commande, restauration_base=True,
        )
    if commande.get("fuseau_classique", str(timezone.get_current_timezone())) != str(timezone.get_current_timezone()):
        return ConflitDisponibilites(None, "Le fuseau du centre a changé. Vérifiez les dates et heures dans un nouveau formulaire.", commande)
    try:
        signing.loads(preuve, salt=SEL, max_age=DUREE_PREUVE)
    except signing.SignatureExpired:
        return _renouveler(auteur, profil, droits, commande, reference, origine)
    if donnees["comptes"] != _empreinte(_etat_comptes(auteur, profil, droits)):
        return _renouveler(auteur, profil, droits, commande, reference, origine)
    try:
        reference_signee = datetime.fromisoformat(donnees["reference"])
        ancien_plan, statuts, moteur = _calculer(profil, auteur, droits, commande, reference_signee, origine=origine)
        if donnees["etat"] != _empreinte(_etat_plan(ancien_plan, moteur, statuts)) or _conflit_intermediaire(
            profil, donnees["curseur"], ancien_plan,
        ):
            return _renouveler(auteur, profil, droits, commande, reference, origine)
        plan, _, _ = _calculer(profil, auteur, droits, commande, reference, origine=origine)
    except (ErreurPlan, ErreurTemporelle, OverflowError):
        return _renouveler(auteur, profil, droits, commande, reference, origine)
    if commande["type"] == "copier" and not accuse_decalage and any(
        a.code == "decalage_jour_semaine" for a in plan.avertissements
    ):
        # Q4 : le décalage des jours de la semaine exige un accusé explicite à la confirmation.
        raise AccuseDecalageRequis(
            "Confirmez explicitement la copie sur un jour de semaine différent.", code="accuse_decalage_requis",
        )
    fragment = ancien_plan.portee.origine
    devenu_entame = fragment and reference_signee < fragment.intervalle.debut <= reference
    debut_devenu_ecoule = (
        any(a.code == "debut_ecoule" for a in plan.avertissements)
        and not any(a.code == "debut_ecoule" for a in ancien_plan.avertissements)
    )
    if automatique and (commande["type"] not in ("declarer", "modifier")
                        or apercu_classique_requis(ancien_plan) or apercu_classique_requis(plan)
                        or devenu_entame or debut_devenu_ecoule):
        return _renouveler(auteur, profil, droits, commande, reference, origine)
    return _enregistrer_plan(auteur, profil, commande["type"], plan, reference, donnees["id"], empreinte)


def _enregistrer_plan(auteur, profil, operation, plan, reference, identifiant, empreinte, *, contexte=None):
    resultat = {
        "sans_effet": plan.sans_effet, "profil_id": profil.pk, "operation": operation,
        "creations": len(plan.crees), "modifications": len(plan.modifies), "suppressions": len(plan.supprimes),
        "avertissements": [a.code for a in plan.avertissements],
    }
    if contexte is not None:
        resultat.update(contexte)
    if not plan.sans_effet:
        _appliquer_delta(profil, plan)
        _journaliser_plan(auteur, profil, operation, plan, reference)
    RecuDisponibilite.objects.create(
        identifiant=identifiant, auteur=auteur, profil=profil, empreinte=empreinte, resultat=resultat,
    )
    return resultat


def confirmer_disponibilites(*, auteur_id, preuve, profil_id=None, automatique=False, accuse_decalage=False):
    try:
        donnees = signing.loads(preuve, salt=SEL)
    except signing.BadSignature as erreur:
        raise PermissionDenied from erreur
    try:
        return _confirmer(auteur_id, donnees, preuve, profil_id, automatique=automatique,
                          accuse_decalage=accuse_decalage)
    except OperationalError as erreur:
        raise ResultatDisponibilitesIncertain(
            "Le résultat n’a pas pu être confirmé. Réessayez avec la même confirmation pour le retrouver."
        ) from erreur


def retrouver_reactivation(*, auteur_id, identifiant):
    from .agents import verifier_gestion_statut

    recu = RecuDisponibilite.objects.select_related("profil__utilisateur").filter(
        pk=identifiant, auteur_id=auteur_id, empreinte=_empreinte({"type": "effacer_futur_reactivation"}),
    ).first()
    if recu is None:
        return None
    auteur = charger_auteur(auteur_id)
    droits = provenance_habilitations(auteur)
    verifier_gestion_statut(auteur, recu.profil.utilisateur, droits=droits)
    _autoriser_ecriture(auteur, recu.profil, droits, reactivation=True)
    return recu


def effacer_futur_a_la_reactivation(auteur, profil, reference, identifiant=None):
    droits = provenance_habilitations(auteur)
    _autoriser_ecriture(auteur, profil, droits, reactivation=True)
    plan, _, _ = _calculer(profil, auteur, droits, {"type": "effacer_futur_reactivation"}, reference)
    if plan and not plan.sans_effet:
        _appliquer_delta(profil, plan)
        _journaliser_plan(auteur, profil, "effacer_futur_reactivation", plan, reference)
    RecuDisponibilite.objects.create(
        identifiant=identifiant or uuid4(), auteur=auteur, profil=profil,
        empreinte=_empreinte({"type": "effacer_futur_reactivation"}),
        resultat={"sans_effet": plan is None or plan.sans_effet},
    )
