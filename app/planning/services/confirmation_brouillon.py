"""Contexte et confirmation serveur du brouillon de disponibilités C5.1."""

from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta
from functools import wraps
from zoneinfo import ZoneInfo

from django.core import signing
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, OperationalError, connection, transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .. import catalogue_habilitations as cat
from ..autorisations import peut_consulter_planning, provenance_habilitations
from ..frise_civile import couleur_texte_evenement
from ..models import Disponibilite, EpoqueDisponibilites, RecuDisponibilite, StatutDisponibilite
from .agents import charger_auteur
from .brouillon_disponibilites import MAX_LIGNES, ErreurBrouillon, composer_brouillon, reprendre_intentions
from .disponibilites import CalculateurDisponibilites, Creneau, ErreurPlan
from .ecritures_disponibilites import (
    DUREE_PREUVE, ResultatDisponibilitesIncertain, _autoriser_ecriture, _creneau, _empreinte, _fenetres_recoupees,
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
    statuts = tuple(StatutDisponibilite.objects.order_by("pk")[:MAX_STATUTS + 1])
    if len(statuts) > MAX_STATUTS:
        raise ErreurBrouillonServeur("catalogue_trop_volumineux")
    return tuple(s for s in statuts if s.actif or s.pk in visibles)


def _projection(jours, historique, aujourd_hui):
    resultat = []
    for jour in jours:
        visible = historique or jour.jour >= aujourd_hui
        resultat.append({
            "jour": jour.jour.isoformat(),
            "intervalle": _paire(jour.intervalle) if jour.intervalle else None,
            "visible": visible,
            "fragments": [
                {**serialiser_fragment(f), **({"debut_mobile": True} if f in jour.debuts_mobiles else {})}
                for f in jour.fragments
            ] if visible else [],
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


@contextmanager
def _transaction_lecture():
    """Un seul instantané SQLite, sans réserver le verrou d'écriture."""
    connection.ensure_connection()
    mode = connection.transaction_mode
    try:
        connection.transaction_mode = None
        with transaction.atomic():
            yield
    finally:
        connection.transaction_mode = mode


def _capturer(auteur, profil, droits, lundi, maintenant):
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
        "statuts": [[s.pk, s.actif, str(s.version)] for s in catalogue],
        "comptes": _empreinte(_etat_comptes(auteur, profil, droits)),
        "epoque": _epoque(), "curseur": _journal(profil).order_by("-pk").values_list("pk", flat=True).first() or 0,
    }
    return donnees, lignes, catalogue


def _instantane(auteur, profil, droits, lundi, donnees, lignes, catalogue):
    fuseau = ZoneInfo(donnees["fuseau"])
    maintenant = datetime.fromisoformat(donnees["reference"])
    contexte = signing.dumps(donnees, salt=SEL_CONTEXTE, compress=True)
    if len(contexte) > TAILLE_CONTEXTE:
        raise ErreurBrouillonServeur("contexte_trop_volumineux")
    moteur = CalculateurDisponibilites(
        lignes, {pk: actif for pk, actif, _ in donnees["statuts"]}, fuseau=fuseau, reference=maintenant,
    )
    resultat = composer_brouillon(moteur, lundi, ())
    return {
        "contexte": contexte, "reference": maintenant.isoformat(), "fuseau": str(fuseau), "lundi": lundi.isoformat(),
        "jours": _projection(resultat.jours, _historique(auteur, profil, droits), maintenant.astimezone(fuseau).date()),
        "statuts": [{
            "id": str(s.pk), "code": s.code, "libelle": s.libelle, "actif": s.actif, "mobilisable": s.mobilisable,
            "systeme": s.est_systeme, "couleur": s.couleur_affichage, "texte": couleur_texte_evenement(s.couleur_affichage),
        } for s in catalogue],
    }


@_lecture_service
@_transaction_lecture()
def ouvrir_brouillon(*, auteur_id, profil_id, lundi):
    """Capture la projection autorisée et sa provenance dans un contexte signé."""
    auteur, profil, droits, lundi = _acces(auteur_id, profil_id, lundi)
    instantane = _capturer(auteur, profil, droits, lundi, en_utc(timezone.now()))
    return _instantane(auteur, profil, droits, lundi, *instantane)


def _lire_contexte(auteur, profil, lundi, contexte):
    donnees = _signature(contexte, SEL_CONTEXTE, "contexte")
    if (donnees["auteur"], donnees["profil"], donnees["lundi"]) != (auteur.pk, profil.pk, lundi.isoformat()):
        raise PermissionDenied
    return donnees


def _ouvrir_demande(auteur, profil, lundi, contexte, representation):
    donnees = _lire_contexte(auteur, profil, lundi, contexte)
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


def _calculateur(donnees, fuseau):
    lignes = tuple(Creneau(_intervalle(d, f), statut, pk) for pk, statut, d, f in donnees["lignes"])
    return CalculateurDisponibilites(
        lignes, {pk: actif for pk, actif, _ in donnees["statuts"]}, fuseau=fuseau,
        reference=datetime.fromisoformat(donnees["reference"]),
    )


def _rejouer_initial(donnees, lundi, intentions, fuseau):
    try:
        return composer_brouillon(_calculateur(donnees, fuseau), lundi, intentions)
    except ErreurBrouillon as erreur:
        raise ErreurBrouillonServeur(erreur.code, index=erreur.index, jour=erreur.jour) from erreur


def _correspondance(origine, courantes):
    """Une correspondance porte sur toute la portion civile de la source."""
    correspondances = [c for c in courantes if (c.intervalle, c.statut_id) == (origine.intervalle, origine.statut_id)]
    if len(correspondances) != 1:
        raise ConflitBrouillon("reference_modifiee")
    return correspondances[0].pk


def _rapprocher_sources(profil, donnees, sources, apercus, fenetres, courantes):
    jour_origines = {a.jour: {c.pk: c for c in a.avant} for a in apercus}
    correspondances = {}
    jours_reassignes = set()
    origines_reassignees = set()
    multijours = dict(donnees["multijours"])
    for jour, source in sorted(sources):
        origine = jour_origines[jour].get(source)
        if origine is None:
            raise ConflitBrouillon("reference_modifiee", jour=jour)
        try:
            pk = _correspondance(origine, courantes[jour])
        except ConflitBrouillon as erreur:
            raise ConflitBrouillon(erreur.code, jour=jour) from erreur
        correspondances[jour, source] = pk
        if pk != source:
            if source not in multijours:
                raise ConflitBrouillon("reference_modifiee", jour=jour)
            jours_reassignes.add(jour)
            origines_reassignees.add(multijours[source])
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
    return correspondances


def _rapprocher(profil, donnees, intentions, apercus, fenetres, courantes):
    sources = {(i.cible.jour, i.cible.source) for i in intentions
               if hasattr(i, "cible") and isinstance(i.cible.source, int)}
    correspondances = _rapprocher_sources(profil, donnees, sources, apercus, fenetres, courantes)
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
    if plan.sans_effet or maintenant == moteur.reference:
        return plan

    erreur_temps = ConflitBrouillon("brouillon_devenu_passe", jour=maintenant.astimezone(moteur.fuseau).date())
    moteur_actuel = CalculateurDisponibilites(
        moteur.creneaux, moteur.statuts, fuseau=moteur.fuseau, reference=maintenant,
    )
    try:
        actuel = composer_brouillon(moteur, lundi, intentions, calculateur_effectif=moteur_actuel)
    except ErreurBrouillon as erreur:
        raise erreur_temps from erreur
    if (set(actuel.jours_modifies) - set(composition.jours_modifies)
            or any(b < maintenant for b in actuel.plan.bornes_modifiees)
            or any(p.debut < maintenant for p in actuel.plan.intervalles_modifies)):
        raise erreur_temps
    return actuel.plan


def _jours_distants(profil, donnees, avant, ancien, courant):
    conflits = set()
    fenetres = {vue.jour: vue.intervalle for vue in avant if vue.intervalle}
    for vue in avant:
        fenetre = fenetres.get(vue.jour)
        if fenetre and _etat(ancien.portions(fenetre)) != _etat(courant.portions(fenetre)):
            conflits.add(vue.jour)
    jours_par_fenetre = {fenetre: jour for jour, fenetre in fenetres.items()}
    for details in _journal(profil).filter(pk__gt=donnees["curseur"]).values_list("details", flat=True).iterator():
        conflits.update(jours_par_fenetre[f] for f in _fenetres_recoupees(details, jours_par_fenetre))
    return conflits


def _references_reprise(profil, donnees, avant, actuel, conflits):
    fenetres = {vue.jour: vue.intervalle for vue in avant.jours if vue.intervalle}
    correspondances = {}
    for apercu in avant.plan.apercus_jours:
        jour = apercu.jour
        if jour in conflits or jour not in fenetres:
            continue
        courantes = actuel.portions(fenetres[jour])
        sources = {(jour, a.pk) for a, b in zip(apercu.avant, courantes, strict=True) if a.pk != b.pk}
        if not sources:
            continue
        try:
            correspondances.update(_rapprocher_sources(
                profil, donnees, sources, (apercu,), fenetres, {jour: courantes},
            ))
        except ConflitBrouillon:
            # La reprise garde les autres jours. Celui-ci ne peut pas être
            # rejoué dès qu'une provenance physique reste indémontrable.
            conflits.add(jour)
    return correspondances


def _probleme(erreur):
    resultat = {"code": erreur.code}
    if erreur.jour is not None:
        resultat["jour"] = erreur.jour.isoformat()
    if erreur.index is not None:
        resultat["index"] = erreur.index
    return resultat


def _representer_reprise(bruts, actions):
    resultat = []
    for brut in bruts:
        action = actions.get(uuid(brut["id"]))
        if action is None:
            continue
        representee = brut.copy()
        if hasattr(action, "cible"):
            cible = serialiser_fragment(action.cible)
            representee["cible"] = {**cible, "source": str(cible["source"]), "statut": str(cible["statut"])}
        if hasattr(action, "statut_id") and action.statut_id is not None:
            representee["statut"] = str(action.statut_id)
        if hasattr(action, "debut") and action.debut is not None:
            debut = action.debut
            representee["debut"] = [debut.horaire.strftime("%H:%M")]
            if debut.occurrence:
                representee["debut"].append(debut.occurrence)
        resultat.append(representee)
    return resultat


@_lecture_service
@_transaction_lecture()
def synchroniser_brouillon(*, auteur_id, profil_id, lundi, contexte, intentions, index, mode):
    """Consultation et proposition de reprise. Aucune preuve ni écriture."""
    auteur, profil, droits, lundi = _acces(auteur_id, profil_id, lundi)
    donnees = _lire_contexte(auteur, profil, lundi, contexte)
    bruts, actions = lire_intentions(intentions, lundi, ZoneInfo(donnees["fuseau"]))
    if not 0 <= index <= len(actions):
        raise ErreurBrouillonServeur("intentions_invalides")
    maintenant = en_utc(timezone.now())
    frais, lignes, catalogue = _capturer(auteur, profil, droits, lundi, maintenant)
    if donnees["comptes"] != frais["comptes"]:
        raise ConflitBrouillon("contexte_securite_modifie")
    if donnees["epoque"] != frais["epoque"]:
        raise ConflitBrouillon("epoque_modifiee")

    fuseau = ZoneInfo(frais["fuseau"])
    ancien, actuel = _calculateur(donnees, fuseau), _calculateur(frais, fuseau)
    avant = _rejouer_initial(donnees, lundi, (), fuseau)
    conflits = _jours_distants(profil, donnees, avant.jours, ancien, actuel)
    correspondances = _references_reprise(profil, donnees, avant, actuel, conflits) if mode == "reprendre" else {}
    resultat = _instantane(auteur, profil, droits, lundi, frais, lignes, catalogue)
    resultat["jours_distants"] = [j.isoformat() for j in sorted(conflits)]
    if mode == "consulter":
        try:
            _signature(contexte, SEL_CONTEXTE, "contexte", age=DUREE_CONTEXTE)
            if index:
                _recomposer(auteur, profil, droits, lundi, donnees, actions[:index], maintenant)
        except (ConflitBrouillon, ExpirationBrouillon) as erreur:
            resultat["probleme"] = _probleme(erreur)
        return resultat

    # L'ancien jeton vérifié sert uniquement à contrôler les références,
    # versions et traces ABA. Seul l'instantané frais pourra être confirmé.
    initial = _rejouer_initial(donnees, lundi, actions, fuseau)
    versions = {pk: version for pk, _, version in frais["statuts"]}
    versions_avant = {pk: version for pk, _, version in donnees["statuts"]}
    statuts_modifies = {pk for pk in initial.plan.portee.statuts if versions.get(pk) != versions_avant[pk]}
    jours_statuts_modifies = {
        vue.jour for vue in initial.plan.apercus_jours
        if any(c.statut_id in statuts_modifies for c in (*vue.avant, *vue.apres))
    }
    for action in actions:
        cible = getattr(action, "cible", None)
        if getattr(action, "statut_id", None) in statuts_modifies or cible and cible.statut_id in statuts_modifies:
            jours_statuts_modifies.add(getattr(action, "jour", None) or cible.jour)
            if cible:
                jours_statuts_modifies.add(cible.jour)
    reprises, ajustements = reprendre_intentions(
        ancien, actuel, lundi, actions,
        problemes_jours={**dict.fromkeys(conflits, "jour_modifie"), **dict.fromkeys(jours_statuts_modifies, "statut_modifie")},
        correspondances=correspondances,
    )
    index_repris = sum(a.id in reprises for a in actions[:index])
    projection = composer_brouillon(actuel, lundi, tuple(reprises.values())[:index_repris])
    resultat["reprise"] = {
        "intentions": _representer_reprise(bruts, reprises), "index": index_repris, "ajustements": ajustements,
        "jours": _projection(projection.jours, _historique(auteur, profil, droits), maintenant.astimezone(fuseau).date()),
        "jours_modifies": [j.isoformat() for j in projection.jours_modifies],
    }
    return resultat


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
        "reference": donnees["reference"],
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
