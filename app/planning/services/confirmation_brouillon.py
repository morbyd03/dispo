"""Contexte et confirmation serveur du brouillon de disponibilités C5.1."""

from dataclasses import replace
from datetime import datetime, timedelta
from functools import wraps
from zoneinfo import ZoneInfo

from django.core import signing
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, OperationalError, transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .. import catalogue_habilitations as cat
from ..autorisations import peut_consulter_planning, provenance_habilitations
from ..models import Disponibilite, EpoqueDisponibilites, RecuDisponibilite, StatutDisponibilite
from .agents import charger_auteur
from .brouillon_disponibilites import MAX_LIGNES, ErreurBrouillon, composer_brouillon
from .disponibilites import CalculateurDisponibilites, Creneau, ErreurPlan
from .ecritures_disponibilites import (
    DUREE_PREUVE, ResultatDisponibilitesIncertain, _autoriser_ecriture, _creneau, _empreinte,
    _enregistrer_plan, _etat_comptes, _journal, _journal_recoupe, _paire, _profil,
)
from .temps_disponibilites import ErreurTemporelle, Intervalle, en_utc, intervalle_jour
from .transport_brouillon import (
    ErreurBrouillonServeur, identifiant, lire_intentions, lire_lundi, serialiser_fragment, uuid,
)

OPERATION = "brouillon_hebdomadaire"
SEL_CONTEXTE = "planning.brouillon.contexte.v1"
SEL_PREUVE = "planning.brouillon.confirmation.v1"
SEL_PROVENANCE = "planning.brouillon.provenance.v1"
DUREE_CONTEXTE = 8 * 60 * 60
TAILLE_CONTEXTE = 512 * 1024
TAILLE_PREUVE = 4 * 1024
MAX_STATUTS = 4096


class ConflitBrouillon(ErreurBrouillonServeur):
    """Le brouillon doit être revu sur le nouvel état."""


class ExpirationBrouillon(ErreurBrouillonServeur):
    """Le contexte ou la preuve a expiré."""


class ErreurBrouillonTechnique(ErreurBrouillonServeur):
    """Échec technique dont les détails ne sont pas exposés au client."""


def _acces(auteur_id, profil_id, lundi):
    try:
        identifiant(auteur_id)
        identifiant(profil_id)
    except ValueError as erreur:
        raise PermissionDenied from erreur
    auteur = charger_auteur(auteur_id)
    profil = _profil(profil_id)
    droits = provenance_habilitations(auteur)
    if not peut_consulter_planning(auteur, droits=droits):
        raise PermissionDenied
    _autoriser_ecriture(auteur, profil, droits)
    return auteur, profil, droits, lire_lundi(lundi)


def _identifiant_operation(representation):
    try:
        return uuid(representation)
    except ValueError as erreur:
        raise ErreurBrouillonServeur("identifiant_operation_invalide") from erreur


def _epoque():
    version = EpoqueDisponibilites.objects.filter(pk=1).values_list("version", flat=True).first()
    if version is None:
        raise ErreurBrouillonTechnique("etat_indisponible")
    return str(version)


def _historique(auteur, profil, droits):
    return auteur.pk == profil.utilisateur_id or cat.HISTORIQUE_DISPONIBILITES in droits


def _fenetre_semaine(lundi, fuseau, premier_jour):
    fenetres = []
    for decalage in range(7):
        jour = lundi + timedelta(days=decalage)
        if jour < premier_jour:
            continue
        try:
            fenetres.append(intervalle_jour(jour, fuseau))
        except ErreurTemporelle as erreur:
            if erreur.code != "date_civile_inexistante":
                raise
    return Intervalle(fenetres[0].debut, fenetres[-1].fin) if fenetres else None


def _charger_lignes(profil, fenetre):
    if fenetre is None:
        return ()
    lignes = tuple(map(_creneau, Disponibilite.objects.filter(
        profil=profil, debut__lt=fenetre.fin, fin__gt=fenetre.debut,
    ).order_by("debut", "pk")[:MAX_LIGNES + 1]))
    if len(lignes) > MAX_LIGNES:
        raise ErreurBrouillonServeur("instantane_trop_volumineux")
    return lignes


def _catalogue_initial(lignes):
    visibles = {c.statut_id for c in lignes}
    # Inclut les choix actifs proposés pour les futures insertions.
    statuts = StatutDisponibilite.objects.order_by("pk").values_list("pk", "actif", "version")[:MAX_STATUTS + 1]
    resultat = [[pk, actif, str(version)] for pk, actif, version in statuts if actif or pk in visibles]
    if len(statuts) > MAX_STATUTS:
        raise ErreurBrouillonServeur("catalogue_trop_volumineux")
    return resultat


def _projection(jours, historique, aujourd_hui):
    resultat = []
    for jour in jours:
        visible = historique or jour.jour >= aujourd_hui
        resultat.append({
            "jour": jour.jour.isoformat(),
            "intervalle": _paire(jour.intervalle) if jour.intervalle else None,
            "visible": visible,
            "fragments": [serialiser_fragment(f) for f in jour.fragments] if visible else [],
        })
    return resultat


def _empreinte_origine(origine):
    # Le journal connaît les bornes physiques complètes. Le jeton garde
    # seulement leur empreinte authentifiée, y compris pour un créneau
    # qui commence dans un historique que l'auteur ne peut pas consulter.
    return salted_hmac(SEL_PROVENANCE, _empreinte(origine), algorithm="sha256").hexdigest()


def _signature(jeton, sel, code, *, taille=TAILLE_CONTEXTE, age=None):
    if not isinstance(jeton, str) or len(jeton) > taille:
        raise ErreurBrouillonServeur(f"{code}_invalide")
    try:
        return signing.loads(jeton, salt=sel, max_age=age)
    except signing.SignatureExpired as erreur:
        raise ExpirationBrouillon(f"{code}_expire") from erreur
    except signing.BadSignature as erreur:
        raise ErreurBrouillonServeur(f"{code}_invalide") from erreur


def _lecture_service(fonction):
    @wraps(fonction)
    def lire(*args, **kwargs):
        try:
            return fonction(*args, **kwargs)
        except (OperationalError, ErreurPlan, ErreurTemporelle) as erreur:
            raise ErreurBrouillonTechnique("etat_indisponible") from erreur
    return lire


@_lecture_service
@transaction.atomic
def ouvrir_brouillon(*, auteur_id, profil_id, lundi):
    """Capture la projection autorisée et sa provenance dans un contexte signé."""
    auteur, profil, droits, lundi = _acces(auteur_id, profil_id, lundi)
    maintenant = en_utc(timezone.now())
    fuseau = timezone.get_current_timezone()
    aujourd_hui = maintenant.astimezone(fuseau).date()
    historique = _historique(auteur, profil, droits)
    plancher = None if historique else intervalle_jour(aujourd_hui, fuseau).debut
    fenetre = _fenetre_semaine(lundi, fuseau, lundi if historique else aujourd_hui)
    physiques = _charger_lignes(profil, fenetre)
    lignes = tuple(replace(c, intervalle=c.intervalle.intersection(fenetre)) for c in physiques)
    microseconde = timedelta(microseconds=1)
    catalogue = _catalogue_initial(lignes)
    donnees = {
        "auteur": auteur.pk, "profil": profil.pk, "lundi": lundi.isoformat(), "fuseau": str(fuseau),
        "reference": maintenant.isoformat(), "fenetre": _paire(fenetre) if fenetre else None,
        "lignes": [[c.pk, c.statut_id, *_paire(c.intervalle)] for c in lignes],
        "multijours": [[c.pk, _empreinte_origine([*_paire(c.intervalle), c.statut_id])] for c in physiques if (
            max(c.intervalle.debut, plancher) if plancher else c.intervalle.debut
        ).astimezone(fuseau).date() != (c.intervalle.fin - microseconde).astimezone(fuseau).date()],
        "statuts": catalogue,
        "comptes": _empreinte(_etat_comptes(auteur, profil, droits)),
        "epoque": _epoque(), "curseur": _journal(profil).order_by("-pk").values_list("pk", flat=True).first() or 0,
    }
    contexte = signing.dumps(donnees, salt=SEL_CONTEXTE, compress=True)
    if len(contexte) > TAILLE_CONTEXTE:
        raise ErreurBrouillonServeur("contexte_trop_volumineux")
    moteur = CalculateurDisponibilites(
        lignes, {pk: actif for pk, actif, _ in catalogue}, fuseau=fuseau, reference=maintenant,
    )
    resultat = composer_brouillon(moteur, lundi, ())
    return {
        "contexte": contexte, "reference": maintenant.isoformat(), "fuseau": str(fuseau), "lundi": lundi.isoformat(),
        "jours": _projection(resultat.jours, historique, aujourd_hui),
    }


def _ouvrir_demande(auteur, profil, lundi, contexte, representation):
    donnees = _signature(contexte, SEL_CONTEXTE, "contexte")
    if (donnees["auteur"], donnees["profil"], donnees["lundi"]) != (auteur.pk, profil.pk, lundi.isoformat()):
        raise PermissionDenied
    serialisees, intentions = lire_intentions(representation, lundi, ZoneInfo(donnees["fuseau"]))
    empreinte = _empreinte({"type": OPERATION, "contexte": donnees, "intentions": serialisees})
    return donnees, intentions, empreinte


def _recu(auteur, profil, lundi, operation_id, *, empreinte=None):
    recu = RecuDisponibilite.objects.filter(pk=operation_id).first()
    if recu is None:
        return None
    correspond = (
        recu.auteur_id == auteur.pk and recu.profil_id == profil.pk
        and recu.resultat.get("operation") == OPERATION and recu.resultat.get("lundi") == lundi.isoformat()
    )
    if empreinte is None:
        return recu.resultat if correspond else None
    if not correspond or recu.empreinte != empreinte:
        raise ConflitBrouillon("operation_reutilisee")
    return recu.resultat


def _intervalle(debut, fin):
    return Intervalle(datetime.fromisoformat(debut), datetime.fromisoformat(fin))


def _etat(creneaux):
    return tuple((c.intervalle, c.statut_id) for c in creneaux)


def _rejouer_initial(donnees, lundi, intentions, fuseau):
    lignes = tuple(Creneau(_intervalle(d, f), statut, pk) for pk, statut, d, f in donnees["lignes"])
    moteur = CalculateurDisponibilites(
        lignes, {pk: actif for pk, actif, _ in donnees["statuts"]}, fuseau=fuseau,
        reference=datetime.fromisoformat(donnees["reference"]),
    )
    try:
        return composer_brouillon(moteur, lundi, intentions)
    except ErreurBrouillon as erreur:
        raise ErreurBrouillonServeur(erreur.code, index=erreur.index, jour=erreur.jour) from erreur


def _correspondance(origine, courantes):
    """Une correspondance porte sur toute la portion civile de la source."""
    correspondances = [c for c in courantes if (c.intervalle, c.statut_id) == (origine.intervalle, origine.statut_id)]
    if len(correspondances) != 1:
        raise ConflitBrouillon("reference_modifiee")
    return correspondances[0].pk


def _rapprocher(profil, donnees, intentions, apercus, fenetres, courantes):
    cibles = {i.cible for i in intentions if hasattr(i, "cible") and isinstance(i.cible.source, int)}
    jour_origines = {a.jour: {c.pk: c for c in a.avant} for a in apercus}
    correspondances = {}
    jours_reassignes = set()
    origines_reassignees = set()
    multijours = dict(donnees["multijours"])
    for cible in sorted(cibles, key=lambda c: (c.jour, c.intervalle, c.source, c.statut_id)):
        cle = cible.jour, cible.source
        if cle in correspondances:
            continue
        origine = jour_origines[cible.jour].get(cible.source)
        if origine is None:
            raise ConflitBrouillon("reference_modifiee", jour=cible.jour)
        try:
            pk = _correspondance(origine, courantes[cible.jour])
        except ConflitBrouillon as erreur:
            raise ConflitBrouillon(erreur.code, jour=cible.jour) from erreur
        correspondances[cle] = pk
        if pk != cible.source:
            if cible.source not in multijours:
                raise ConflitBrouillon("reference_modifiee", jour=cible.jour)
            jours_reassignes.add(cible.jour)
            origines_reassignees.add(multijours[cible.source])
    if _journal_recoupe(profil, donnees["curseur"], tuple(fenetres[j] for j in sorted(jours_reassignes))):
        raise ConflitBrouillon("reference_modifiee")
    if origines_reassignees:
        journal = _journal(profil).filter(pk__gt=donnees["curseur"]).values_list("details", flat=True)
        for details in journal.iterator():
            origines_reassignees.difference_update(_empreinte_origine(ligne) for ligne in details["avant"])
            if not origines_reassignees:
                break
        if origines_reassignees:
            raise ConflitBrouillon("reference_modifiee")

    return tuple(
        replace(i, cible=replace(i.cible, source=correspondances[i.cible.jour, i.cible.source]))
        if hasattr(i, "cible") and isinstance(i.cible.source, int) else i
        for i in intentions
    )


def _recomposer(auteur, profil, droits, lundi, donnees, intentions, maintenant):
    fuseau = timezone.get_current_timezone()
    if donnees["epoque"] != _epoque():
        raise ConflitBrouillon("epoque_modifiee")
    if donnees["comptes"] != _empreinte(_etat_comptes(auteur, profil, droits)):
        raise ConflitBrouillon("contexte_securite_modifie")

    initial = _rejouer_initial(donnees, lundi, intentions, fuseau)
    fenetre = _intervalle(*donnees["fenetre"]) if donnees["fenetre"] else None
    lignes = _charger_lignes(profil, fenetre)
    statuts_utilises = set(initial.plan.portee.statuts)
    catalogue = StatutDisponibilite.objects.in_bulk(statuts_utilises | {c.statut_id for c in lignes})
    versions = {pk: version for pk, _, version in donnees["statuts"]}
    if any(pk not in catalogue or str(catalogue[pk].version) != versions[pk] for pk in statuts_utilises):
        raise ConflitBrouillon("statut_modifie")

    moteur = CalculateurDisponibilites(
        lignes, {pk: s.actif for pk, s in catalogue.items()}, fuseau=fuseau,
        reference=datetime.fromisoformat(donnees["reference"]),
    )
    fenetres = {j.jour: j.intervalle for j in initial.jours if j.intervalle}
    courantes = {jour: moteur.portions(f) for jour, f in fenetres.items()}
    apercus_modifies = [a for a in initial.plan.apercus_jours if a.jour in initial.jours_modifies]
    for apercu in apercus_modifies:
        if _etat(apercu.avant) != _etat(courantes[apercu.jour]):
            raise ConflitBrouillon("jour_modifie", jour=apercu.jour)
    if _journal_recoupe(profil, donnees["curseur"], initial.plan.portee.ecritures):
        raise ConflitBrouillon("jour_modifie")

    adaptees = _rapprocher(profil, donnees, intentions, initial.plan.apercus_jours, fenetres, courantes)
    try:
        courant = composer_brouillon(moteur, lundi, adaptees)
    except ErreurBrouillon as erreur:
        raise ConflitBrouillon("rejeu_impossible", index=erreur.index, jour=erreur.jour) from erreur
    etat_attendu = {a.jour: _etat(a.apres) for a in apercus_modifies}
    etat_courant = {a.jour: _etat(a.apres) for a in courant.plan.apercus_jours if a.jour in courant.jours_modifies}
    if etat_attendu != etat_courant:
        raise ConflitBrouillon("effets_modifies")

    return initial, _controler_temps(courant, moteur, lundi, adaptees, maintenant)


def _controler_temps(composition, moteur, lundi, intentions, maintenant):
    plan = composition.plan
    ecoulees = {b for b in plan.bornes_modifiees if b < maintenant}
    if not ecoulees and all(p.debut >= maintenant for p in plan.intervalles_modifies):
        return plan
    erreur_temps = ConflitBrouillon("brouillon_devenu_passe", jour=maintenant.astimezone(moteur.fuseau).date())
    bornes_avant = {b for c in plan.avant for b in (c.intervalle.debut, c.intervalle.fin)}
    if (any(p.debut < maintenant for p in plan.intervalles_modifies)
            or ecoulees != {moteur.reference} or moteur.reference in bornes_avant):
        raise erreur_temps

    # B1 peut scinder une ligne en cours à l'ancienne référence, même si
    # l'effet métier commence entièrement dans le futur. Seule cette coupe
    # technique peut être décalée, après comparaison des effets exacts.
    moteur_actuel = CalculateurDisponibilites(
        moteur.creneaux, moteur.statuts, fuseau=moteur.fuseau, reference=maintenant,
    )
    try:
        actuel = composer_brouillon(moteur_actuel, lundi, intentions)
    except ErreurBrouillon as erreur:
        raise erreur_temps from erreur
    bornes = set(actuel.plan.bornes_modifiees)
    if maintenant not in bornes_avant:
        bornes.discard(maintenant)
    if (actuel.jours_modifies != composition.jours_modifies
            or actuel.plan.intervalles_modifies != plan.intervalles_modifies
            or bornes != set(plan.bornes_modifiees) - ecoulees):
        raise erreur_temps
    return actuel.plan


@_lecture_service
@transaction.atomic
def preparer_brouillon(*, auteur_id, profil_id, lundi, contexte, intentions, operation_id):
    """Vérifie le rejeu et produit une preuve de confirmation de vingt minutes."""
    auteur, profil, droits, lundi = _acces(auteur_id, profil_id, lundi)
    operation_id = _identifiant_operation(operation_id)
    donnees, actions, empreinte = _ouvrir_demande(auteur, profil, lundi, contexte, intentions)
    if _recu(auteur, profil, lundi, operation_id, empreinte=empreinte) is not None:
        raise ConflitBrouillon("operation_deja_enregistree")
    _signature(contexte, SEL_CONTEXTE, "contexte", age=DUREE_CONTEXTE)
    maintenant = en_utc(timezone.now())
    initial, _ = _recomposer(auteur, profil, droits, lundi, donnees, actions, maintenant)
    preuve = signing.dumps({"id": str(operation_id), "empreinte": empreinte}, salt=SEL_PREUVE)
    date_locale = maintenant.astimezone(timezone.get_current_timezone()).date()
    return {
        "preuve": preuve, "operation_id": str(operation_id),
        "jours": _projection(initial.jours, _historique(auteur, profil, droits), date_locale),
        "jours_modifies": [j.isoformat() for j in initial.jours_modifies],
    }


@transaction.atomic
def _confirmer_brouillon(auteur_id, profil_id, lundi, contexte, intentions, operation_id, preuve):
    auteur, profil, droits, lundi = _acces(auteur_id, profil_id, lundi)
    operation_id = _identifiant_operation(operation_id)
    donnees, actions, empreinte = _ouvrir_demande(auteur, profil, lundi, contexte, intentions)
    autorisation = _signature(preuve, SEL_PREUVE, "preuve", taille=TAILLE_PREUVE)
    if autorisation["id"] != str(operation_id):
        raise ErreurBrouillonServeur("preuve_incompatible")
    recu = _recu(auteur, profil, lundi, operation_id, empreinte=empreinte)
    if autorisation["empreinte"] != empreinte:
        raise ErreurBrouillonServeur("preuve_incompatible")
    if recu is not None:
        return recu
    _signature(contexte, SEL_CONTEXTE, "contexte", age=DUREE_CONTEXTE)
    _signature(preuve, SEL_PREUVE, "preuve", taille=TAILLE_PREUVE, age=DUREE_PREUVE)
    maintenant = en_utc(timezone.now())
    _, plan = _recomposer(auteur, profil, droits, lundi, donnees, actions, maintenant)
    return _enregistrer_plan(
        auteur, profil, OPERATION, plan, maintenant, operation_id, empreinte,
        contexte={"operation": OPERATION, "lundi": lundi.isoformat(), "operation_id": str(operation_id)},
    )


def confirmer_brouillon(*, auteur_id, profil_id, lundi, contexte, intentions, operation_id, preuve):
    try:
        return _confirmer_brouillon(auteur_id, profil_id, lundi, contexte, intentions, operation_id, preuve)
    except OperationalError as erreur:
        raise ResultatDisponibilitesIncertain(
            "Consultez le reçu ou répétez la même confirmation pour retrouver le résultat."
        ) from erreur
    except (IntegrityError, ErreurPlan, ErreurTemporelle) as erreur:
        raise ErreurBrouillonTechnique("ecriture_annulee") from erreur


@_lecture_service
def consulter_recu_brouillon(*, auteur_id, profil_id, lundi, operation_id):
    """Lecture seule. Un reçu appartenant à un autre périmètre reste invisible."""
    auteur, profil, _, lundi = _acces(auteur_id, profil_id, lundi)
    return _recu(auteur, profil, lundi, _identifiant_operation(operation_id))
