import json
from itertools import groupby

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.utils.crypto import salted_hmac
from django.db import IntegrityError, OperationalError, transaction
from django.db.models import F
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.cache import patch_vary_headers
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from . import catalogue_habilitations as cat
from .autorisations import (
    exiger_cible_operationnelle, habilitations_requete, provenance_habilitations,
    peut_consulter_annuaire, peut_gerer_fonctions, peut_gerer_qualifications,
)
from .filtres_agents import FiltresMatriceForm, SANS_CATEGORIE
from .fiches_agents import url_fiche
from .identites_matrices import homonymes, identite_agent
from .models import Competence, CompetenceAgent, FonctionAgent, ProfilAgent
from .preferences_matrices import contexte_affichage, groupe_qualification
from .qualifications import etat_affiche_qualification, LIBELLES_ETATS_QUALIFICATION, SYMBOLES_QUALIFICATIONS
from .services import fonctions_collectives as fonctions
from .services import qualifications_collectives as qualifications
from .services.agents import verifier_identifiant
from .services.competences import verifier_cible_qualification
from .services.qualifications_collectives import (
    ACTIONS, LIBELLES_CHANGEMENTS, LIMITE_OPERATIONS, PERMISSIONS, normaliser_operations,
)


class OperationQualificationsForm(forms.Form):
    competence = forms.ModelChoiceField(label="Compétence", queryset=Competence.objects.none())
    action = forms.ChoiceField(label="Action")
    date_validation = forms.DateField(
        label="Début de validité", required=False, input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )
    date_expiration = forms.DateField(
        label="Fin de validité", required=False, input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )

    def __init__(self, *args, utilisateur, competences, mode_fonctions=False, droits=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["competence"].queryset = competences
        if droits is None:
            droits = provenance_habilitations(utilisateur)
        if mode_fonctions:
            self.fields["competence"].label = "Fonction"
            del self.fields["date_validation"], self.fields["date_expiration"]
            self.fields["action"].choices = [
                (action, libelle) for action, libelle, droit in (
                    ("attribuer", "Attribuer", cat.FONCTION_AJOUT), ("retirer", "Retirer", cat.FONCTION_RETRAIT),
                ) if droit in droits
            ]
            return
        self.fields["action"].choices = [
            (action, libelle) for action, libelle in ACTIONS
            if PERMISSIONS[action] in droits
        ]

    def clean(self):
        donnees = super().clean()
        if donnees.get("action") == "modifier" and not {
            "date_validation", "date_expiration",
        }.issubset(self.data):
            raise ValidationError("Les deux champs de date doivent être transmis pour modifier les dates.")
        return donnees


def service_matrice(request, *, droits=None):
    if droits is None:
        droits = habilitations_requete(request)
    if mode_fonctions(request):
        if not peut_gerer_fonctions(request.user, droits=droits):
            raise PermissionDenied("Accès interdit.")
        return fonctions
    if not peut_gerer_qualifications(request.user, droits=droits):
        raise PermissionDenied("Accès interdit.")
    return qualifications


def mode_fonctions(request):
    return request.resolver_match.url_name.endswith("fonctions_collectives")


def construire_cellule(competence, attribution, reference, droits):
    etat = etat_affiche_qualification(attribution, reference)
    return {
        "competence": competence, "attribution": attribution,
        "code_etat": etat, "etat": LIBELLES_ETATS_QUALIFICATION[etat],
        "symbole": SYMBOLES_QUALIFICATIONS[etat],
        "basculer": droits["retirer" if attribution else "attribuer"],
        "modifier": droits["modifier"],
    }


def construire_lignes(utilisateur, profils, competences, categorie_id, effectifs):
    reference = timezone.localdate()
    droits = {action: permission in effectifs for action, permission in PERMISSIONS.items()}
    aucun_droit = dict.fromkeys(droits, False)
    attributions = {}
    for attribution in CompetenceAgent.objects.filter(
        profil__in=profils,
    ).select_related("competence__categorie").order_by(
        F("competence__categorie__ordre").asc(nulls_last=True), "competence__categorie__nom",
        "competence__categorie_id", "competence__nom", "competence_id",
    ):
        attributions.setdefault(attribution.profil_id, {})[attribution.competence_id] = attribution

    for profil in profils:
        try:
            verifier_cible_qualification(utilisateur, profil)
        except PermissionDenied:
            selectionnable = False
        else:
            selectionnable = True

        par_competence = attributions.get(profil.pk, {})
        yield {
            "profil": profil,
            "selectionnable": selectionnable,
            "cellules": [
                construire_cellule(
                    competence, par_competence.get(competence.pk), reference,
                    droits if selectionnable else aucun_droit,
                )
                for competence in competences
            ],
            "archives": [
                attribution for attribution in par_competence.values()
                if not attribution.competence.active
                and (categorie_id == "" or attribution.competence.categorie_id == categorie_id)
            ],
        }


def construire_lignes_fonctions(profils, colonnes, droits):
    for profil in profils:
        try:
            exiger_cible_operationnelle(profil.utilisateur)
        except PermissionDenied:
            selectionnable = False
        else:
            selectionnable = True
        associees = {fonction.pk for fonction in profil.fonctions.all()}
        cellules = []
        for fonction in colonnes:
            attribuee = fonction.pk in associees
            code = "archivee" if not fonction.active and attribuee else "valide" if attribuee else "non_attribuee"
            cellules.append({
                "competence": fonction, "attribution": attribuee, "code_etat": code,
                "etat": {"archivee": "Attribuée (archivée)", "valide": "Attribuée",
                         "non_attribuee": "Non attribuée"}[code],
                "symbole": SYMBOLES_QUALIFICATIONS[code],
                "basculer": selectionnable and (
                    cat.FONCTION_RETRAIT in droits if attribuee else fonction.active and cat.FONCTION_AJOUT in droits
                ),
            })
        yield {"profil": profil, "selectionnable": selectionnable, "cellules": cellules}


def verifier_visibilite(lot, profils, competences):
    ids_profils = {operation["profil_id"] for operation in lot}
    ids_competences = {operation["competence_id"] for operation in lot}
    if (profils.filter(pk__in=ids_profils).count() != len(ids_profils)
            or competences.filter(pk__in=ids_competences).count() != len(ids_competences)):
        raise ValidationError("Sélectionnez uniquement des agents et compétences affichés dans la matrice.")


def objet_json_sans_doublons(paires):
    objet = dict(paires)
    if len(objet) != len(paires):
        raise ValueError("Champ répété.")
    return objet


def presenter_previsualisation(request, identifiant, apercu, *, fonctions=None):
    fonctions = mode_fonctions(request) if fonctions is None else fonctions
    route = "fonctions_collectives" if fonctions else "qualifications_collectives"
    return render(request, "planning/previsualisation_qualifications.html", {
        **apercu, "identifiant": identifiant, "mode_fonctions": fonctions,
        "route_confirmer": "confirmer_" + route,
        "route_reprendre": "reprendre_" + route,
        "route_annuler": "annuler_" + route,
        "cle_brouillon": cle_brouillon(request, route),
    })


def cle_brouillon(request, route=None):
    return salted_hmac(
        "dispo.brouillon.matrice", f"{request.session.session_key}:{route or route_matrice(request)}",
    ).hexdigest()


def lier_fiches(request, lignes, droits, filtres):
    rubrique = "fonctions" if mode_fonctions(request) else "qualifications"
    peut_consulter = peut_consulter_annuaire(request.user, droits=droits)
    peut_lire_inactifs = cat.CONSULTER in droits or cat.CONSULTER_QUALIFICATIONS in droits
    retour = {"matrice": rubrique, "retour_matrice": filtres.data.urlencode()}
    ambigus = homonymes()
    for ligne in lignes:
        profil = ligne["profil"]
        ligne["identite"] = identite_agent(
            profil, ambigus, marques=() if ligne["selectionnable"] else ("Protégé",),
        )
        if (peut_consulter and ligne["selectionnable"]
                and (profil.utilisateur.is_active or peut_lire_inactifs)):
            ligne["url_fiche"] = url_fiche(request, profil, rubrique=rubrique, navigation=retour)
        yield ligne


def groupes_catalogue(catalogue, en_fonctions):
    """Catalogue actif complet, sans tenir compte des filtres de la page."""
    if en_fonctions:
        return [("fonctions", "Fonctions", [(f.pk, f.nom if f.active else f"{f.nom} (archivée)") for f in catalogue])]
    groupes = {}
    for competence in catalogue:
        if competence.active:
            cle = groupe_qualification(competence.categorie_id)
            groupes.setdefault(cle, (cle, competence.libelle_categorie, []))[2].append((competence.pk, competence.nom))
    return list(groupes.values())


def afficher_matrice(request, *, erreur=None, reprise=None):
    droits = habilitations_requete(request)
    service = service_matrice(request, droits=droits)
    en_fonctions = service is fonctions
    competences = FonctionAgent.objects.all() if en_fonctions else Competence.objects.filter(active=True)
    catalogue = list(FonctionAgent.objects.order_by("nom", "pk") if en_fonctions else Competence.objects.select_related("categorie"))
    categories = {} if en_fonctions else {
        str(c.categorie_id) if c.categorie_id else SANS_CATEGORIE: c.libelle_categorie for c in catalogue
    }
    filtres = FiltresMatriceForm(
        request.GET, categories=categories, mode_fonctions=en_fonctions,
    )
    profils = filtres.filtrer(ProfilAgent.objects.select_related("utilisateur", "grade"))
    categorie_id = filtres.cleaned_data.get("categorie", "")
    if categorie_id != "":
        competences = competences.filter(categorie_id=categorie_id)
    qualification = filtres.cleaned_data.get("qualification")
    if qualification:
        competences = competences.filter(pk=qualification.pk)

    preparation = request.method == "POST" and erreur is None and reprise is None
    lot_transmis = preparation and "lot" in request.POST
    lot_initial = []
    operation = OperationQualificationsForm(
        request.POST if preparation and not lot_transmis else None,
        utilisateur=request.user, competences=competences, mode_fonctions=en_fonctions, droits=droits,
    )
    if reprise is not None:
        if not filtres.is_valid():
            raise ValidationError("Les filtres ne permettent pas de reprendre cette prévisualisation.")
        verifier_visibilite(reprise, profils, competences)
        lot_initial = reprise
    elif lot_transmis:
        try:
            champs_collectifs = {"agents", "competence", "action", "date_validation", "date_expiration"}
            if (not filtres.is_valid() or len(request.POST.getlist("lot")) != 1
                    or champs_collectifs.intersection(request.POST)):
                raise ValidationError("Lot ou filtres invalides.")
            try:
                operations = json.loads(request.POST["lot"], object_pairs_hook=objet_json_sans_doublons)
            except (ValueError, RecursionError) as exception:
                raise ValidationError("Lot invalide.") from exception
            lot_initial = normaliser_operations(operations, fonctions=en_fonctions)
            with transaction.atomic():
                verifier_visibilite(lot_initial, profils, competences)
                identifiant, apercu = service.preparer_lot(auteur_id=request.user.pk, operations=lot_initial)
            return presenter_previsualisation(request, identifiant, apercu)
        except ValidationError as exception:
            erreur = " ".join(exception.messages)
        except (IntegrityError, OperationalError):
            erreur = "La base est occupée. Réessayez de prévisualiser le lot."
    elif preparation:
        try:
            with transaction.atomic():
                if operation.is_valid() and filtres.is_valid():
                    ids = {
                        verifier_identifiant(valeur) for valeur in request.POST.getlist("agents")
                    }
                    selection = list(profils.filter(pk__in=ids).values_list("pk", flat=True))
                    if not ids or len(selection) != len(ids):
                        raise ValidationError("Sélectionnez uniquement des agents affichés dans la matrice.")
                    donnees = operation.cleaned_data
                    action = donnees["action"]
                    identifiant, apercu = service.preparer_lot(
                        auteur_id=request.user.pk, operations=[
                            {"profil_id": pk, "competence_id": donnees["competence"].pk, "action": action,
                             "date_validation": donnees.get("date_validation") if action != "retirer" else None,
                             "date_expiration": donnees.get("date_expiration") if action != "retirer" else None}
                            for pk in selection
                        ],
                    )
                    return presenter_previsualisation(request, identifiant, apercu)
        except ValidationError as exception:
            operation.add_error(None, exception)

    if en_fonctions:
        colonnes = catalogue
        profils = list(profils.prefetch_related("fonctions"))
        groupes = [("Fonctions", colonnes)] if colonnes else []
        lignes = construire_lignes_fonctions(profils, colonnes, droits)
    else:
        colonnes = [
            element for element in catalogue if element.active
            and (categorie_id == "" or element.categorie_id == categorie_id)
            and (not qualification or element.pk == qualification.pk)
        ]
        groupes = []
        for _, groupe in groupby(colonnes, key=lambda c: c.categorie_id):
            qualifications_groupees = list(groupe)
            groupes.append((qualifications_groupees[0].libelle_categorie, qualifications_groupees))
        lignes = construire_lignes(request.user, list(profils), colonnes, categorie_id, droits)
    # Les identifiants SQLite peuvent dépasser la précision numérique de JavaScript.
    lot_initial = [
        {**element, "profil_id": str(element["profil_id"]), "competence_id": str(element["competence_id"])}
        for element in lot_initial
    ]
    lignes = list(lier_fiches(request, lignes, droits, filtres))
    fragment = request.method == "GET" and request.headers.get("X-Dispo-Resultats") == "1"
    reponse = render(request, "planning/_resultats_matrice.html" if fragment else "planning/qualifications_collectives.html", {
        "filtres": filtres, "operation": operation, "groupes": groupes,
        "lignes": lignes, "mode_fonctions": en_fonctions, "fragment_matrice": fragment,
        "deux_lignes": not en_fonctions and bool(groupes),
        "route_matrice": route_matrice(request),
        "legende": [
            (code, symbole, LIBELLES_ETATS_QUALIFICATION[code])
            for code, symbole in SYMBOLES_QUALIFICATIONS.items()
        ],
        "lot_initial": lot_initial, "url_matrice": url_matrice(request),
        "limite_operations": LIMITE_OPERATIONS,
        "nombre_colonnes": len(colonnes) + (5 if en_fonctions else 6), "erreur": erreur,
        "cle_brouillon": cle_brouillon(request),
        **({} if fragment else contexte_affichage(
            request, "fonctions" if en_fonctions else "qualifications", groupes_catalogue(catalogue, en_fonctions),
        )),
    }, status=400 if erreur or (fragment and not filtres.is_valid()) else 200)
    patch_vary_headers(reponse, ["X-Dispo-Resultats"])
    if fragment:
        reponse["X-Dispo-Resultats"] = "1"
    return reponse


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def qualifications_collectives(request):
    try:
        return afficher_matrice(request)
    except (IntegrityError, OperationalError):
        return afficher_matrice(
            request, erreur="La base est occupée. Renouvelez la prévisualisation.",
        )


def route_matrice(request, prefixe=""):
    return prefixe + ("fonctions_collectives" if mode_fonctions(request) else "qualifications_collectives")


def url_matrice(request):
    url = reverse(route_matrice(request))
    requete = request.GET.urlencode()
    return f"{url}?{requete}" if requete else url


@login_required
@never_cache
@require_POST
def reprendre_qualifications_collectives(request, identifiant):
    service = service_matrice(request)
    try:
        with transaction.atomic():
            reprise = service.reprendre_previsualisation(auteur_id=request.user.pk, identifiant=identifiant)
            return afficher_matrice(request, reprise=reprise)
    except ValidationError as erreur:
        return afficher_matrice(request, erreur=" ".join(erreur.messages))
    except (IntegrityError, OperationalError):
        return afficher_matrice(request, erreur="La base est occupée. Réessayez de reprendre le lot.")


@login_required
@never_cache
@require_POST
def confirmer_qualifications_collectives(request, identifiant):
    service = service_matrice(request)
    try:
        bilan = service.confirmer_previsualisation(
            auteur_id=request.user.pk, identifiant=identifiant,
            confirmation=request.POST.get("confirmation") == "oui",
            confirmation_retraits=request.POST.get("confirmation_retraits") == "oui",
            **({"confirmation_personnelle": request.POST.get("confirmation_personnelle") == "oui"}
               if service is qualifications else {}),

        )
    except ValidationError as erreur:
        return afficher_matrice(request, erreur=" ".join(erreur.messages))
    except (IntegrityError, OperationalError):
        return afficher_matrice(
            request, erreur="La base est occupée. Renouvelez la prévisualisation.",
        )
    messages.success(request, " · ".join(
        f"{libelle} ({bilan[cle]})" for cle, libelle in (fonctions.LIBELLES if service is fonctions else LIBELLES_CHANGEMENTS).items()
    ))
    return redirect(url_matrice(request))


@login_required
@never_cache
@require_POST
def annuler_qualifications_collectives(request, identifiant):
    service = service_matrice(request)
    try:
        annulee = service.annuler_previsualisation(auteur_id=request.user.pk, identifiant=identifiant)
    except (IntegrityError, OperationalError):
        return afficher_matrice(request, erreur="La base est occupée. L’annulation n’a pas abouti.")
    if annulee:
        messages.info(request, "Prévisualisation annulée.")
    return redirect(url_matrice(request))
