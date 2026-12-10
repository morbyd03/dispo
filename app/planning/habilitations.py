from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, OperationalError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_variables
from django.views.decorators.http import require_http_methods, require_POST

from . import catalogue_habilitations as cat
from .autorisations import ADMINISTRATION, charger_attributions, exiger_administrateur_dispo, exiger_cible_operationnelle, habilitations_requete
from .fiches_agents import afficher_fiche, chargement_fiches, parametres_retour, url_fiche
from .models import ProfilAgent, ProfilHabilitation
from .securite_sessions import actualiser_utilisateur_session
from .securite_vues import reponse_conflit_securite
from .services.messages_confirmation import CONFIRMATION_INDISPONIBLE, CONFIRMATION_OBSOLETE
from .services import droits


LIBELLES = {cle: droit.libelle for cle, droit in cat.CATALOGUE.items()}
LIBELLES[ADMINISTRATION] = "Administrer les habilitations Dispo"


def choix_catalogue():
    return [
        (domaine, [(cle, droit.libelle) for cle, droit in cat.CATALOGUE.items() if droit.domaine == domaine])
        for domaine in dict.fromkeys(droit.domaine for droit in cat.CATALOGUE.values())
    ]


def revision_fiche(agent, attributions, revisions):
    return droits.empreinte([agent.pk, agent.utilisateur.is_active, attributions.administrateur,
                            sorted(attributions.delegations), sorted(attributions.profils), sorted(revisions)])


class HabilitationsAgentForm(forms.Form):
    administrateur_dispo = forms.BooleanField(label="Administrateur Dispo", required=False)
    profils = forms.ModelMultipleChoiceField(
        queryset=ProfilHabilitation.objects.none(), required=False, widget=forms.CheckboxSelectMultiple,
    )
    delegations = forms.MultipleChoiceField(
        label="Habilitations individuelles", required=False, widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, agent, initial=None, catalogue=None, **kwargs):
        if initial is None:
            initial = droits.etat_droits_agent(agent.utilisateur)
        super().__init__(*args, initial=initial, **kwargs)
        self.fields["delegations"].choices = choix_catalogue()
        self.fields["profils"].queryset = (
            ProfilHabilitation.objects.filter(archive=False)
            | ProfilHabilitation.objects.filter(pk__in=initial["profils"])
        )
        self.fields["profils"].label_from_instance = lambda p: f"{p.nom} (archivé)" if p.archive else p.nom

        if catalogue is not None:
            self.fields["profils"].choices = [(p.pk, self.fields["profils"].label_from_instance(p))
                                              for p in catalogue if not p.archive or p.pk in initial["profils"]]

    def operation(self, agent):
        return {
            "type": "agent", "agent": agent.pk, **self.cleaned_data,
            "profils": sorted(p.pk for p in self.cleaned_data["profils"]),
        }

    def groupes_delegations(self):
        widgets = iter(self["delegations"].subwidgets)
        return [
            (domaine, [(next(widgets), self.origines.get(code, [])) for code, _ in choix])
            for domaine, choix in self.fields["delegations"].choices
        ]


class MetadonneesProfilHabilitationForm(forms.Form):
    nom = forms.CharField(max_length=150)
    description = forms.CharField(max_length=1000, widget=forms.Textarea(attrs={"rows": 3}), required=False)


class ProfilHabilitationForm(MetadonneesProfilHabilitationForm):
    droits = forms.MultipleChoiceField(
        label="Habilitations", required=False, widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["droits"].choices = choix_catalogue()


    def groupes_droits(self):
        widgets = iter(self["droits"].subwidgets)
        return [(domaine, [next(widgets) for _ in choix]) for domaine, choix in self.fields["droits"].choices]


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
    operation = brouillon.operation
    futures = None
    if operation["type"] == "statut":
        from datetime import datetime
        from .models import Disponibilite

        futures = Disponibilite.objects.filter(
            profil_id=operation["agent"], fin__gt=datetime.fromisoformat(operation["reference_disponibilites"]),
        ).count()
    return render(request, "planning/confirmation_habilitations.html", {
        "identifiant": brouillon.identifiant, "consequences": presentes,
        "avant": presenter_etat(avant), "apres": presenter_etat(apres),
        "retour": retour_operation(brouillon.operation, request),
        "stockage": cle_stockage(request),
        "edition_agent": brouillon.operation["type"] == "agent",
        "mode_lot": brouillon.operation.get("mode") if brouillon.operation["type"] == "lot" else None,
        "cases_combinees": cases_combinees(operation, request.user),
        "disponibilites_futures": futures,
        "choix_disponibilites": operation["type"] == "statut" and operation["actif"] and futures,
        "peut_supprimer_disponibilites": cat.DISPONIBILITES_AUTRUI in habilitations_requete(request),
    })


def cle_stockage(request):
    from django.utils.crypto import salted_hmac
    return salted_hmac("dispo.matrices.habilitations", request.session.session_key).hexdigest()


def cases_combinees(operation, auteur):
    if operation.get("mode") != "combine":
        return {}
    fonctions = operation["fonctions"]
    cases = {"confirmation": "Je confirme les fonctions et les profils présentés."}
    if any(f["action"] == "retirer" for f in fonctions):
        cases["confirmation_retraits"] = "Je confirme les retraits de fonctions."
    if ProfilAgent.objects.filter(utilisateur=auteur, pk__in=[f["profil_id"] for f in fonctions]).exists():
        cases["confirmation_personnelle"] = "Je confirme la modification de mes propres fonctions."
    return cases


def presenter_etat(etat):
    if etat is None:
        return None
    if "lot" in etat:
        return [(f"{cible} · {libelle}", "Absent → Attribué" if ajouter else "Attribué → Retiré")
                for cible, libelle, ajouter in etat["lot"]]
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
    from .matrices_habilitations import matrice
    return matrice(request, "gestion")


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


@transaction.atomic
def edition_habilitations(request, agent, habilitations):
    exiger_administrateur_dispo(request.user, droits=habilitations)
    if agent is None:
        raise PermissionDenied("Aucun profil opérationnel associé.")
    exiger_cible_operationnelle(agent.utilisateur)
    personnel = request.user.pk == agent.utilisateur_id
    form = None
    statut = 200
    if request.method == "POST":
        try:
            agent.utilisateur.refresh_from_db(fields=["is_active", "is_staff", "is_superuser"])
            exiger_cible_operationnelle(agent.utilisateur)
            actuel = charger_attributions([agent.utilisateur])[agent.utilisateur_id]
            revisions = ProfilHabilitation.objects.values_list("pk", "revision")
            if request.POST.get("revision_fiche") != revision_fiche(agent, actuel, revisions):
                messages.error(request, "Les habilitations ont changé ou la révision du formulaire manque. Vérifiez le nouvel état.")
                statut = 409
            else:
                form = HabilitationsAgentForm(request.POST, agent=agent,
                                             initial=droits.etat_droits_agent(agent.utilisateur, attributions=actuel))
                if form.is_valid():
                    try:
                        return preparer(request, form.operation(agent))
                    except ValidationError as erreur:
                        form.add_error(None, erreur)
        except (IntegrityError, OperationalError):
            return reponse_conflit_securite()
    reponse = afficher_fiche(
        request, agent, personnel=personnel, droits=habilitations, rubrique="habilitations", formulaire=form,
    )
    reponse.status_code = statut
    return reponse


def retour_gestion_profils(request):
    filtres = {cle: request.GET[cle] for cle in ("recherche", "tri", "ordre", "archives") if request.GET.get(cle)}
    return reverse("matrice_habilitations", args=["gestion"]) + ("?" + urlencode(filtres) if filtres else "")


def titulaires_visibles(request, groupes):
    titulaires = list(ProfilAgent.objects.filter(utilisateur__groups__in=groupes, utilisateur__is_staff=False,
        utilisateur__is_superuser=False).select_related("utilisateur").order_by("utilisateur__last_name", "utilisateur__first_name"))
    for titulaire in titulaires:
        titulaire.url_habilitations = url_fiche(request, titulaire, rubrique="habilitations",
                                               navigation={"matrice": "gestion", "retour_matrice": request.GET.urlencode()})
    return titulaires


def afficher_profil_habilitation(request, contexte, *, statut=200):
    if request.method == "GET" and request.headers.get("X-Dispo-Panneau-Profil") == "1":
        reponse = render(request, "planning/_panneau_profil_habilitation.html", contexte, status=statut)
        reponse["X-Dispo-Panneau-Profil"] = "1"
        return reponse
    return render(request, "planning/droits_agent.html", contexte, status=statut)


@login_required
@never_cache
@require_http_methods(["GET"])
def profil_administrateur_reserve(request):
    from .autorisations import GROUPE_ADMINISTRATEURS
    exiger_administrateur_dispo(request.user, droits=habilitations_requete(request))
    from django.contrib.auth.models import Group
    titulaires = titulaires_visibles(request, Group.objects.filter(name=GROUPE_ADMINISTRATEURS))
    return afficher_profil_habilitation(request, {"titre": GROUPE_ADMINISTRATEURS, "reserve": True,
                                                         "titulaires": titulaires, "retour": retour_gestion_profils(request)})


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
@transaction.atomic
def profil_habilitation(request, pk=None):
    exiger_administrateur_dispo(request.user, droits=habilitations_requete(request))
    profil = get_object_or_404(ProfilHabilitation.objects.select_related("groupe"), pk=pk) if pk else None
    protege = False
    if profil:
        try:
            droits.verifier_profil_attribuable(profil)
        except ValidationError:
            protege = True
    initial = droits.etat_profil(profil) if profil else None
    revision = str(profil.revision) if profil else ""
    donnees = request.POST if request.method == "POST" else None
    statut = 200
    if donnees is not None and profil and donnees.get("revision_profil") != revision:
        messages.error(request, "Le profil a changé ou la révision du formulaire manque. Vérifiez le nouvel état.")
        donnees = None
        statut = 409
    mode = request.POST.get("mode", "enregistrer")
    metadonnees = bool(profil and mode == "metadonnees")
    classe = MetadonneesProfilHabilitationForm if metadonnees else ProfilHabilitationForm
    form = classe(donnees, initial=initial)
    if donnees is not None:
        edition = mode == "enregistrer" or metadonnees
        if not edition or form.is_valid():
            valeurs = dict(form.cleaned_data) if edition else {}
            if metadonnees:
                valeurs["droits"] = initial["droits"]
            try:
                return preparer(request, {
                    "type": "profil", "profil": pk, "mode": "enregistrer" if edition else mode,
                    **valeurs,
                })
            except ValidationError as erreur:
                if edition:
                    form.add_error(None, erreur)
                else:
                    form = ProfilHabilitationForm(initial=initial)
                    messages.error(request, " ".join(erreur.messages))
            except (IntegrityError, OperationalError):
                return reponse_conflit_securite()
    return afficher_profil_habilitation(request, {
        "form": form, "titre": profil.nom if profil else "Créer un profil d’habilitations", "profil": profil,
        "protege": protege, "revision_profil": revision, "retour": retour_gestion_profils(request),
        "titulaires": titulaires_visibles(request, [profil.groupe_id]) if profil else (),
        "form_metadonnees": form if metadonnees else MetadonneesProfilHabilitationForm(initial=initial),
        "metadonnees_seules": metadonnees,
        "suppression_possible": bool(profil and profil.archive and not protege
                                     and not profil.groupe.user_set.exists() and not profil.fonctions_associees.exists()),
    }, statut=statut)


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
    return render(request, "planning/droits_agent.html", {"form": form, "titre": f"Titulaires · {profil.nom}",
        "retour": reverse("profil_habilitation", args=[profil.pk]) + ("?" + request.GET.urlencode() if request.GET else ""),
        "libelle_retour": "Retour au profil"})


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
    if type_operation == "lot":
        if operation["mode"] == "combine":
            filtres = {cle: request.GET[cle] for cle in ("recherche", "grade", "fonction", "tri", "ordre", "desactives")
                       if request.GET.get(cle)}
            return reverse("fonctions_collectives") + ("?" + urlencode(filtres) if filtres else "")
        filtres = {cle: request.GET[cle] for cle in (
            "recherche", "grade", "fonction", "tri", "ordre", "desactives", "archives",
        ) if request.GET.get(cle)}
        return reverse("matrice_habilitations", args=[operation["mode"]]) + ("?" + urlencode(filtres) if filtres else "")
    if type_operation in {"profil", "attributions"}:
        return retour_gestion_profils(request)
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
            brouillon = ConfirmationHabilitations.objects.filter(auteur=request.user, identifiant=identifiant).first()
            if brouillon is None:
                if request.POST.get("disponibilites_futures") == "supprimer":
                    from .services.ecritures_disponibilites import retrouver_reactivation

                    recu = retrouver_reactivation(auteur_id=request.user.pk, identifiant=identifiant)
                    if recu:
                        messages.success(request, "Réactivation déjà enregistrée.")
                        return redirect(retour_operation({"type": "statut", "agent": recu.profil_id}, request))
                return render(request, "planning/confirmation_indisponible.html",
                              {"message_confirmation": CONFIRMATION_INDISPONIBLE}, status=404)
            retour = retour_operation(brouillon.operation, request)
            operation = brouillon.operation
            action = request.POST.get("action", "confirmer")
            if operation["type"] == "agent" and action in {"corriger", "annuler"}:
                from django.utils import timezone
                autorisations = habilitations_requete(request)
                exiger_administrateur_dispo(request.user, droits=autorisations)
                if action == "annuler":
                    brouillon.delete()
                    return redirect(retour)
                if brouillon.expire_le <= timezone.now() or brouillon.empreinte != droits.calculer_empreinte(request.user, operation):
                    raise ValidationError(CONFIRMATION_OBSOLETE)
                agent = get_object_or_404(chargement_fiches(ProfilAgent.objects.all(), autorisations), pk=operation["agent"])
                form = HabilitationsAgentForm(agent=agent, initial=operation)
                brouillon.delete()
                return afficher_fiche(request, agent, personnel=agent.utilisateur_id == request.user.pk,
                                      droits=autorisations, rubrique="habilitations", formulaire=form)
            if operation["type"] == "lot":
                mode = operation["mode"]
                if action in {"corriger", "annuler"}:
                    exiger_administrateur_dispo(request.user)
                    if action == "corriger":
                        from django.utils import timezone
                        if brouillon.expire_le <= timezone.now() or brouillon.empreinte != droits.calculer_empreinte(request.user, operation):
                            raise ValidationError(CONFIRMATION_OBSOLETE)
                        if mode == "combine":
                            from .qualifications_collectives import presenter_previsualisation
                            from .services import fonctions_collectives
                            nouveau, apercu = fonctions_collectives.preparer_lot(auteur_id=request.user.pk, operations=operation["fonctions"])
                            brouillon.delete()
                            return presenter_previsualisation(request, nouveau, apercu, fonctions=True)
                        from .matrices_habilitations import corriger
                        brouillon.delete()
                        return corriger(request, operation)
                    brouillon.delete()
                    request.session["matrice_terminee_" + mode] = str(identifiant)
                    return redirect(retour)
                if any(request.POST.get(cle) != "oui" for cle in cases_combinees(operation, request.user)):
                    raise ValidationError("Cochez toutes les confirmations requises avant d’enregistrer.")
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
            if operation["type"] == "lot":
                request.session["matrice_terminee_" + operation["mode"]] = str(identifiant)
            if operation["type"] == "mot_de_passe":
                messages.success(request, "Mot de passe provisoire enregistré. Les sessions ont été révoquées. "
                                 "Le titulaire devra se reconnecter et changer son mot de passe.")
            elif any(ligne["sessions_revoquees"] for ligne in resultat[0]):
                messages.success(request, "Habilitations enregistrées. Les sessions des titulaires dont les droits "
                                 "effectifs ont changé ont été révoquées. Ils devront se reconnecter.")
            else:
                messages.success(request, "Modification enregistrée.")
    return redirect(retour)


@login_required
@never_cache
@require_POST
def preparer_fonctions_profils(request, identifiant):
    from .models import PrevisualisationFonctions
    from .services import fonctions_collectives as fonctions
    from .services.lots_habilitations import normaliser
    try:
        with transaction.atomic():
            if not actualiser_utilisateur_session(request):
                return redirect("login")
            exiger_administrateur_dispo(request.user)
            auteur, brouillon = fonctions.charger_previsualisation(request.user.pk, identifiant, PrevisualisationFonctions)
            apercu = fonctions.verifier_previsualisation(auteur, brouillon, fonctions.analyser_selection)
            choix = {p["cle"]: [p["agent"], p["profil"], p["attribuer"]] for p in apercu["propositions"]}
            selection = set(choix) if request.POST.get("toutes") == "oui" else set(request.POST.getlist("propositions"))
            if not selection or selection - choix.keys():
                raise ValidationError("Sélectionnez une proposition affichée.")
            operation = normaliser("combine", [choix[cle] for cle in sorted(selection)], [])
            operation["fonctions"] = brouillon.selection["lot"]
            fonctions.consommer_previsualisation(brouillon)
            return preparer(request, operation)
    except ValidationError as erreur:
        messages.error(request, " ".join(erreur.messages))
        return redirect("fonctions_collectives")
    except (IntegrityError, OperationalError):
        return reponse_conflit_securite()
