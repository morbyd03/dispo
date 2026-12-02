from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, OperationalError, transaction
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_POST

from .formulaires_profil import ChangementEmailForm, DecisionProfilForm, DemandeProfilForm, VerificationEmailForm
from .autorisations import exiger_cible_operationnelle, habilitations_requete
from .securite_sessions import actualiser_utilisateur_session
from .models import Competence, DemandeProfil, Grade, ProfilAgent
from .services.demandes_profil import (
    Etat, Nature, Operation, annuler_demande, creer_demande, decider_demande,
    demandes_visibles, droits_demandes, etat_officiel, situation_demande,
)
from .services.profil import charger_profil_personnel
from .services.verification_email import envoyer_verification, preparer_changement_email, verifier_preuve


CONFLIT = "La base est occupée ou les données ont changé. Rechargez la page et réessayez."


def libelle_valeur(demande, valeur, grades):
    if demande.nature == Nature.FONCTION:
        return "Attribuée" if valeur else "Sans attribution"
    if valeur is None or valeur == "":
        return "Sans attribution" if demande.nature == Nature.QUALIFICATION else "Non renseigné"
    if demande.nature == Nature.GRADE:
        if valeur == demande.proposee:
            return demande.libelle_reference
        grade = grades.get(valeur)
        return str(grade) if grade else "Grade supprimé"
    if demande.nature == Nature.QUALIFICATION:
        debut, fin = valeur
        return f"Validation : {debut or 'non renseignée'} · Expiration : {fin or 'non renseignée'}"
    return valeur


def presenter_demandes(demandes, *, actuelle=None, avec_actuelle=False):
    demandes = list(demandes)
    grades = Grade.objects.in_bulk({
        valeur for demande in demandes if demande.nature == Nature.GRADE
        for valeur in (demande.officielle, demande.proposee, actuelle) if valeur is not None
    })
    qualifications = Competence.objects.select_related("categorie").in_bulk({
        demande.reference for demande in demandes if demande.nature == Nature.QUALIFICATION
    })
    for demande in demandes:
        qualification = qualifications.get(demande.reference) if demande.nature == Nature.QUALIFICATION else None
        demande.libelle_categorie = qualification.libelle_categorie if qualification else ""
        demande.libelle_officielle = demande.libelle_officielle_origine or libelle_valeur(
            demande, demande.officielle, grades,
        )
        demande.libelle_proposee = libelle_valeur(demande, demande.proposee, grades)
        if avec_actuelle:
            demande.officielle_comparee = actuelle == demande.officielle
            if not demande.officielle_comparee:
                demande.libelle_actuelle = libelle_valeur(demande, actuelle, grades)
    return demandes


TYPES_DEMANDE = (
    (Nature.NOM, "Nom"), (Nature.PRENOM, "Prénom"), (Nature.MATRICULE, "Matricule"),
    (Nature.GRADE, "Grade"), (Nature.FONCTION, "Fonctions"),
    (Nature.QUALIFICATION, "Qualifications et dates de validité"),
)


@login_required
@never_cache
@require_http_methods(["GET"])
def nouvelle_demande(request):
    from .fiches_agents import parametres_retour, url_profil

    charger_profil_personnel(request.user.pk)
    nature = request.GET.get("nature")
    if nature:
        if nature not in dict(TYPES_DEMANDE):
            raise Http404
        parametres = parametres_retour(request)
        return redirect(reverse("demander_profil", args=[nature])
                        + ("?" + urlencode(parametres) if parametres else ""))
    return render(request, "planning/demander_profil.html", {
        "types": TYPES_DEMANDE, "retour_annuaire": parametres_retour(request).get("retour"),
        "retour_fiche": url_profil(request, rubrique="mes-demandes"),
    })


@login_required
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def demander_modification(request, nature):
    from .fiches_agents import parametres_retour, url_profil

    if nature not in Nature.values:
        raise Http404
    if nature == Nature.EMAIL:
        return changer_email(request)
    auteur, profil = charger_profil_personnel(request.user.pk)
    if auteur.is_staff or auteur.is_superuser:
        raise PermissionDenied("Les comptes techniques sont protégés.")
    formulaire = DemandeProfilForm(
        request.POST if request.method == "POST" else None, nature=nature, profil=profil,
    )
    if formulaire.is_valid():
        try:
            with transaction.atomic():
                donnees = formulaire.cleaned_data
                demandes = [
                    creer_demande(
                        auteur_id=auteur.pk, nature=nature, operation=donnees.get("operation", Operation.MODIFIER),
                        valeur=valeur, debut=donnees.get("debut"), fin=donnees.get("fin"),
                        commentaire=donnees["commentaire"],
                    )
                    for valeur in formulaire.valeurs()
                ]
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
        except (OperationalError, IntegrityError):
            formulaire.add_error(None, CONFLIT)
        else:
            messages.success(request, "Demande enregistrée." if len(demandes) == 1 else "Demandes enregistrées.")
            return redirect(url_profil(request, rubrique="mes-demandes"))
    valeurs = {
        Nature.NOM: auteur.last_name, Nature.PRENOM: auteur.first_name, Nature.MATRICULE: auteur.username,
    }
    actuelle = valeurs.get(nature)
    if nature == Nature.GRADE:
        actuelle = profil.grade
    if nature == Nature.FONCTION:
        actuelle = ", ".join(profil.fonctions.values_list("nom", flat=True))
    formations = ()
    if nature == Nature.QUALIFICATION:
        from .fiches_agents import qualifications_detenues

        formations = qualifications_detenues(profil)
    parametres = parametres_retour(request)
    return render(request, "planning/demander_profil.html", {
        "formulaire": formulaire, "nature": Nature(nature), "actuelle": actuelle,
        "afficher_actuelle": nature != Nature.QUALIFICATION, "formations": formations,
        "retour_fiche": url_profil(request, rubrique="mes-demandes"),
        "choix_type": reverse("nouvelle_demande_profil") + ("?" + urlencode(parametres) if parametres else ""),
    })


def changer_email(request):
    from .profil import afficher_profil

    auteur, _ = charger_profil_personnel(request.user.pk)
    exiger_cible_operationnelle(auteur)
    formulaire = ChangementEmailForm(request.POST if request.method == "POST" else None)
    if formulaire.is_valid():
        try:
            with transaction.atomic():
                if not actualiser_utilisateur_session(request):
                    return redirect("login")
                demande = preparer_changement_email(auteur_id=auteur.pk, **formulaire.cleaned_data)
        except ValidationError as erreur:
            formulaire.add_error("valeur", erreur)
        except (OperationalError, IntegrityError):
            formulaire.add_error(None, CONFLIT)
        else:
            if demande is not None:
                notifier_verification(request, demande.pk)
                return retour_verification(request, demande.pk)
            formulaire.add_error("mot_de_passe", "Mot de passe actuel incorrect ou limite de tentatives atteinte.")
    return afficher_profil(request, compte={"actif": "email", "email": formulaire})


def retour_verification(request, identifiant):
    from .fiches_agents import parametres_retour

    parametres = parametres_retour(request)
    return redirect(reverse("verifier_email_profil", args=[identifiant])
                    + ("?" + urlencode(parametres) if parametres else "") + "#compte-securite")


def notifier_verification(request, identifiant):
    try:
        envoyer_verification(request, identifiant)
    except ValidationError as erreur:
        messages.error(request, " ".join(erreur.messages))
    except OperationalError:
        messages.error(request, CONFLIT)
    else:
        messages.success(request, "Un code a été envoyé à la nouvelle adresse.")


@login_required
@never_cache
@require_POST
def renvoyer_verification(request, identifiant):
    notifier_verification(request, identifiant)
    return retour_verification(request, identifiant)


@login_required
@never_cache
@sensitive_post_parameters("code")
@require_http_methods(["GET", "POST"])
def verifier_email(request, identifiant):
    from .profil import afficher_profil

    demande = get_object_or_404(DemandeProfil, pk=identifiant, demandeur=request.user, nature=Nature.EMAIL)
    if demande.etat == Etat.OBSOLETE:
        return afficher_profil(request, compte={"actif": "email", "verification_obsolete": demande})
    if demande.etat != Etat.VERIFICATION:
        raise Http404
    formulaire = VerificationEmailForm(request.POST if request.method == "POST" else None)
    if formulaire.is_valid():
        try:
            with transaction.atomic():
                if not actualiser_utilisateur_session(request):
                    return redirect("login")
                verifie = verifier_preuve(
                    auteur_id=request.user.pk, identifiant=identifiant, code=formulaire.cleaned_data["code"],
                )
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
        except (OperationalError, IntegrityError):
            formulaire.add_error(None, CONFLIT)
        else:
            if verifie:
                logout(request)
                return render(request, "planning/verifier_email_profil.html")
            formulaire.add_error("code", "Le code est invalide ou expiré. Réessayez plus tard si la limite est atteinte.")
    return afficher_profil(request, compte={
        "actif": "email", "verification": formulaire, "demande": demande,
    })


@login_required
@never_cache
@require_POST
def annuler(request, identifiant):
    from .fiches_agents import url_profil

    get_object_or_404(DemandeProfil, pk=identifiant, demandeur=request.user)
    try:
        annuler_demande(auteur_id=request.user.pk, identifiant=identifiant)
    except ValidationError as erreur:
        messages.error(request, " ".join(erreur.messages))
    except OperationalError:
        messages.error(request, CONFLIT)
    else:
        messages.success(request, "Demande annulée.")
    return redirect(url_profil(request, rubrique="mes-demandes"))


def liste_autorisee(request):
    auteur = request.user
    droits = droits_demandes(auteur, droits=habilitations_requete(request))
    if not any(droits):
        raise PermissionDenied("Accès interdit.")
    return demandes_visibles(auteur, droits).select_related("demandeur")


@login_required
@never_cache
@require_http_methods(["GET"])
def demandes_a_traiter(request):
    demandes = liste_autorisee(request)
    agent = request.GET.get("agent", "").strip()[:150]
    nature = request.GET.get("nature", "")
    etat = request.GET.get("etat", "")
    if agent:
        demandes = demandes.filter(
            Q(demandeur__username__icontains=agent) | Q(demandeur__first_name__icontains=agent)
            | Q(demandeur__last_name__icontains=agent),
        )
    if nature in Nature.values:
        demandes = demandes.filter(nature=nature)
    if etat in Etat.values:
        demandes = demandes.filter(etat=etat)
    page = Paginator(demandes, 25).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(request, "planning/demandes_a_traiter.html", {
        "page": page, "demandes": presenter_demandes(page.object_list), "filtres": query.urlencode(),
        "natures": [(code, nom) for code, nom in Nature.choices if code != Nature.EMAIL], "etats": [(code, nom) for code, nom in Etat.choices if code != Etat.VERIFICATION],
        "agent_filtre": agent, "nature_filtre": nature, "etat_filtre": etat,
    })


@login_required
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def traiter_demande(request, identifiant):
    demande = get_object_or_404(liste_autorisee(request), pk=identifiant)
    profil = ProfilAgent.objects.filter(utilisateur=demande.demandeur).first()
    if profil:
        profil.utilisateur = demande.demandeur
    actuelle = etat_officiel(profil, demande.nature, demande.reference) if profil else None
    situation, raison = situation_demande(demande, profil, actuelle) if demande.etat == Etat.ATTENTE else (None, "")
    formulaire = None
    if demande.etat == Etat.ATTENTE:
        formulaire = DecisionProfilForm(
            request.POST if request.method == "POST" else None, situation=situation,
        )
        if formulaire.is_valid():
            try:
                with transaction.atomic():
                    if not actualiser_utilisateur_session(request):
                        return redirect("login")
                    resultat = decider_demande(
                        auteur_id=request.user.pk, identifiant=demande.pk, **formulaire.cleaned_data,
                    )
            except ValidationError as erreur:
                formulaire.add_error(None, erreur)
            except (OperationalError, IntegrityError):
                formulaire.add_error(None, CONFLIT)
            else:
                messages.success(request, f"Décision enregistrée. {resultat.get_etat_display()}.")
                return redirect("traiter_demande_profil", identifiant=demande.pk)
    elif request.method == "POST":
        return render(request, "planning/traiter_demande_profil.html", {
            "demande": presenter_demandes([demande], actuelle=actuelle, avec_actuelle=True)[0],
            "raison": "Cette demande a déjà été traitée.",
        }, status=409)
    return render(request, "planning/traiter_demande_profil.html", {
        "demande": presenter_demandes([demande], actuelle=actuelle, avec_actuelle=True)[0],
        "formulaire": formulaire, "raison": raison,
    })
