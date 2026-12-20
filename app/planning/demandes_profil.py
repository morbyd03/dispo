from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError, OperationalError, transaction
from django.db.models import Count, Exists, Min, OuterRef, Q, Value
from django.db.models.functions import Concat
from django.utils import formats
from django.utils.dateparse import parse_date
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.utils.crypto import salted_hmac
from django.utils.cache import patch_vary_headers
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_POST

from .filtres_agents import CleAlphabetique
from .formulaires_profil import ChangementEmailForm, DemandeProfilForm, VerificationEmailForm
from .autorisations import exiger_cible_operationnelle, habilitations_requete
from .securite_sessions import actualiser_utilisateur_session
from .models import DemandeProfil, ElementDemandeProfil, Grade, SecuriteCompte
from .services.demandes_profil import (
    CONFLIT_APERCU, NATURES_ADMINISTRATIVES, Decision, Etat, Nature, annuler_demande,
    cause_classement, charger_situations_demandes, contexte_element, creer_demande_groupee, decider_element,
    demandes_avec_elements, demandes_visibles, droits_demandes, verifier_decision_element,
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
        # Format compact des cartes par catégorie (C6.6) : seules les dates renseignées sont citées.
        dates = [f"{libelle} {formats.date_format(parse_date(date), 'd/m/Y')}"
                 for libelle, date in zip(("Début", "Fin"), valeur) if date]
        return " · ".join(dates) or "Attribuée, sans date"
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
            creer_demande_groupee(auteur_id=auteur.pk, nature=nature, propositions=formulaire.cleaned_data["propositions"])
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


def preparer_cartes(request, demandes, *, confirmation=None):
    """Prépare chaque élément en attente : commandes disponibles, cause de classement et preuve de préparation.

    confirmation : état de la ligne en cours de confirmation (élément, décision, preuve, motif saisi, erreur).
    """
    situations = charger_situations_demandes(demandes)
    droits = droits_demandes(request.user, droits=habilitations_requete(request))
    confirmation = confirmation or {}
    for demande in demandes:
        demande.personnelle = demande.demandeur_id == request.user.pk
        for element in demande.elements.all():
            if element.decision:
                continue
            situation = situations[element.pk]
            element.cause_classement = cause_classement(situation)
            element.acceptable = not situation.blocage
            revision = contexte_element(demande, element, droits, situation)
            element.preuve = signing.dumps([*cle_preuve(request, demande), element.pk, revision], salt=SEL_PREPARATION)
            if confirmation.get("element") == element.pk:
                element.confirmation = confirmation
    return presenter_demandes(demandes, situations=situations)


def regrouper_par_agent(demandes):
    """C6.6-O02 : une carte par agent ; ses dossiers (natures distinctes) restent distincts dans la carte."""
    cartes = {}
    for demande in demandes:
        cartes.setdefault(demande.demandeur_id, {"agent": demande.demandeur, "dossiers": []})["dossiers"].append(demande)
    return list(cartes.values())


def reponse_partielle(request):
    """Requête du script de la liste : seule la zone des résultats est renvoyée."""
    return request.headers.get("X-Dispo-Resultats") == "1"


def afficher_demandes(request, *, confirmation=None, erreur="", status=200, selection=None, annonce=""):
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
    # A-4 : le compteur porte sur les éléments restant à traiter.
    totaux = attente.aggregate(
        demandes=Count("pk", distinct=True), agents=Count("demandeur", distinct=True),
        elements=Count("elements", filter=Q(elements__decision="")),
    )
    # Pagination par agent : tous les dossiers en attente d'un agent restent sur la même page et dans la même carte.
    agents = attente.order_by().values("demandeur").annotate(premier=Min("cree_le")).order_by("premier", "demandeur")
    pagination_attente = Paginator(agents, 25)
    pagination_attente.count = totaux["agents"]
    page_attente = pagination_attente.get_page(request.GET.get("attente"))
    dossiers = list(attente.filter(demandeur__in=[ligne["demandeur"] for ligne in page_attente.object_list]))
    rang = {ligne["demandeur"]: index for index, ligne in enumerate(page_attente.object_list)}
    dossiers.sort(key=lambda demande: rang[demande.demandeur_id])
    page = Paginator(historique, 25).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    requete_historique = query.urlencode()
    query = request.GET.copy()
    query.pop("attente", None)
    fragment = selection is None and reponse_partielle(request)
    reponse = render(
        request, "planning/_resultats_demandes.html" if fragment else "planning/demandes_a_traiter.html", {
        "page": page, "page_attente": page_attente,
        "nombre_elements_attente": totaux["elements"], "nombre_agents_attente": totaux["agents"],
        "cartes_agents": regrouper_par_agent(preparer_cartes(request, dossiers, confirmation=confirmation)),
        "historique": presenter_demandes(page.object_list), "filtres": requete_historique,
        "filtres_attente": query.urlencode(), "requete": request.GET.urlencode(),
        "natures": [(code, nom) for code, nom in Nature.choices if code != Nature.EMAIL],
        "etats": [(code, nom) for code, nom in Etat.choices if code != Etat.VERIFICATION],
        "agent_filtre": agent, "nature_filtre": nature, "etat_filtre": etat,
        "erreur_decision": erreur, "demande_selectionnee": selection, "annonce_decision": annonce,
    }, status=status)

    patch_vary_headers(reponse, ["X-Dispo-Resultats"])
    if fragment:
        reponse["X-Dispo-Resultats"] = "1"
    return reponse


@login_required
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def demandes_a_traiter(request):
    """Liste des demandes. C6.6-O02 : les décisions prises depuis la liste y restent, filtres et position compris."""
    if request.method == "GET":
        return afficher_demandes(request)
    identifiant = request.POST.get("demande", "")
    if not (identifiant.isascii() and identifiant.isdecimal()):
        return afficher_demandes(request, erreur="Demande introuvable.", status=409)
    demande = get_object_or_404(liste_autorisee(request), pk=int(identifiant))
    return decider_sur_ligne(request, demande, depuis_liste=True)


@login_required
@never_cache
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def traiter_demande(request, identifiant):
    """Page de détail d'une demande, conservée pour les accès directs."""
    demande = get_object_or_404(liste_autorisee(request), pk=identifiant)
    if request.method == "GET":
        return afficher_demandes(request, selection=identifiant)
    return decider_sur_ligne(request, demande, depuis_liste=False)


def decider_sur_ligne(request, demande, *, depuis_liste):
    """Décision sur un élément (C6-O06) : préparation, puis confirmation explicite sur la ligne.

    Depuis la liste, chaque réponse réaffiche la liste filtrée ; depuis la page de détail, la page de détail.
    """
    selection = None if depuis_liste else demande.pk
    requete = request.GET.urlencode()
    retour = reverse("demandes_a_traiter") if depuis_liste else reverse("traiter_demande_profil", args=[demande.pk])
    if requete:
        retour += "?" + requete
    if demande.etat != Etat.ATTENTE:
        return afficher_demandes(request, erreur="Cette demande a déjà été traitée.", status=409, selection=selection)

    element_id = request.POST.get("element", "")
    element = next((e for e in demande.elements.all() if element_id.isascii() and element_id.isdecimal()
                    and e.pk == int(element_id)), None)
    if element is None:
        return afficher_demandes(request, erreur="Élément introuvable dans cette demande.", status=409,
                                 selection=selection)
    action = request.POST.get("action")
    decision = request.POST.get("decision", "")
    motif = request.POST.get("motif", "")
    confirmation = {"element": element.pk, "decision": decision, "motif": motif}
    try:
        if element.decision:
            raise ValidationError("Cet élément a déjà été traité.")
        situation = charger_situations_demandes([demande])[element.pk]
        droits = droits_demandes(request.user, droits=habilitations_requete(request))
        revision = contexte_element(demande, element, droits, situation)
        if action == "preparer":
            if decision not in Decision.values:
                raise ValidationError("Choisissez une décision explicite.")
            element_preuve, ancienne_revision = lire_preuve(request, demande, SEL_PREPARATION)
            if element_preuve != element.pk or ancienne_revision != revision:
                raise ValidationError(CONFLIT_APERCU)
            # Contrôles anticipés, sans le motif qui se saisit à l'étape suivante.
            if decision == Decision.ACCEPTE and situation.blocage:
                raise ValidationError(f"Acceptation impossible. {situation.blocage}")
            if decision == Decision.CLASSE and not cause_classement(situation):
                raise ValidationError("Le classement sans suite est réservé aux demandes devenues sans objet "
                                      "ou dont la situation a changé depuis le dépôt.")
            securite, _ = SecuriteCompte.objects.get_or_create(utilisateur=request.user)
            confirmation.update({
                "preuve": signing.dumps([*cle_preuve(request, demande), element.pk, revision, decision,
                                         str(securite.generation_import)], salt=SEL_CONFIRMATION),
                "motif": cause_classement(situation) if decision == Decision.CLASSE else "",
            })
            return afficher_demandes(request, confirmation=confirmation, selection=selection)
        if action == "confirmer":
            element_preuve, ancienne_revision, decision, generation = lire_preuve(request, demande, SEL_CONFIRMATION)
            confirmation.update({"decision": decision, "preuve": request.POST["preuve"]})
            if element_preuve != element.pk or ancienne_revision != revision:
                raise ValidationError(CONFLIT_APERCU)
            if request.POST.get("confirmation") != "oui":
                raise ValidationError("Confirmez explicitement la décision.")
            personnelle = request.POST.get("confirmer_personnel") == "on"
            verifier_decision_element(demande, situation, decision, motif, personnelle, request.user)
            with transaction.atomic():
                if not actualiser_utilisateur_session(request):
                    return redirect("login")
                if not SecuriteCompte.objects.filter(utilisateur=request.user, generation_import=generation).exists():
                    raise ValidationError(CONFLIT_APERCU)
                demande, element = decider_element(
                    auteur_id=request.user.pk, identifiant=demande.pk, element_id=element.pk, decision=decision,
                    revision=ancienne_revision, motif=motif, confirmer_personnel=personnelle,
                )
            annonce = f"{element.libelle_reference} · {element.get_decision_display()}."
            if depuis_liste and reponse_partielle(request):
                # Zone des résultats actualisée sur place (compteurs, cartes, historique) ; pas de redirection.
                return afficher_demandes(request, annonce=annonce)
            messages.success(request, annonce)
            if depuis_liste:
                encore = demande.etat == Etat.ATTENTE or liste_autorisee(request).filter(
                    etat=Etat.ATTENTE, demandeur_id=demande.demandeur_id).exists()
                retour += f"#agent-{demande.demandeur_id}" if encore else "#en-attente"
            return redirect(retour)
        raise ValidationError("Préparez la décision avant de la confirmer.")
    except ValidationError as erreur:
        confirmation["erreur"] = " ".join(erreur.messages)
    except (OperationalError, IntegrityError):
        confirmation["erreur"] = CONFLIT
    if not confirmation.get("preuve") or CONFLIT_APERCU in confirmation["erreur"]:
        confirmation = {"element": element.pk, "erreur": confirmation["erreur"]}
    return afficher_demandes(request, confirmation=confirmation, erreur="La décision n’a pas été enregistrée.",
                             status=409, selection=selection)
