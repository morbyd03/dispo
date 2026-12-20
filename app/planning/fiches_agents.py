"""Présentation commune des fiches de l’annuaire et du profil personnel."""
from itertools import groupby

from django.core.exceptions import PermissionDenied
from django.db.models import Case, CharField, F, Prefetch, Q, Value, When
from django.http import QueryDict
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import urlencode

from . import catalogue_habilitations as cat
from .autorisations import (
    ADMINISTRATION, administrateurs_actifs, charger_attributions, exiger_gestion_compte, habilitations_requete,
    peut_consulter_annuaire, peut_gerer_fonctions, peut_gerer_qualifications,
    profils_visibles_annuaire, sensibilite_habilitations,
)
from .demandes_profil import Etat, Nature, TYPES_DEMANDE, presenter_demandes
from .filtres_agents import FiltresAnnuaireForm, TRIS_AGENTS
from .formulaires_profil import ChangementEmailForm, PhotoPersonnelleForm, TelephonePersonnelForm
from .formulaires_securite import ChangementMotDePasseForm
from .formulaires_agents import QualificationsAgentForm
from .models import (
    DemandeProfil, FonctionAgent, ProfilHabilitation, ordre_categories_qualifications,
)
from .preferences_calendrier import reglages_profil
from .qualifications import LIBELLES_ETATS_QUALIFICATION, SYMBOLES_QUALIFICATIONS, etat_affiche_qualification
from .services.agents import verifier_gestion_statut
from .services.competences import empreinte_qualifications
from .services.demandes_profil import demandes_avec_elements, droits_demandes


def lire_fiche(request, pk, *, droits):
    if not peut_consulter_annuaire(request.user, droits=droits):
        raise PermissionDenied("Accès interdit.")
    return get_object_or_404(chargement_fiches(profils_visibles_annuaire(droits), droits), pk=pk)


def coordonnees_annuaire(profils, droits):
    """Masque les coordonnées des profils désactivés en lecture opérationnelle."""
    coordonnees_limitees = cat.CONSULTER not in droits and cat.CONSULTER_QUALIFICATIONS in droits

    def coordonnee(champ):
        if coordonnees_limitees:
            return Case(
                When(utilisateur__is_active=True, then=F(champ)), default=Value(""), output_field=CharField(),
            )
        return F(champ)

    photo_presente = ~Q(photo="")
    if coordonnees_limitees:
        photo_presente &= Q(utilisateur__is_active=True)
    return profils.defer("telephone", "utilisateur__email", "photo").annotate(
        telephone_annuaire=coordonnee("telephone"),
        courriel_annuaire=coordonnee("utilisateur__email"),
        photo_annuaire=photo_presente,
    )


def chargement_fiches(profils, droits):
    profils = profils.select_related("utilisateur", "grade").defer(
        "utilisateur__password", "utilisateur__date_joined", "utilisateur__last_login",
    ).prefetch_related(Prefetch(
        "fonctions", queryset=FonctionAgent.objects.only("nom", "active"),
    ))
    if cat.CONSULTER in droits:
        profils = profils.annotate(etat_annuaire=TRIS_AGENTS["statut"])
    else:
        profils = coordonnees_annuaire(profils, droits)
    return profils


def parametres_retour(request):
    matrice = request.GET.get("matrice")
    if matrice in {"fonctions", "qualifications", "profils", "individuelles", "gestion"}:
        return {"matrice": matrice, "retour_matrice": request.GET.get("retour_matrice", "")}
    return {"retour": request.GET["retour"]} if "retour" in request.GET else {}


def url_profil(request, *, rubrique=None, edition=None, navigation=None):
    parametres = navigation.copy() if navigation is not None else parametres_retour(request)
    if rubrique and ("matrice" in parametres or rubrique in {"compte-securite", "mes-demandes"}):
        parametres["rubrique"] = rubrique
    if edition:
        parametres["edition"] = edition
    return (reverse("mon_profil") + ("?" + urlencode(parametres) if parametres else "")
            + ("#" + rubrique if rubrique else ""))


def url_fiche(request, profil, *, rubrique=None, edition=None, navigation=None):
    if request.user.pk == profil.utilisateur_id:
        return url_profil(request, rubrique=rubrique, edition=edition, navigation=navigation)
    parametres = navigation.copy() if navigation is not None else parametres_retour(request)
    if rubrique and "matrice" in parametres:
        parametres["rubrique"] = rubrique
    if edition:
        parametres["edition"] = edition
    return (reverse("modifier_agent", args=[profil.pk]) + ("?" + urlencode(parametres) if parametres else "")
            + ("#" + rubrique if rubrique else ""))


def rubrique_matrice(request):
    rubrique = request.GET.get("rubrique")
    if "matrice" in parametres_retour(request) and rubrique in {"fonctions", "qualifications", "habilitations"}:
        return rubrique
    return "identite"


def retour_matrice(request, profil, droits):
    parametres = parametres_retour(request)
    matrice = parametres.get("matrice")
    args = []
    if matrice in {"profils", "individuelles", "gestion"} and ADMINISTRATION in droits:
        route, args = "matrice_habilitations", [matrice]
    elif matrice == "fonctions" and peut_gerer_fonctions(request.user, droits=droits):
        route = "fonctions_collectives"
    elif matrice == "qualifications" and peut_gerer_qualifications(request.user, droits=droits):
        route = "qualifications_collectives"
    else:
        return ""
    criteres = QueryDict(parametres["retour_matrice"], mutable=True)
    champs = {"recherche", "grade", "fonction", "tri", "ordre", "desactives"}
    if matrice == "gestion":
        champs = {"recherche", "tri", "ordre", "archives"}
    if matrice == "qualifications":
        champs |= {"categorie", "qualification"}
    for champ in criteres.keys() - champs:
        del criteres[champ]
    return reverse(route, args=args) + ("?" + criteres.urlencode() if criteres else "") + (f"#agent-{profil.pk}" if matrice != "gestion" else "")


def retour_annuaire(request, profil, droits):
    administratif = cat.CONSULTER in droits
    filtres = FiltresAnnuaireForm(
        QueryDict(request.GET.get("retour", "")), avec_statut=administratif,
        avec_desactives=administratif or cat.CONSULTER_QUALIFICATIONS in droits,
    )
    filtres.is_valid()
    retour = filtres.retour()
    return (
        reverse("liste_agents") + ("?" + retour if retour else "")
        + (f"#agent-{profil.pk}" if profil else "")
    )


def qualifications_detenues(profil, *, formulaire=None):
    if formulaire is not None:
        attributions = (formulaire.attributions[c.pk] for c in formulaire.catalogue if c.pk in formulaire.attributions)
    else:
        attributions = profil.attributions_competences.select_related("competence__categorie").only(
            "profil_id", "date_validation", "date_expiration", "competence__nom", "competence__active",
            "competence__categorie__nom", "competence__categorie__active",
        ).order_by(
            *ordre_categories_qualifications("competence__"), "competence__nom", "pk",
        )
    reference = timezone.localdate()
    groupes = []
    for _, attributions_categorie in groupby(attributions, key=lambda a: a.competence.categorie_id):
        lignes = list(attributions_categorie)
        for attribution in lignes:
            attribution.code_etat = etat_affiche_qualification(attribution, reference)
            attribution.etat_validite = LIBELLES_ETATS_QUALIFICATION[attribution.code_etat]
            attribution.symbole_validite = SYMBOLES_QUALIFICATIONS[attribution.code_etat]
        groupes.append((lignes[0].competence.libelle_categorie, lignes))
    return groupes


def autorise(service, *args, **kwargs):
    try:
        service(*args, **kwargs)
    except PermissionDenied:
        return False
    return True


def droit_courriel(agent):
    return cat.RECUPERATION if agent.has_usable_password() else cat.ACTIVATION


def actions_compte(auteur, agent, droits, cible_protegee, recuperation):
    controles = {"droits": droits, "cible_protegee": cible_protegee}
    return {
        "peut_changer_statut": cat.STATUT in droits and autorise(
            verifier_gestion_statut, auteur, agent, **controles,
        ),
        "peut_definir_mot_de_passe": cat.MOT_DE_PASSE in droits and autorise(
            exiger_gestion_compte, auteur, agent, cat.MOT_DE_PASSE, **controles,
        ),
        "peut_envoyer_lien": agent.is_active and bool(agent.email) and autorise(
            exiger_gestion_compte, auteur, agent, cat.RECUPERATION if recuperation else cat.ACTIVATION, **controles,
        ),
        "peut_revoquer": cat.REVOCATION in droits and autorise(
            exiger_gestion_compte, auteur, agent, cat.REVOCATION, **controles,
        ),
    }


def responsabilites(auteur, droits):
    demandes = droits_demandes(auteur, droits=droits)
    domaines_demandes = {
        cat.DEMANDE_GRADE: {Nature.GRADE},
        cat.DEMANDE_FONCTION: {Nature.FONCTION},
        cat.DEMANDE_QUALIFICATION: {Nature.QUALIFICATION},
    }
    outils = {
        cat.CONSULTER: "liste_agents", cat.CONSULTER_QUALIFICATIONS: "liste_agents",
        cat.CREER: "ajouter_agent", cat.MODIFIER: "liste_agents", cat.STATUT: "liste_agents",
        cat.FONCTION_AJOUT: "fonctions_collectives", cat.FONCTION_RETRAIT: "fonctions_collectives",
        cat.ACTIVATION: "liste_agents", cat.RECUPERATION: "liste_agents",
        cat.MOT_DE_PASSE: "liste_agents", cat.REVOCATION: "liste_agents",
        cat.IMPORT: "import_agents", cat.EXPORT: "export_agents",
        cat.DISPONIBILITES_AUTRUI: "planning_hebdomadaire",
        cat.HISTORIQUE_DISPONIBILITES: "planning_hebdomadaire",
        cat.JOURNAL: "journal_actions",
    }
    outils.update(dict.fromkeys(cat.PERMISSIONS_QUALIFICATIONS, "qualifications_collectives"))
    references = {
        cat.REFERENTIELS[modele]: reverse("liste_referentiel_agents", args=[catalogue])
        for modele, catalogue in (
            ("grade", "grades"), ("fonctionagent", "fonctions"), ("competence", "qualifications"),
            ("categoriequalification", "categories-qualifications"),
        )
    }
    references[cat.REFERENTIELS["statutdisponibilite"]] = reverse("liste_statuts_disponibilite")
    groupes = {}
    for cle, droit in cat.CATALOGUE.items():
        if cle not in droits or cle in domaines_demandes and not (demandes.keys() & domaines_demandes[cle]):
            continue
        if cle in references:
            url = references[cle]
        else:
            url = reverse("demandes_a_traiter" if cle in domaines_demandes else outils[cle])
        groupes.setdefault(droit.domaine, []).append((droit.libelle, url))
    if ADMINISTRATION in droits:
        groupes["Habilitations"] = [("Administrer les habilitations Dispo", reverse("liste_habilitations"))]
    return groupes


def habilitations_fiche(agent, attributions):
    groupes = {}
    effectifs = attributions.provenance(agent, inclure_inactifs=True)
    for cle, droit in cat.CATALOGUE.items():
        origines = effectifs.get(cle)
        if origines or cle in attributions.delegations:
            groupes.setdefault(droit.domaine, []).append({
                "libelle": droit.libelle, "origines": origines, "individuelle": cle in attributions.delegations,
            })
    return groupes


def afficher_fiche(request, profil, *, personnel=False, droits=None, rubrique="identite",
                  formulaire=None, empreinte=None, edition_telephone=False, telephone=None,
                  photo=None, apercu=None, compte=None, nouvelle_demande=None):
    auteur = request.user
    agent = auteur if personnel else profil.utilisateur
    if droits is None:
        droits = habilitations_requete(request)

    administratif = profil is not None and cat.CONSULTER in droits
    administration_habilitations = profil is not None and ADMINISTRATION in droits
    fonctions = profil.fonctions.all() if profil else ()
    telephone_visible = ""
    photo_visible = False
    courriel_visible = agent.email if personnel else ""
    if profil:
        if administratif:
            telephone_visible, photo_visible, courriel_visible = profil.telephone, bool(profil.photo), agent.email
        else:
            telephone_visible = profil.telephone_annuaire
            photo_visible = bool(profil.photo_annuaire)
            courriel_visible = profil.courriel_annuaire
    gerer_fonctions = profil is not None and peut_gerer_fonctions(auteur, droits=droits)
    gerer_qualifications = profil is not None and peut_gerer_qualifications(auteur, droits=droits)
    gerer_identite = profil is not None and cat.MODIFIER in droits
    formulaire_qualifications = None
    empreinte_formulaire = None
    if gerer_qualifications and not (rubrique == "qualifications" and apercu):
        if rubrique == "qualifications" and formulaire is not None:
            formulaire_qualifications, empreinte_formulaire = formulaire, empreinte
        else:
            formulaire_qualifications = QualificationsAgentForm(profil=profil, validateur=auteur, droits=droits)
            empreinte_formulaire = empreinte_qualifications(
                profil, catalogue=formulaire_qualifications.catalogue,
                attributions=formulaire_qualifications.attributions.values(),
            )
    donnees = {
        "profil": profil, "agent": agent, "personnel": personnel, "administratif": administratif,
        "afficher_coordonnees": personnel or agent.is_active or administratif,
        "telephone_visible": telephone_visible, "photo_visible": photo_visible, "courriel_visible": courriel_visible,
        "fonctions": fonctions,
        "formations": qualifications_detenues(profil, formulaire=formulaire_qualifications) if profil else (),
        "formulaire_qualifications": formulaire_qualifications, "empreinte_qualifications": empreinte_formulaire,
        "gerer_fonctions": gerer_fonctions, "gerer_qualifications": gerer_qualifications,
        "gerer_identite": gerer_identite,
        "edition_telephone": edition_telephone,
        "formulaire": formulaire, "rubrique": rubrique, "empreinte": empreinte, "apercu": apercu,
    }
    if profil:
        donnees["retour_matrice"] = retour_matrice(request, profil, droits)
        if not donnees["retour_matrice"] and (not personnel or "retour" in request.GET):
            donnees["retour_annuaire"] = retour_annuaire(request, profil, droits)
    parametres = parametres_retour(request)
    requete = "?" + urlencode(parametres) if parametres else ""
    donnees["parametres_annuaire"] = requete
    if profil:
        donnees.update({
            "edition_fonctions": url_fiche(request, profil, rubrique="fonctions", edition="fonctions"),
            "retour_rubrique": url_fiche(request, profil, rubrique=rubrique),
            "edition_qualifications": (
                url_profil(request, rubrique="qualifications", edition="qualifications") if personnel
                else reverse("qualifications_agent", args=[profil.pk]) + requete + "#qualifications"
            ),
            "retour_qualifications": url_fiche(request, profil, rubrique="qualifications"),
            "edition_habilitations": (
                url_profil(request, rubrique="habilitations", edition="habilitations") if personnel
                else reverse("droits_agent", args=[profil.pk]) + requete + "#habilitations"
            ),
        })
        if gerer_identite or personnel:
            donnees["edition_identite"] = url_fiche(
                request, profil, rubrique="identite", edition="identite" if gerer_identite else "telephone",
            )
    if personnel:
        demandes_personnelles = demandes_avec_elements(DemandeProfil.objects.filter(demandeur=auteur))
        nature_historique = request.GET.get("nature_historique", "")
        etat_historique = request.GET.get("etat_historique", "")
        if nature_historique in Nature.values:
            demandes_personnelles = demandes_personnelles.filter(nature=nature_historique)
        if etat_historique in Etat.values:
            demandes_personnelles = demandes_personnelles.filter(etat=etat_historique)
        demandes = presenter_demandes(demandes_personnelles)
        compte = compte or {}
        mot_de_passe = compte.get("mot_de_passe") or ChangementMotDePasseForm(auteur)
        mot_de_passe.fields["old_password"].widget.attrs.pop("autofocus", None)
        if profil and "email" not in compte:
            compte["email"] = ChangementEmailForm()
        donnees.update({
            "compte": {**compte, "mot_de_passe": mot_de_passe},
            "natures_historiques": Nature.choices, "etats_historiques": Etat.choices,
            "nature_historique": nature_historique, "etat_historique": etat_historique,
            "retour_compte": url_profil(request, rubrique="compte-securite"),
            "responsabilites": responsabilites(auteur, droits) if droits else {},
            "photo_form": photo if photo is not None else PhotoPersonnelleForm(),
            "edition_demandes": profil is not None,
            "types_demande": TYPES_DEMANDE,
            "nouvelle_demande": nouvelle_demande,
            "retour_demande": parametres,

            "demandes": [demande for demande in demandes if demande.nature != Nature.EMAIL or demande.etat != Etat.VERIFICATION],
            "verifications_email": [demande for demande in demandes if demande.nature == Nature.EMAIL and demande.etat == Etat.VERIFICATION],
        })
        if edition_telephone:
            donnees["telephone_form"] = telephone if telephone is not None else TelephonePersonnelForm(
                initial={"telephone": telephone_visible},
            )
    droits_compte = droits.keys() & {cat.STATUT, cat.ACTIVATION, cat.RECUPERATION, cat.MOT_DE_PASSE, cat.REVOCATION}
    if administration_habilitations or (administratif and droits_compte and not personnel):
        attributions = charger_attributions([agent])[agent.pk]
        if administratif and not personnel and droits_compte:
            recuperation = profil.etat_annuaire == 1
            donnees.update(actions_compte(
                auteur, agent, droits, sensibilite_habilitations(attributions.provenance(agent, inclure_inactifs=True)),
                recuperation,
            ))
            donnees["lien_recuperation"] = recuperation
        if administration_habilitations:
            from .habilitations import HabilitationsAgentForm, revision_fiche
            from .services.droits import etat_droits_agent, origines_heritees
            catalogue = {}
            codes_profils = {}
            for pk, nom, archive, revision, app, modele, code in ProfilHabilitation.objects.values_list(
                "pk", "nom", "archive", "revision", "groupe__permissions__content_type__app_label",
                "groupe__permissions__content_type__model", "groupe__permissions__codename",
            ):
                if pk not in catalogue:
                    catalogue[pk] = ProfilHabilitation(pk=pk, nom=nom, archive=archive, revision=revision)
                    codes_profils[pk] = []
                identifiant = f"{app}.{code}"
                attendu = "competenceagent" if identifiant in cat.PERMISSIONS_QUALIFICATIONS else "profilhabilitation"
                if not archive and identifiant in cat.CATALOGUE and modele == attendu:
                    codes_profils[pk].append(identifiant)
            catalogue = list(catalogue.values())
            form_droits = formulaire if rubrique == "habilitations" and formulaire is not None else HabilitationsAgentForm(
                agent=profil, initial=etat_droits_agent(agent, attributions=attributions), catalogue=catalogue,
            )
            form_droits.origines = {code: origines_heritees(attributions, code) for code in cat.CATALOGUE}
            donnees.update({
                "revision_fiche": revision_fiche(profil, attributions, [(p.pk, p.revision) for p in catalogue]),
                "form_droits": form_droits,
                "projection": {"profils": codes_profils, "actif": agent.is_active,
                               "droits": {c: [d.libelle, d.dependances] for c, d in cat.CATALOGUE.items()}},
                "administration_habilitations": True,
                "statut_administrateur": attributions.administrateur,
                "profils_habilitations": [p for p in catalogue if p.pk in attributions.profils],
                "habilitations": habilitations_fiche(agent, attributions),
            })
    if personnel and administratif and cat.STATUT in droits:
        donnees["peut_changer_statut"] = autorise(
            verifier_gestion_statut, auteur, agent, droits=droits, cible_protegee=sensibilite_habilitations(droits),
        ) and (not administration_habilitations or administrateurs_actifs().exclude(pk=agent.pk).exists())
    rubriques = {
        "identite": "Identité",
        **({"fonctions": "Fonctions"} if fonctions or gerer_fonctions else {}),
        **({"qualifications": "Qualifications"} if profil else {}),
        **({"habilitations": "Habilitations"} if administration_habilitations else {}),
        **({"responsabilites": "Mes responsabilités"} if donnees.get("responsabilites") else {}),
        **({"mes-demandes": "Mes demandes"} if personnel and (profil or donnees["demandes"]) else {}),
        **({"compte-securite": "Compte et sécurité"} if personnel or administratif else {}),
        **({"preferences": "Préférences"} if personnel else {}),
    }
    donnees["rubriques"] = rubriques
    if personnel:
        # Le profil personnel est chargé avec les préférences du compte (profil.afficher_profil).
        donnees["reglages_calendrier"] = reglages_profil(profil.utilisateur if profil is not None else auteur)
    donnees["voir_disponibilites"] = (
        cat.HISTORIQUE_DISPONIBILITES in droits
        or (agent.is_active and cat.DISPONIBILITES_AUTRUI in droits)
    )
    return render(request, "planning/fiche_agent.html", donnees)
