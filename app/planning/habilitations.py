from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import IntegrityError, OperationalError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_variables
from django.views.decorators.http import require_http_methods, require_POST

from . import catalogue_habilitations as cat
from .autorisations import ADMINISTRATION, exiger_administrateur_dispo, exiger_cible_operationnelle, habilitations_requete
from .fiches_agents import afficher_fiche, chargement_fiches, parametres_retour, url_fiche
from .models import ProfilAgent, ProfilHabilitation
from .securite_sessions import actualiser_utilisateur_session
from .securite_vues import reponse_conflit_securite
from .services import droits


LIBELLES = {cle: droit.libelle for cle, droit in cat.CATALOGUE.items()}
LIBELLES[ADMINISTRATION] = "Administrer les habilitations Dispo"


def choix_catalogue():
    return [
        (domaine, [(cle, droit.libelle) for cle, droit in cat.CATALOGUE.items() if droit.domaine == domaine])
        for domaine in dict.fromkeys(droit.domaine for droit in cat.CATALOGUE.values())
    ]


class HabilitationsAgentForm(forms.Form):
    administrateur_dispo = forms.BooleanField(label="Administrateur Dispo", required=False)
    profils = forms.ModelMultipleChoiceField(
        queryset=ProfilHabilitation.objects.none(), required=False, widget=forms.CheckboxSelectMultiple,
    )
    delegations = forms.MultipleChoiceField(
        label="Habilitations individuelles", required=False, widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, agent, **kwargs):
        initial = droits.etat_droits_agent(agent.utilisateur)
        super().__init__(*args, initial=initial, **kwargs)
        self.fields["delegations"].choices = choix_catalogue()
        self.fields["profils"].queryset = (
            ProfilHabilitation.objects.filter(archive=False)
            | ProfilHabilitation.objects.filter(pk__in=initial["profils"])
        )
        self.fields["profils"].label_from_instance = lambda p: f"{p.nom} (archivé)" if p.archive else p.nom

    def operation(self, agent):
        return {
            "type": "agent", "agent": agent.pk, **self.cleaned_data,
            "profils": sorted(p.pk for p in self.cleaned_data["profils"]),
        }

    def groupes_delegations(self):
        widgets = iter(self["delegations"].subwidgets)
        return [
            (domaine, [next(widgets) for _ in choix])
            for domaine, choix in self.fields["delegations"].choices
        ]


class ProfilHabilitationForm(forms.Form):
    nom = forms.CharField(max_length=150)
    description = forms.CharField(max_length=1000, widget=forms.Textarea(attrs={"rows": 3}), required=False)
    droits = forms.MultipleChoiceField(
        label="Habilitations", required=False, widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["droits"].choices = choix_catalogue()


class AttributionProfilForm(forms.Form):
    agents = forms.ModelMultipleChoiceField(queryset=ProfilAgent.objects.none(), widget=forms.CheckboxSelectMultiple)
    action = forms.ChoiceField(choices=(("attribuer", "Attribuer"), ("retirer", "Retirer")))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["agents"].queryset = ProfilAgent.objects.filter(
            utilisateur__is_staff=False, utilisateur__is_superuser=False,
        ).select_related("utilisateur").order_by("utilisateur__last_name", "utilisateur__first_name")


@sensitive_variables("brouillon")
def afficher_apercu(request, brouillon, apercu):
    consequences, avant, apres = apercu
    presentes = []
    for ligne in consequences:
        presentes.append({
            **ligne,
            **{cle: [LIBELLES[droit] for droit in ligne[cle]] for cle in ("gagnes", "perdus", "conserves")},
        })
    return render(request, "planning/confirmation_habilitations.html", {
        "identifiant": brouillon.identifiant, "consequences": presentes,
        "avant": presenter_etat(avant), "apres": presenter_etat(apres),
        "retour": retour_operation(brouillon.operation, request),
    })


def presenter_etat(etat):
    if etat is None:
        return None
    if "compte" in etat:
        return [(champ.capitalize(), valeur) for champ, valeur in etat.items()]
    if "nom" in etat:
        return [
            ("Nom", etat["nom"]), ("Description", etat["description"]),
            ("État", "Archivé" if etat["archive"] else "Actif"),
            ("Habilitations", ", ".join(LIBELLES[cle] for cle in etat["droits"])),
        ]
    profils = dict(ProfilHabilitation.objects.filter(pk__in=etat["profils"]).values_list("pk", "nom"))
    return [
        ("Administration Dispo", "Oui" if etat["administrateur_dispo"] else "Non"),
        ("Profils", ", ".join(profils.values())),
        ("Habilitations individuelles", ", ".join(LIBELLES[cle] for cle in etat["delegations"])),
    ]


@login_required
@never_cache
@require_http_methods(["GET"])
def liste_habilitations(request):
    exiger_administrateur_dispo(request.user, droits=habilitations_requete(request))
    return render(request, "planning/liste_habilitations.html", {
        "profils": ProfilHabilitation.objects.all(),
        "agents": ProfilAgent.objects.filter(utilisateur__is_staff=False, utilisateur__is_superuser=False)
        .select_related("utilisateur").order_by("utilisateur__last_name", "utilisateur__first_name"),
        "catalogue": [(droit, [LIBELLES[dep] for dep in droit.dependances]) for droit in cat.CATALOGUE.values()],
    })


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def droits_agent(request, pk):
    habilitations = habilitations_requete(request)
    exiger_administrateur_dispo(request.user, droits=habilitations)
    agent = get_object_or_404(chargement_fiches(ProfilAgent.objects.all(), habilitations), pk=pk)
    exiger_cible_operationnelle(agent.utilisateur)
    if request.method == "GET" and request.user.pk == agent.utilisateur_id:
        return redirect(url_fiche(request, agent, rubrique="habilitations", edition="habilitations"))
    return edition_habilitations(request, agent, habilitations)


def edition_habilitations(request, agent, habilitations):
    exiger_administrateur_dispo(request.user, droits=habilitations)
    if agent is None:
        raise PermissionDenied("Aucun profil opérationnel associé.")
    exiger_cible_operationnelle(agent.utilisateur)
    form = HabilitationsAgentForm(request.POST if request.method == "POST" else None, agent=agent)
    if request.method == "POST" and form.is_valid():
        try:
            return preparer(request, form.operation(agent))
        except ValidationError as erreur:
            form.add_error(None, erreur)
        except (IntegrityError, OperationalError):
            return reponse_conflit_securite()
    personnel = request.user.pk == agent.utilisateur_id
    return afficher_fiche(
        request, agent, personnel=personnel, droits=habilitations, rubrique="habilitations", formulaire=form,
    )


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def profil_habilitation(request, pk=None):
    exiger_administrateur_dispo(request.user, droits=habilitations_requete(request))
    profil = get_object_or_404(ProfilHabilitation.objects.select_related("groupe"), pk=pk) if pk else None
    form = ProfilHabilitationForm(
        request.POST if request.method == "POST" else None,
        initial=droits.etat_profil(profil) if profil else None,
    )
    if request.method == "POST":
        mode = request.POST.get("mode", "enregistrer")
        if mode != "enregistrer" or form.is_valid():
            try:
                return preparer(request, {
                    "type": "profil", "profil": pk, "mode": mode,
                    **(form.cleaned_data if mode == "enregistrer" else {}),
                })
            except ValidationError as erreur:
                if mode != "enregistrer":
                    form = ProfilHabilitationForm(initial=droits.etat_profil(profil) if profil else None)
                    messages.error(request, " ".join(erreur.messages))
                else:
                    form.add_error(None, erreur)
            except (IntegrityError, OperationalError):
                return reponse_conflit_securite()
    return render(request, "planning/droits_agent.html", {
        "form": form, "titre": profil.nom if profil else "Créer un profil d’habilitations", "profil": profil,
    })


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def titulaires_profil(request, pk):
    exiger_administrateur_dispo(request.user, droits=habilitations_requete(request))
    profil = get_object_or_404(ProfilHabilitation, pk=pk)
    form = AttributionProfilForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            return preparer(request, {
                "type": "attributions", "profil": pk,
                "agents": sorted(p.pk for p in form.cleaned_data["agents"]),
                "attribuer": form.cleaned_data["action"] == "attribuer",
            })
        except ValidationError as erreur:
            form.add_error(None, erreur)
        except (IntegrityError, OperationalError):
            return reponse_conflit_securite()
    return render(request, "planning/droits_agent.html", {"form": form, "titre": f"Titulaires · {profil.nom}"})


@transaction.atomic
def preparer(request, operation):
    if not actualiser_utilisateur_session(request):
        return redirect("login")
    brouillon, apercu = droits.preparer_operation(auteur_id=request.user.pk, operation=operation)
    return afficher_apercu(request, brouillon, apercu)


@sensitive_variables("operation")
def retour_operation(operation, request):
    type_operation = operation["type"]
    if type_operation in {"agent", "statut", "sessions", "mot_de_passe", "courriel"}:
        parametres = parametres_retour(request)
        personnel = ProfilAgent.objects.filter(pk=operation["agent"], utilisateur=request.user).exists()
        chemin = reverse("mon_profil") if personnel else reverse("modifier_agent", args=[operation["agent"]])
        rubrique = "habilitations" if type_operation == "agent" else "compte-securite"
        return chemin + ("?" + urlencode(parametres) if parametres else "") + "#" + rubrique
    return reverse("liste_habilitations")


@login_required
@never_cache
@require_POST
@sensitive_variables("brouillon", "resultat")
def confirmer_habilitations(request, identifiant):
    from .models import ConfirmationHabilitations

    try:
        with transaction.atomic():
            if not actualiser_utilisateur_session(request):
                return redirect("login")
            brouillon = get_object_or_404(ConfirmationHabilitations, auteur=request.user, identifiant=identifiant)
            retour = retour_operation(brouillon.operation, request)
            est_un_envoi = brouillon.operation["type"] == "courriel"
            resultat = droits.confirmer_operation(
                auteur_id=request.user.pk, identifiant=identifiant, request=request,
            )
    except ValidationError as erreur:
        messages.error(request, " ".join(erreur.messages))
    except (IntegrityError, OperationalError):
        return reponse_conflit_securite()
    else:
        if est_un_envoi:
            if resultat is None:
                messages.error(request, "Limite d’envoi atteinte. Réessayez dans quelques minutes.")
            else:
                from .gestion_agents import envoyer_lien_prepare

                return envoyer_lien_prepare(request, *resultat)
        else:
            messages.success(request, "Modification enregistrée.")
    return redirect(retour)
