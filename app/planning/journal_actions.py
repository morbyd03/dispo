"""Consultation des événements enregistrés, avec projection en lecture seule."""
from datetime import datetime, time

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import BigIntegerField, Case, F, OuterRef, Q, Subquery, Value, When
from django.db.models.fields.json import KeyTextTransform
from django.db.models.functions import Cast, Coalesce, Concat, Lower, NullIf, Trim
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.dateparse import parse_date
from django.utils.cache import patch_vary_headers
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from . import catalogue_habilitations as cat
from .autorisations import exiger_permission, habilitations_requete
from .models import Competence, DemandeProfil, ElementDemandeProfil, FonctionAgent, JournalAction, ProfilAgent
from .services.demandes_profil import demandes_visibles, droits_demandes

CATEGORIES = {
    "agents": "Agents", "fonctions": "Fonctions", "qualifications": "Qualifications",
    "habilitations": "Habilitations", "demandes": "Demandes", "securite": "Sécurité",
    "configuration": "Configuration", "csv": "Import/export", "maintenance": "Maintenance",
    "disponibilites": "Disponibilités",
    "autres": "Autres",
}
ACTIONS = {
    "disponibilites": {
        "disponibilite.declarer": "Déclarer une disponibilité",
        "disponibilite.modifier": "Modifier une disponibilité",
        "disponibilite.supprimer": "Supprimer une disponibilité",
        "disponibilite.supprimer_jours": "Supprimer des disponibilités",
        "disponibilite.copier": "Copier des disponibilités",
        "disponibilite.effacer_futur_reactivation": "Retirer les disponibilités à la réactivation",
    },
    "agents": {
        "agent.creer": "Créer un agent", "agent.modifier": "Modifier la fiche",
        "agent.rattacher": "Rattacher un profil", "agent.activer": "Activer un agent",
        "agent.desactiver": "Désactiver un agent", "agent.identite_validee": "Modifier l’identité",
        "profil.telephone": "Modifier le téléphone", "profil.photo.ajouter": "Ajouter une photo",
        "profil.photo.remplacer": "Remplacer la photo", "profil.photo.supprimer": "Supprimer la photo",
    },
    "fonctions": {"fonction.attribuer": "Attribuer une fonction", "fonction.retirer": "Retirer une fonction"},
    "qualifications": {
        "competence.attribuer": "Attribuer une qualification", "competence.retirer": "Retirer une qualification",
        "competence.modifier": "Modifier les dates d’une qualification",
    },
    "habilitations": {
        "agent.modifier_droits": "Modifier les habilitations",
        "habilitation.profil.enregistrer": "Enregistrer un profil d’habilitations",
        "habilitation.profil.archiver": "Archiver un profil d’habilitations",
        "habilitation.profil.reactiver": "Réactiver un profil d’habilitations",
        "habilitation.profil.supprimer": "Supprimer un profil d’habilitations",
    },
    "demandes": {
        "demande_profil.creer": "Déposer une demande",
        "demande_profil.acceptee": "Valider une demande",
        "demande_profil.partielle": "Accepter partiellement une demande",
        "demande_profil.refusee": "Refuser une demande",
        "demande_profil.annulee": "Annuler une demande",
        "demande_profil.obsolete": "Clôturer une demande obsolète",
        "demande_profil.satisfaite": "Clôturer une demande déjà satisfaite",
    },
    "securite": {
        "agent.definir_mot_de_passe": "Définir un mot de passe provisoire",
        "compte.preparer_lien": "Préparer un lien de connexion",
        "compte.revoquer_sessions": "Révoquer les sessions d’un agent",
        "compte.revoquer_sessions_habilitations": "Révoquer les sessions après modification des habilitations",
        "compte.deconnecter_sessions": "Fermer ses sessions",
        "compte.modifier_securite_technique": "Modifier un compte technique",
        "compte.recuperer_par_courriel": "Récupérer un compte par e-mail",
        "compte.preparer_changement_email": "Préparer un changement d’adresse e-mail",
    },
    "configuration": {},
    "csv": {"agent.importer": "Importer un agent par CSV"},
    "maintenance": {
        "compte.recuperation_technique": "Récupérer un compte par maintenance",
        "habilitation.migration_groupe_reserve": "Reprendre le groupe réservé",
    },
}
for operation, libelle in (
    ("creer", "Créer"), ("modifier", "Modifier"), ("archiver", "Archiver"),
    ("reactiver", "Réactiver"), ("supprimer", "Supprimer"),
):
    for catalogue, objet in (
        ("grades", "un grade"), ("fonctions", "une fonction"),
        ("qualifications", "une qualification"), ("categories-qualifications", "une catégorie de qualifications"),
    ):
        ACTIONS["configuration"][f"referentiel.{catalogue}.{operation}"] = f"{libelle} {objet}"
    ACTIONS["configuration"][f"statut_disponibilite.{operation}"] = f"{libelle} un statut de disponibilité"

LIBELLES = {code: libelle for actions in ACTIONS.values() for code, libelle in actions.items()}
RESULTATS = {
    "demande_profil.creer": ("attente", "Mise en attente"),
    "demande_profil.acceptee": ("valide", "Validation"),
    "demande_profil.partielle": ("attente", "Acceptation partielle"),
    "demande_profil.refusee": ("refuse", "Refus"),
}
COLONNES = {
    "date": ("Date et heure", "date_action"), "categorie": ("Catégorie", "categorie"),
    "action": ("Action", "action_lisible"), "agent": ("Agent cible", "agent_lisible"),
    "auteur": ("Auteur", "auteur_lisible"), "resultat": ("Résultat", "resultat_lisible"),
}


class FiltresJournal(forms.Form):
    recherche = forms.CharField(label="Rechercher dans le journal", max_length=150, required=False,
                               widget=forms.TextInput(attrs={"type": "search"}))
    debut = forms.DateField(label="Du", required=False, widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))
    fin = forms.DateField(label="Au", required=False, widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))
    categorie = forms.ChoiceField(label="Catégorie", choices=[("", "Toutes"), *CATEGORIES.items()], required=False)
    action = forms.ChoiceField(label="Type d’action",
                               choices=[("", "Tous"), *sorted(LIBELLES.items(), key=lambda choix: choix[1]),
                                        ("autres", "Actions historiques non répertoriées")], required=False)
    auteur = forms.CharField(label="Auteur", max_length=150, required=False)
    agent = forms.CharField(label="Agent cible", max_length=150, required=False)

    def clean_fin(self):
        debut, fin = self.cleaned_data.get("debut"), self.cleaned_data.get("fin")
        if debut and fin and debut > fin:
            raise forms.ValidationError("La fin de période doit suivre son début.")
        return fin


def nom_lisible(prefixe=""):
    return Coalesce(
        NullIf(Trim(Concat(F(prefixe + "first_name"), Value(" "), F(prefixe + "last_name"))), Value("")),
        F(prefixe + "username"),
    )


def projection_journal():
    utilisateurs = get_user_model().objects
    profils = ProfilAgent.objects.filter(pk=OuterRef("objet_id"))
    demandes = DemandeProfil.objects.filter(pk=OuterRef("objet_id"))
    # La trace de qualification contient le profil même après un retrait.
    profil_qualification = Coalesce(
        KeyTextTransform("profil_id", "details"),
        KeyTextTransform("profil_id", KeyTextTransform("avant", "details")),
    )
    profil_trace = ProfilAgent.objects.filter(pk=Cast(OuterRef("profil_qualification"), BigIntegerField()))
    return JournalAction.objects.annotate(
        profil_qualification=profil_qualification,
        cible_id=Case(
            When(type_objet="planning.profilagent", then=Subquery(profils.values("utilisateur_id"))),
            When(type_objet="planning.demandeprofil", then=Subquery(demandes.values("demandeur_id"))),
            When(type_objet="auth.user", then=F("objet_id")),
            When(type_objet="planning.competenceagent", action__in=ACTIONS["qualifications"],
                 then=Subquery(profil_trace.values("utilisateur_id"))),
            output_field=BigIntegerField(),
        ),
        agent_lisible=Subquery(utilisateurs.filter(pk=OuterRef("cible_id")).annotate(
            nom=nom_lisible()).values("nom")),
        auteur_lisible=nom_lisible("auteur__"),
        categorie=Case(*(When(action__in=actions, then=Value(CATEGORIES[code]))
                         for code, actions in ACTIONS.items() if actions), default=Value("Autres")),
        action_lisible=Case(*(When(action=code, then=Value(libelle)) for code, libelle in LIBELLES.items()),
                            default=Value("Action historique non répertoriée")),
        resultat_lisible=Case(*(When(action=code, then=Value(libelle)) for code, (_, libelle) in RESULTATS.items()),
                              default=Value("—")),
    )


def filtrer_journal(journal, filtres):
    for champ, comparateur, limite in (("debut", "gte", time.min), ("fin", "lte", time.max)):
        if date := filtres.get(champ):
            journal = journal.filter(**{f"date_action__{comparateur}":
                                         timezone.make_aware(datetime.combine(date, limite))})
    if categorie := filtres.get("categorie"):
        journal = journal.filter(categorie=CATEGORIES[categorie])
    if action := filtres.get("action"):
        journal = journal.exclude(action__in=LIBELLES) if action == "autres" else journal.filter(action=action)
    for champ in ("auteur", "agent"):
        if valeur := filtres.get(champ):
            journal = journal.filter(**{f"{champ}_lisible__icontains": valeur})
    if recherche := filtres.get("recherche"):
        for mot in recherche.split():
            journal = journal.filter(
                Q(agent_lisible__icontains=mot) | Q(auteur_lisible__icontains=mot)
                | Q(categorie__icontains=mot) | Q(action_lisible__icontains=mot)
                | Q(resultat_lisible__icontains=mot)
            )
    return journal


def etat_detail(evenement, cle):
    if not isinstance(evenement.details, dict):
        return {}
    etat = evenement.details.get(cle, evenement.details)
    return etat if isinstance(etat, dict) else {}


def references_details(evenements):
    fonctions, qualifications = set(), set()
    for evenement in evenements:
        if evenement.action in ACTIONS["fonctions"]:
            pk = etat_detail(evenement, "avant").get("fonction_id")
            if type(pk) is int:
                fonctions.add(pk)
        if evenement.action in ACTIONS["qualifications"]:
            pk = etat_detail(evenement, "avant").get("competence_id")
            if type(pk) is int:
                qualifications.add(pk)
    return FonctionAgent.objects.in_bulk(fonctions), Competence.objects.in_bulk(qualifications)


def dates_qualification(etat):
    dates = []
    for cle, libelle in (("date_validation", "Validation"), ("date_expiration", "Expiration")):
        brut = etat.get(cle)
        try:
            date = parse_date(brut) if isinstance(brut, str) else None
        except ValueError:
            date = None
        dates.append(f"{libelle} · {date:%d/%m/%Y}" if date else f"{libelle} non renseignée")
    return " · ".join(dates)


def presenter_details(evenement, fonctions, qualifications):
    # Le JSON historique n’est jamais rendu ni indexé en texte libre.
    details = etat_detail(evenement, "")
    if evenement.action in ACTIONS["disponibilites"]:
        return tuple(
            f"{titre} · {date_format(timezone.localtime(datetime.fromisoformat(debut)), 'd/m/Y H:i:s')}"
            f" → {date_format(timezone.localtime(datetime.fromisoformat(fin)), 'd/m/Y H:i:s')} · statut {statut}"
            for cle, titre in (("avant", "Avant"), ("apres", "Après"))
            for debut, fin, statut in details.get(cle, ())
        )
    if evenement.action in ACTIONS["demandes"]:
        libelles = []
        if details.get("auto_traitement") is True:
            libelles.append("Décision sur sa propre demande")
        decisions = details.get("elements", [])
        if isinstance(decisions, list) and decisions and all(isinstance(d, dict) for d in decisions):
            acceptes = sum(d.get("decision") == "accepte" for d in decisions)
            refuses = sum(d.get("decision") == "refuse" for d in decisions)
            libelles.append(f"{acceptes} accepté(s) · {refuses} refusé(s)")
        return libelles
    champs = {
        "nom": "Nom", "prenom": "Prénom", "matricule": "Matricule", "grade": "Grade",
        "grade_id": "Grade", "telephone": "Téléphone", "fonctions_ids": "Fonctions",
    }
    if evenement.action == "agent.identite_validee" and isinstance(details.get("champ"), str):
        return (champs[details["champ"]],) if details["champ"] in champs else ()
    libelles = []
    for cle, libelle in (
        ("sessions_revoquees", "Sessions révoquées"),
        ("reconnexion_requise", "Reconnexion nécessaire"),
        ("changement_requis", "Changement de mot de passe obligatoire"),
    ):
        if details.get(cle) is True:
            libelles.append(libelle)
    if evenement.action in {"agent.modifier", "agent.importer"}:
        changements = details.get("changements", ())
        if isinstance(changements, (list, dict)):
            libelles.extend(libelle for champ, libelle in champs.items() if champ in changements)
    elif evenement.action in ACTIONS["fonctions"]:
        pk = details.get("fonction_id")
        if type(pk) is int and pk in fonctions:
            libelles.append(f"Fonction · {fonctions[pk].nom}")
    elif evenement.action in ACTIONS["qualifications"]:
        avant = etat_detail(evenement, "avant")
        pk = avant.get("competence_id")
        if type(pk) is int and pk in qualifications:
            libelles.append(f"Qualification · {qualifications[pk].nom}")
        if "date_validation" in avant or "date_expiration" in avant:
            if evenement.action == "competence.modifier":
                libelles.extend((f"Avant · {dates_qualification(avant)}",
                                 f"Après · {dates_qualification(etat_detail(evenement, 'apres'))}"))
            else:
                libelles.append(dates_qualification(avant))
    if evenement.action in ACTIONS["agents"] | ACTIONS["fonctions"] | ACTIONS["qualifications"]:
        if details.get("modification_personnelle") is True:
            libelles.append("Modification de ses propres informations")
    if evenement.action.startswith("habilitation.profil.") and isinstance(details.get("titulaires"), list):
        libelles.append(f"Titulaires concernés · {len(details['titulaires'])}")
    return libelles


@login_required
@never_cache
@require_safe
def consulter_journal(request):
    droits = habilitations_requete(request)
    exiger_permission(request.user, cat.JOURNAL, droits=droits)
    tri = request.GET.get("tri", "date")
    if tri not in COLONNES:
        tri = "date"
    ordre = request.GET.get("ordre", "desc" if tri == "date" else "asc")
    if ordre not in {"asc", "desc"}:
        ordre = "desc" if tri == "date" else "asc"
    formulaire = FiltresJournal(request.GET)
    journal = projection_journal()
    journal = filtrer_journal(journal, formulaire.cleaned_data) if formulaire.is_valid() else journal.none()
    champ = COLONNES[tri][1]
    expression = F(champ) if tri == "date" else Lower(champ)
    principal = expression.asc(nulls_last=True) if ordre == "asc" else expression.desc(nulls_last=True)
    departage = ("-pk",) if tri == "date" else ("-date_action", "-pk")
    page = Paginator(journal.order_by(principal, *departage), 25).get_page(request.GET.get("page"))
    fonctions, qualifications = references_details(page)
    actions_liees = ACTIONS["fonctions"] | ACTIONS["qualifications"] | {"agent.identite_validee": ""}
    elements_lies = {
        evenement.pk: etat_detail(evenement, "").get("element_demande_id")
        for evenement in page if evenement.action in actions_liees
    }
    elements = ElementDemandeProfil.objects.in_bulk({pk for pk in elements_lies.values() if type(pk) is int})
    demandes_accessibles = set(demandes_visibles(droits_demandes(request.user, droits=droits)).filter(
        pk__in={element.demande_id for element in elements.values()},
    ).values_list("pk", flat=True))
    for evenement in page:
        if (
            evenement.action in ACTIONS["disponibilites"]
            and evenement.cible_id != request.user.pk
            and cat.HISTORIQUE_DISPONIBILITES not in droits
        ):
            evenement.informations = ()
        else:
            evenement.informations = presenter_details(evenement, fonctions, qualifications)
        evenement.etat_visuel = RESULTATS.get(evenement.action, ("neutre", ""))[0]
        evenement.couleur_categorie = next(
            (code for code, libelle in CATEGORIES.items() if libelle == evenement.categorie), "autres",
        )
        element_id = elements_lies.get(evenement.pk)
        element = elements.get(element_id) if type(element_id) is int else None
        if element and element.demande_id in demandes_accessibles:
            evenement.url_demande = reverse("traiter_demande_profil", args=[element.demande_id])
    parametres = request.GET.copy()
    parametres.pop("page", None)
    colonnes = []
    for cle, (libelle, _) in COLONNES.items():
        criteres = parametres.copy()
        sens = "desc" if (tri == cle and ordre == "asc") or (tri != cle and cle == "date") else "asc"
        criteres["tri"] = cle
        criteres["ordre"] = sens
        colonnes.append((cle, libelle, f"?{criteres.urlencode()}"))
    fragment = request.headers.get("X-Dispo-Resultats") == "1"
    donnees = {
        "formulaire": formulaire, "page": page, "tri": tri, "ordre": ordre,
        "colonnes": colonnes, "filtres": parametres.urlencode(), "url_journal": reverse("journal_actions"),
    }
    reponse = render(request, "planning/_resultats_journal.html" if fragment else "planning/journal_actions.html", donnees)
    if fragment:
        reponse["X-Dispo-Resultats"] = "1"
    patch_vary_headers(reponse, ["X-Dispo-Resultats"])
    return reponse
