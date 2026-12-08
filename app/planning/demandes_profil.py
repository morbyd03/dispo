from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, OperationalError, transaction
from django.db.models import Count, Exists, OuterRef, Q, Value
from django.db.models.functions import Concat
from django.utils import formats
from django.utils.dateparse import parse_date
from django.http import Http404, QueryDict
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.utils.crypto import salted_hmac
from django.utils.cache import patch_vary_headers
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_POST

from .filtres_agents import CleAlphabetique
from .formulaires_profil import ChangementEmailForm, DecisionProfilForm, DemandeProfilForm, VerificationEmailForm
from .autorisations import exiger_cible_operationnelle, habilitations_requete
from .securite_sessions import actualiser_utilisateur_session
from .models import DemandeProfil, ElementDemandeProfil, Grade, SecuriteCompte
from .services.demandes_profil import (
    CONFLIT_APERCU, NATURES_ADMINISTRATIVES, Decision, Etat, Nature, annuler_demande, charger_situations_demandes,
    contexte_decision, creer_demande_groupee, decider_demande, demandes_avec_elements, demandes_visibles,
    droits_demandes, verifier_decisions,
)
from .services.qualifications_collectives import DUREE_PREVISUALISATION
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
        debut, fin = (formats.date_format(parse_date(date), "d/m/Y") if date else "non renseignée"
                      for date in valeur)
        return f"Validation : {debut} · Expiration : {fin}"
    return valeur


def presenter_demandes(demandes, *, situations=None):
    situations = situations or {}
    demandes = list(demandes)
    grades = Grade.objects.in_bulk({
        valeur for demande in demandes if demande.nature == Nature.GRADE
        for element in demande.elements.all() for valeur in (element.officielle, element.proposee)
        if valeur is not None
    })
    for demande in demandes:
        elements = list(demande.elements.all())
        demande.nombre_elements = len(elements) if elements else 1
        demande.elements_presentes = elements
        if not elements:
            demande.libelle_officielle = demande.libelle_officielle_origine or libelle_valeur(
                demande, demande.officielle, grades,
            )
            demande.libelle_proposee = libelle_valeur(demande, demande.proposee, grades)
        for element in elements:
            element.libelle_officielle = element.libelle_officielle_origine or libelle_valeur(
                element, element.officielle, grades,
            )
            element.libelle_proposee = libelle_valeur(element, element.proposee, grades)
            element.situation = situations.get(element.pk)
            if element.situation:
                element.libelle_actuelle = (element.situation.avant["libelle"] if element.nature == Nature.GRADE
                                            else libelle_valeur(element, element.situation.actuelle, grades))
                if element.nature == Nature.QUALIFICATION and element.situation.reference:
                    categorie = element.situation.reference[4]
                    element.categorie_actuelle = categorie if categorie != element.libelle_categorie else ""
            if element.bilan is not None:
                element.libelle_au_traitement = (
                    element.bilan["avant"]["libelle"] if element.nature == Nature.GRADE
                    else libelle_valeur(element, element.bilan["valeur_au_traitement"], grades)
                )
                if "valeur_a_la_cloture" in element.bilan:
                    element.libelle_a_la_cloture = (
                        element.bilan["apres"]["libelle"] if element.nature == Nature.GRADE
                        else libelle_valeur(element, element.bilan["valeur_a_la_cloture"], grades)
                    )
    return demandes


TYPES_DEMANDE = (
    (Nature.GRADE, "Grade"), (Nature.FONCTION, "Fonctions"),
    (Nature.QUALIFICATION, "Qualifications et dates de validité"),
)
SEL_PREPARATION = "dispo.demandes.preparation"
SEL_CONFIRMATION = "dispo.demandes.confirmation"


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
    return redirect(url_profil(request, rubrique="mes-demandes"))


@login_required
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def demander_modification(request, nature):
    from .fiches_agents import parametres_retour, url_profil

    if nature not in NATURES_ADMINISTRATIVES:
        raise Http404
    auteur, profil = charger_profil_personnel(request.user.pk)
    if auteur.is_staff or auteur.is_superuser:
        raise PermissionDenied("Les comptes techniques sont protégés.")
    donnees = request.POST if request.method == "POST" else None
    retrait = request.POST.get("retirer_element", "")
    filtrage = nature != Nature.GRADE and (request.POST.get("action") == "filtrer" or bool(retrait))
    if filtrage and retrait.isascii() and retrait.isdecimal():
        donnees = request.POST.copy()
        donnees[f"operation_{retrait}"] = ""
    formulaire = DemandeProfilForm(donnees, nature=nature, profil=profil, filtrage=filtrage)
    if not filtrage and formulaire.is_valid():
        try:
            creer_demande_groupee(auteur_id=auteur.pk, nature=nature, propositions=formulaire.cleaned_data["propositions"],
                                  commentaire=formulaire.cleaned_data["commentaire"])
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
        except (OperationalError, IntegrityError):
            formulaire.add_error(None, CONFLIT)
        else:
            messages.success(request, "Demande enregistrée.")
            return redirect(url_profil(request, rubrique="mes-demandes"))
    parametres = parametres_retour(request)
    demande = {
        "formulaire": formulaire, "nature": Nature(nature), "actuelle": profil.grade if nature == Nature.GRADE else None,
        "action": reverse("demander_profil", args=[nature]) + ("?" + urlencode(parametres) if parametres else ""),
        "choix_type": url_profil(request, rubrique="mes-demandes"),
    }
    if nature != Nature.GRADE:
        demande["selection"] = formulaire.presenter_selection()
    if request.method == "GET" and request.headers.get("X-Dispo-Formulaire-Demande") == "1":
        reponse = render(request, "planning/_formulaire_demande.html", {"demande": demande})
        reponse["X-Dispo-Formulaire-Demande"] = "1"
    else:
        from .profil import afficher_profil

        reponse = afficher_profil(request, nouvelle_demande=demande)
    patch_vary_headers(reponse, ["X-Dispo-Formulaire-Demande"])
    return reponse


@login_required
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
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
        if request.POST.get("confirmation") != "oui":
            raise ValidationError("Confirmez l’annulation de la demande entière.")
        annuler_demande(auteur_id=request.user.pk, identifiant=identifiant)
    except ValidationError as erreur:
        messages.error(request, " ".join(erreur.messages))
    except OperationalError:
        messages.error(request, CONFLIT)
    else:
        messages.success(request, "Demande annulée.")
    return redirect(url_profil(request, rubrique="mes-demandes"))


def liste_autorisee(request):
    droits = droits_demandes(request.user, droits=habilitations_requete(request))
    if not droits:
        raise PermissionDenied("Accès interdit.")
    return demandes_avec_elements(demandes_visibles(droits))


def cle_preuve(request, demande):
    session = salted_hmac("dispo.demandes.session", request.session.session_key).hexdigest()
    return [request.user.pk, session, demande.pk]


def lire_preuve(request, demande, sel):
    if len(request.POST.getlist("preuve")) != 1:
        raise ValidationError(CONFLIT_APERCU)
    try:
        contenu = signing.loads(request.POST["preuve"], salt=sel, max_age=DUREE_PREVISUALISATION)
    except signing.BadSignature as erreur:
        raise ValidationError(CONFLIT_APERCU) from erreur
    if contenu[:3] != cle_preuve(request, demande):
        raise ValidationError(CONFLIT_APERCU)
    return contenu[3:]


def formulaire_decision(request, demande, situations, donnees=None):
    return DecisionProfilForm(
        donnees, elements=demande.elements.all(), situations=situations,
        personnel=demande.demandeur_id == request.user.pk, auto_id=f"decision-{demande.pk}-%s",
    )


def preparer_cartes(request, demandes, *, formulaire_erreur=None, identifiant=None):
    situations = charger_situations_demandes(demandes)
    droits = droits_demandes(request.user, droits=habilitations_requete(request))
    for demande in demandes:
        demande.personnelle = demande.demandeur_id == request.user.pk
        demande.formulaire = (
            formulaire_erreur if formulaire_erreur is not None and demande.pk == identifiant
            else formulaire_decision(request, demande, situations)
        )
        demande.decision_ouverte = demande.pk == identifiant
        revision = contexte_decision(demande, droits, situations)
        demande.preuve = signing.dumps([*cle_preuve(request, demande), revision], salt=SEL_PREPARATION)
    return presenter_demandes(demandes, situations=situations)


def afficher_demandes(request, *, formulaire_erreur=None, identifiant=None, erreur="", status=200,
                      selection=None):
    demandes = liste_autorisee(request)
    if selection is not None:
        demandes = demandes.filter(pk=selection)
    agent = request.GET.get("agent", "").strip()[:150]
    nature = request.GET.get("nature", "")
    etat = request.GET.get("etat", "")
    if agent and selection is None:
        recherche = CleAlphabetique(Value(agent))
        demandes = demandes.alias(
            nom_complet=CleAlphabetique(Concat("demandeur__first_name", Value(" "), "demandeur__last_name")),
            nom_inverse=CleAlphabetique(Concat("demandeur__last_name", Value(" "), "demandeur__first_name")),
            libelle_recherche=CleAlphabetique("libelle_reference"),
        ).filter(
            Q(demandeur__username__icontains=agent)
            | Q(nom_complet__contains=recherche) | Q(nom_inverse__contains=recherche)
            | Q(libelle_recherche__contains=recherche)
            | Q(Exists(ElementDemandeProfil.objects.alias(texte=CleAlphabetique("libelle_reference")).filter(
                demande_id=OuterRef("pk"), texte__contains=recherche,
            ))),
        )
    if selection is None and nature in Nature.values:
        demandes = demandes.filter(nature=nature)
    if selection is None and etat in Etat.values:
        demandes = demandes.filter(etat=etat)
    attente = demandes.filter(etat=Etat.ATTENTE).order_by("cree_le", "pk")
    historique = demandes.exclude(etat=Etat.ATTENTE)
    totaux = attente.aggregate(demandes=Count("pk", distinct=True), elements=Count("elements"))
    pagination_attente = Paginator(attente, 25)
    pagination_attente.count = totaux["demandes"]
    page_attente = pagination_attente.get_page(request.GET.get("attente"))
    page = Paginator(historique, 25).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    requete_historique = query.urlencode()
    query = request.GET.copy()
    query.pop("attente", None)
    fragment = (request.method == "GET" and selection is None
                and request.headers.get("X-Dispo-Resultats") == "1")
    reponse = render(
        request, "planning/_resultats_demandes.html" if fragment else "planning/demandes_a_traiter.html", {
        "page": page, "page_attente": page_attente,
        "nombre_elements_attente": totaux["elements"],
        "demandes": preparer_cartes(request, list(page_attente.object_list),
                                    formulaire_erreur=formulaire_erreur, identifiant=identifiant),
        "historique": presenter_demandes(page.object_list), "filtres": requete_historique,
        "filtres_attente": query.urlencode(), "requete": request.GET.urlencode(),
        "natures": [(code, nom) for code, nom in Nature.choices if code != Nature.EMAIL],
        "etats": [(code, nom) for code, nom in Etat.choices if code != Etat.VERIFICATION],
        "agent_filtre": agent, "nature_filtre": nature, "etat_filtre": etat,
        "erreur_decision": erreur, "demande_selectionnee": selection,
    }, status=status)

    patch_vary_headers(reponse, ["X-Dispo-Resultats"])
    if fragment:
        reponse["X-Dispo-Resultats"] = "1"
    return reponse


@login_required
@never_cache
@require_http_methods(["GET"])
def demandes_a_traiter(request):
    return afficher_demandes(request)


@login_required
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def traiter_demande(request, identifiant):
    demande = get_object_or_404(liste_autorisee(request), pk=identifiant)
    retour = reverse("demandes_a_traiter")
    requete = request.GET.urlencode()
    if requete:
        retour += "?" + requete
    if request.method == "GET":
        return afficher_demandes(request, identifiant=identifiant, selection=identifiant)
    if demande.etat != Etat.ATTENTE:
        return afficher_demandes(request, erreur="Cette demande a déjà été traitée.", status=409)

    situations = charger_situations_demandes([demande])
    droits = droits_demandes(request.user, droits=habilitations_requete(request))
    revision = contexte_decision(demande, droits, situations)
    action = request.POST.get("action")
    formulaire = formulaire_decision(request, demande, situations, request.POST)
    status = 200
    try:
        if action in {"confirmer", "corriger"}:
            ancienne_revision, lignes, commentaire, personnelle, generation = lire_preuve(
                request, demande, SEL_CONFIRMATION,
            )
            decisions = {identifiant: (decision, motif) for identifiant, decision, motif in lignes}
            saisie = QueryDict(mutable=True)
            saisie["commentaire"] = commentaire
            if personnelle:
                saisie["confirmer_personnel"] = "on"
            for identifiant_element, (decision, motif) in decisions.items():
                saisie[f"decision_{identifiant_element}"] = decision
                saisie[f"motif_{identifiant_element}"] = motif
            formulaire = formulaire_decision(request, demande, situations, saisie)
            if action == "confirmer":
                if request.POST.get("confirmation") != "oui":
                    raise ValidationError("Confirmez explicitement la décision.")
                with transaction.atomic():
                    if not actualiser_utilisateur_session(request):
                        return redirect("login")
                    lire_preuve(request, demande, SEL_CONFIRMATION)
                    if not SecuriteCompte.objects.filter(utilisateur=request.user, generation_import=generation).exists():
                        raise ValidationError(CONFLIT_APERCU)
                    resultat = decider_demande(
                        auteur_id=request.user.pk, identifiant=demande.pk, decisions=decisions,
                        revision=ancienne_revision, commentaire=commentaire, confirmer_personnel=personnelle,
                    )
                messages.success(request, f"Décision enregistrée. {resultat.get_etat_display()}.")
                return redirect(retour)
        elif action == "preparer":
            ancienne_revision, = lire_preuve(request, demande, SEL_PREPARATION)
            if ancienne_revision != revision:
                raise ValidationError(CONFLIT_APERCU)
            if formulaire.is_valid():
                donnees = formulaire.cleaned_data
                verifier_decisions(
                    demande, situations, decisions=donnees["decisions"], commentaire=donnees["commentaire"],
                    confirmer_personnel=donnees["confirmer_personnel"], auteur=request.user,
                )
                lignes = [(pk, decision, motif) for pk, (decision, motif) in donnees["decisions"].items()]
                securite, _ = SecuriteCompte.objects.get_or_create(utilisateur=request.user)
                preuve = signing.dumps(
                    [*cle_preuve(request, demande), revision, lignes, donnees["commentaire"],
                     donnees["confirmer_personnel"], str(securite.generation_import)],
                    salt=SEL_CONFIRMATION, compress=True,
                )
                presenter_demandes([demande], situations=situations)
                for element in demande.elements_presentes:
                    decision, element.motif_prepare = donnees["decisions"][element.pk]
                    element.decision_preparee = Decision(decision)
                return render(request, "planning/confirmation_demande.html", {
                    "demande": demande, "preuve": preuve, "commentaire": donnees["commentaire"],
                    "requete": requete, "retour": retour,
                })
        else:
            raise ValidationError("Préparez un aperçu avant de confirmer la décision.")
    except ValidationError as erreur:
        formulaire.add_error(None, erreur)
        status = 409
    except (OperationalError, IntegrityError):
        formulaire.add_error(None, CONFLIT)
        status = 409

    return afficher_demandes(request, formulaire_erreur=formulaire, identifiant=identifiant,
                             erreur="La décision n’a pas été enregistrée." if action != "corriger" else "",
                             status=status, selection=identifiant)
