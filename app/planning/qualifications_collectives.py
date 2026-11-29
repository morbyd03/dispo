import json
from itertools import groupby

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import OperationalError, transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from .autorisations import peut_gerer_qualifications
from .filtres_agents import FiltresMatriceForm
from .models import Competence, CompetenceAgent, ProfilAgent
from .qualifications import etat_affiche_qualification, LIBELLES_ETATS_QUALIFICATION
from .services.agents import verifier_identifiant
from .services.competences import verifier_cible_qualification
from .services.qualifications_collectives import (
    ACTIONS, LIBELLES_CHANGEMENTS, LIMITE_OPERATIONS, PERMISSIONS, annuler_previsualisation,
    confirmer_previsualisation, normaliser_operations, preparer_lot,
    preparer_previsualisation, reprendre_previsualisation,
)


SYMBOLES_QUALIFICATIONS = {
    "non_attribuee": "–",
    "valide": "✓",
    "expiration_proche": "⚠",
    "expiree": "!",
    "future": "◷",
    "archivee": "🔒",
}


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

    def __init__(self, *args, utilisateur, competences, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["competence"].queryset = competences
        self.fields["action"].choices = [
            (action, libelle) for action, libelle in ACTIONS
            if utilisateur.has_perm(PERMISSIONS[action])
        ]

    def clean(self):
        donnees = super().clean()
        if donnees.get("action") == "modifier" and not {
            "date_validation", "date_expiration",
        }.issubset(self.data):
            raise ValidationError("Les deux champs de date doivent être transmis pour modifier les dates.")
        return donnees


def exiger_acces_matrice(utilisateur):
    if not peut_gerer_qualifications(utilisateur):
        raise PermissionDenied("Accès interdit.")


def construire_cellule(competence, attribution, reference, droits):
    etat = etat_affiche_qualification(attribution, reference)
    return {
        "competence": competence, "attribution": attribution,
        "code_etat": etat, "etat": LIBELLES_ETATS_QUALIFICATION[etat],
        "symbole": SYMBOLES_QUALIFICATIONS[etat],
        "basculer": droits["retirer" if attribution else "attribuer"],
        "modifier": droits["modifier"],
    }


def construire_lignes(utilisateur, profils, competences, categorie):
    reference = timezone.localdate()
    droits = {action: utilisateur.has_perm(permission) for action, permission in PERMISSIONS.items()}
    aucun_droit = dict.fromkeys(droits, False)
    attributions = {}
    for attribution in CompetenceAgent.objects.filter(
        profil__in=profils,
    ).select_related("competence").order_by("competence__categorie", "competence__nom"):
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
                and (categorie is None or attribution.competence.categorie == categorie)
            ],
        }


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


def presenter_previsualisation(request, identifiant, apercu):
    return render(request, "planning/previsualisation_qualifications.html", {
        **apercu, "identifiant": identifiant,
    })


def afficher_matrice(request, *, erreur=None, reprise=None):
    catalogue = list(Competence.objects.all())
    filtres = FiltresMatriceForm(
        request.GET, categories=dict.fromkeys(competence.categorie for competence in catalogue),
    )
    profils = filtres.filtrer(ProfilAgent.objects.select_related("utilisateur", "grade"))
    filtre_categorie = filtres.cleaned_data.get("categorie")
    categorie = filtre_categorie.split(":", 1)[1] if filtre_categorie else None
    competences = Competence.objects.filter(active=True)
    if categorie is not None:
        competences = competences.filter(categorie=categorie)

    preparation = request.method == "POST" and erreur is None and reprise is None
    lot_transmis = preparation and "lot" in request.POST
    lot_initial = []
    operation = OperationQualificationsForm(
        request.POST if preparation and not lot_transmis else None,
        utilisateur=request.user, competences=competences,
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
            lot_initial = normaliser_operations(operations)
            with transaction.atomic():
                verifier_visibilite(lot_initial, profils, competences)
                identifiant, apercu = preparer_lot(auteur_id=request.user.pk, operations=lot_initial)
            return presenter_previsualisation(request, identifiant, apercu)
        except ValidationError as exception:
            erreur = " ".join(exception.messages)
        except OperationalError:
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
                    identifiant, apercu = preparer_previsualisation(
                        auteur_id=request.user.pk, profils=selection, competence_id=donnees["competence"].pk,
                        action=donnees["action"],
                        date_validation=donnees["date_validation"] if donnees["action"] != "retirer" else None,
                        date_expiration=donnees["date_expiration"] if donnees["action"] != "retirer" else None,
                    )
                    return presenter_previsualisation(request, identifiant, apercu)
        except ValidationError as exception:
            operation.add_error(None, exception)

    colonnes = [competence for competence in catalogue if competence.active
                and (categorie is None or competence.categorie == categorie)]
    groupes = [(nom, list(groupe)) for nom, groupe in groupby(colonnes, key=lambda c: c.categorie)]
    profils = list(profils.prefetch_related("utilisateur__groups", "utilisateur__user_permissions"))
    # Les identifiants SQLite peuvent dépasser la précision numérique de JavaScript.
    lot_initial = [
        {**element, "profil_id": str(element["profil_id"]), "competence_id": str(element["competence_id"])}
        for element in lot_initial
    ]
    return render(request, "planning/qualifications_collectives.html", {
        "filtres": filtres, "operation": operation, "groupes": groupes,
        "lignes": list(construire_lignes(request.user, profils, colonnes, categorie)),
        "legende": [
            (code, symbole, LIBELLES_ETATS_QUALIFICATION[code])
            for code, symbole in SYMBOLES_QUALIFICATIONS.items()
        ],
        "lot_initial": lot_initial, "url_matrice": url_matrice(request),
        "limite_operations": LIMITE_OPERATIONS,
        "nombre_colonnes": len(colonnes) + 2, "erreur": erreur,
    }, status=400 if erreur else 200)


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def qualifications_collectives(request):
    exiger_acces_matrice(request.user)
    try:
        return afficher_matrice(request)
    except OperationalError:
        return afficher_matrice(
            request, erreur="La base est occupée. Renouvelez la prévisualisation.",
        )


def url_matrice(request):
    url = reverse("qualifications_collectives")
    requete = request.GET.urlencode()
    return f"{url}?{requete}" if requete else url


@login_required
@never_cache
@require_POST
def reprendre_qualifications_collectives(request, identifiant):
    exiger_acces_matrice(request.user)
    try:
        with transaction.atomic():
            reprise = reprendre_previsualisation(auteur_id=request.user.pk, identifiant=identifiant)
            return afficher_matrice(request, reprise=reprise)
    except ValidationError as erreur:
        return afficher_matrice(request, erreur=" ".join(erreur.messages))
    except OperationalError:
        return afficher_matrice(request, erreur="La base est occupée. Réessayez de reprendre le lot.")


@login_required
@never_cache
@require_POST
def confirmer_qualifications_collectives(request, identifiant):
    exiger_acces_matrice(request.user)
    try:
        bilan = confirmer_previsualisation(
            auteur_id=request.user.pk, identifiant=identifiant,
            confirmation=request.POST.get("confirmation") == "oui",
            confirmation_retraits=request.POST.get("confirmation_retraits") == "oui",
        )
    except ValidationError as erreur:
        return afficher_matrice(request, erreur=" ".join(erreur.messages))
    except OperationalError:
        return afficher_matrice(
            request, erreur="La base est occupée. Renouvelez la prévisualisation.",
        )
    messages.success(request, " · ".join(
        f"{libelle} ({bilan[cle]})" for cle, libelle in LIBELLES_CHANGEMENTS.items()
    ))
    return redirect(url_matrice(request))


@login_required
@never_cache
@require_POST
def annuler_qualifications_collectives(request, identifiant):
    exiger_acces_matrice(request.user)
    try:
        annulee = annuler_previsualisation(auteur_id=request.user.pk, identifiant=identifiant)
    except OperationalError:
        return afficher_matrice(request, erreur="La base est occupée. L’annulation n’a pas abouti.")
    if annulee:
        messages.info(request, "Prévisualisation annulée.")
    return redirect(url_matrice(request))
