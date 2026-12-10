import hashlib
import json
from datetime import timedelta
from uuid import uuid4

from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from django.views.decorators.debug import sensitive_variables

from .. import catalogue_habilitations as cat
from ..autorisations import (
    GROUPE_ADMINISTRATEURS, administrateurs_actifs, charger_attributions, exiger_administrateur_dispo,
    exiger_cible_operationnelle, exiger_gestion_compte, permissions_catalogue,
    sensibilite_habilitations, verifier_dernier_administrateur,
)
from ..models import ConfirmationHabilitations, JournalAction, ProfilAgent, ProfilHabilitation, SecuriteCompte
from .agents import charger_auteur, modifier_statut_agent, verifier_gestion_statut, verifier_identifiant
from .messages_confirmation import CONFIRMATION_INDISPONIBLE
from .journal import journaliser, valeurs_action
from .securite import (
    changement_mot_de_passe_requis, revoquer_acces_compte, revoquer_acces_comptes,
    verifier_protection_confirmations,
)


def permissions_delegables():
    return {f"planning.{p.codename}": p for p in permissions_catalogue()}


def etat_droits_agent(utilisateur, *, attributions=None):
    if attributions is None:
        attributions = charger_attributions([utilisateur])[utilisateur.pk]
    return {
        "administrateur_dispo": attributions.administrateur,
        "delegations": sorted(attributions.delegations),
        "profils": sorted(attributions.profils),
    }


def empreinte(contenu):
    return hashlib.sha256(json.dumps(contenu, sort_keys=True, default=str).encode()).hexdigest()


def etats_securite(utilisateurs, attributions):
    securites = {etat.utilisateur_id: etat for etat in SecuriteCompte.objects.filter(
        utilisateur_id__in=attributions,
    )}
    etats = {}
    for utilisateur in utilisateurs:
        sources = attributions[utilisateur.pk]
        securite = securites.get(utilisateur.pk)
        etats[utilisateur.pk] = (
            utilisateur.pk, utilisateur.username, utilisateur.first_name, utilisateur.last_name,
            utilisateur.email, utilisateur.is_active, utilisateur.is_staff, utilisateur.is_superuser,
            utilisateur.get_session_auth_hash(),
            (securite.version, securite.generation_import, securite.mot_de_passe_administre,
             securite.changement_mot_de_passe_requis) if securite else None,
            sorted(sources.groupes),
            sorted(sources.permissions_individuelles),
            sources.provenance(utilisateur),
        )
    return etats


def etat_securite(utilisateur):
    return etats_securite([utilisateur], charger_attributions([utilisateur]))[utilisateur.pk]


def empreinte_droits_agent(profil):
    return empreinte([profil.pk, etat_securite(profil.utilisateur)])


def lire_profil(identifiant):
    profil = ProfilHabilitation.objects.select_related("groupe").filter(
        pk=verifier_identifiant(identifiant),
    ).first()
    if profil is None:
        raise ValidationError("Ce profil d’habilitations n’existe plus.")
    return profil


def etat_profil(profil):
    return {
        "nom": profil.nom,
        "description": profil.description,
        "archive": profil.archive,
        "droits": sorted(f"planning.{code}" for code in profil.groupe.permissions.filter(
            pk__in=permissions_catalogue(),
        ).values_list("codename", flat=True)),
    }


def lire_agent(identifiant):
    profil = ProfilAgent.objects.select_related("utilisateur").filter(
        pk=verifier_identifiant(identifiant),
    ).first()
    if profil is None:
        raise ValidationError("Ce profil agent n’existe plus.")
    exiger_cible_operationnelle(profil.utilisateur)
    return profil


def verifier_profil_attribuable(profil):
    if profil.groupe.name == GROUPE_ADMINISTRATEURS or profil.groupe.permissions.exclude(
        pk__in=permissions_catalogue(),
    ).exists() or profil.groupe.user_set.filter(is_staff=True).exists() or profil.groupe.user_set.filter(
        is_superuser=True,
    ).exists():
        raise ValidationError("Ce groupe contient des droits ou des comptes techniques.")


def origines_heritees(attributions, code):
    sources = attributions.sources.get(code, [])
    profils = sources[1:] if code in attributions.delegations else list(sources)
    if attributions.administrateur and not cat.CATALOGUE[code].octroi_explicite:
        profils = [*profils, GROUPE_ADMINISTRATEURS]
    return sorted(profils)


def calculer_consequences(cibles, avant):
    apres = charger_attributions(cibles)
    consequences = []
    a_revoquer, nouveaux_sensibles = [], []
    for utilisateur in cibles:
        debut, fin = avant[utilisateur.pk], apres[utilisateur.pk]
        initial, final = set(debut.provenance(utilisateur)), set(fin.provenance(utilisateur))
        gagnes, perdus = final - initial, initial - final
        origines = []
        for code, droit in cat.CATALOGUE.items():
            avant_profil, apres_profil = origines_heritees(debut, code), origines_heritees(fin, code)
            if avant_profil != apres_profil or (code in debut.delegations) != (code in fin.delegations):
                origines.append((droit.libelle, avant_profil, apres_profil))
        if gagnes or perdus:
            a_revoquer.append(utilisateur.pk)
        if utilisateur.has_usable_password() and sensibilite_habilitations(gagnes):
            nouveaux_sensibles.append(utilisateur.pk)
        consequences.append({
            "utilisateur": utilisateur, "gagnes": sorted(gagnes), "perdus": sorted(perdus),
            "conserves": sorted(initial & final), "provenances": origines,
            "sessions_revoquees": bool(gagnes or perdus),
        })
    changement_requis = set(SecuriteCompte.objects.filter(
        utilisateur_id__in=nouveaux_sensibles, mot_de_passe_administre=True,
    ).values_list("utilisateur_id", flat=True))
    revoquer_acces_comptes(a_revoquer, changement_requis_ids=changement_requis)
    obligations = set(SecuriteCompte.objects.filter(
        utilisateur_id__in=a_revoquer, changement_mot_de_passe_requis=True,
    ).values_list("utilisateur_id", flat=True))
    for ligne in consequences:
        ligne["changement_mot_de_passe_requis"] = ligne["utilisateur"].pk in obligations
    return consequences


def appliquer_profil(auteur, operation, *, consequences_differees=False):
    identifiant = operation.get("profil")
    profil = lire_profil(identifiant) if identifiant else None
    if profil:
        verifier_profil_attribuable(profil)
    mode = operation["mode"]
    avant = etat_profil(profil) if profil else None
    cibles = list(profil.groupe.user_set.order_by("pk")) if profil else []
    droits_avant = {} if consequences_differees else charger_attributions(cibles)
    if mode == "supprimer":
        if not profil or cibles or not profil.archive:
            raise ValidationError("Seul un profil archivé sans titulaire peut être supprimé.")
        if profil.fonctions_associees.exists():
            raise ValidationError("Une fonction propose encore ce profil.")
        groupe = profil.groupe
        journaliser(auteur=auteur, action="habilitation.profil.supprimer", objet=profil, details={"avant": avant})
        profil.delete()
        groupe.delete()
        return [], avant, None

    if mode not in {"enregistrer", "archiver", "reactiver"}:
        raise ValidationError("Opération de profil invalide.")
    if mode != "enregistrer" and profil is None:
        raise ValidationError("Profil inexistant.")
    if mode == "enregistrer":
        nom = operation["nom"].strip()
        description = operation["description"].strip()
        if not nom or len(nom) > 150 or len(description) > 1000 or nom.casefold() == GROUPE_ADMINISTRATEURS.casefold():
            raise ValidationError("Nom ou description du profil invalide.")
        if ProfilHabilitation.objects.filter(nom__iexact=nom).exclude(pk=identifiant).exists():
            raise ValidationError("Ce nom de profil est déjà utilisé.")
        permissions = permissions_delegables()
        if set(operation["droits"]) - permissions.keys():
            raise ValidationError("Le profil contient une permission non délégable.")
        if profil is None:
            profil = ProfilHabilitation(groupe=Group.objects.create(name=f"Dispo · {uuid4()}"))
        profil.nom = nom
        profil.description = description
        profil.groupe.permissions.set(permissions[droit] for droit in operation["droits"])
    else:
        profil.archive = mode == "archiver"
    apres = etat_profil(profil)
    if avant != apres:
        profil.revision = uuid4()
        profil.save()
    consequences = [] if consequences_differees else calculer_consequences(cibles, droits_avant)
    if avant != apres:
        journaliser(auteur=auteur, action=f"habilitation.profil.{mode}", objet=profil, details={
            "avant": avant, "apres": apres, "titulaires": [u.pk for u in cibles],
        })
    return consequences, avant, apres


def appliquer_agent(auteur, operation):
    profil = lire_agent(operation["agent"])
    utilisateur = profil.utilisateur
    attributions = charger_attributions([utilisateur])[utilisateur.pk]
    avant = etat_droits_agent(utilisateur, attributions=attributions)
    apres = {
        "administrateur_dispo": operation["administrateur_dispo"],
        "delegations": sorted(set(operation["delegations"])),
        "profils": sorted(set(operation["profils"])),
    }
    permissions = permissions_delegables()
    if type(apres["administrateur_dispo"]) is not bool or set(apres["delegations"]) - permissions.keys():
        raise ValidationError("Habilitations individuelles invalides.")
    groupe = Group.objects.filter(name=GROUPE_ADMINISTRATEURS).first()
    if groupe is None:
        raise ValidationError("Initialisez le groupe réservé aux administrateurs Dispo.")
    if groupe.permissions.exists():
        raise ValidationError("Le groupe administrateur contient des permissions techniques ou inattendues.")
    groupes_ajoutes = []
    for pk in set(apres["profils"]) - set(avant["profils"]):
        source = lire_profil(pk)
        verifier_profil_attribuable(source)
        if source.archive:
            raise ValidationError("Ce profil d’habilitations est archivé.")
        groupes_ajoutes.append(source.groupe_id)
    if apres["administrateur_dispo"] and not avant["administrateur_dispo"]:
        groupes_ajoutes.append(groupe.pk)
    droits_ajoutes = set(apres["delegations"]) - set(avant["delegations"])
    droits_retires = set(avant["delegations"]) - set(apres["delegations"])
    groupes_retires = list(ProfilHabilitation.objects.filter(
        pk__in=set(avant["profils"]) - set(apres["profils"]),
    ).values_list("groupe_id", flat=True))
    if avant["administrateur_dispo"] and not apres["administrateur_dispo"]:
        groupes_retires.append(groupe.pk)
    utilisateur.groups.add(*groupes_ajoutes)
    utilisateur.groups.remove(*groupes_retires)
    utilisateur.user_permissions.add(*(permissions[droit] for droit in droits_ajoutes))
    utilisateur.user_permissions.remove(*(permissions[droit] for droit in droits_retires))
    consequences = calculer_consequences([utilisateur], {utilisateur.pk: attributions})
    if avant != apres:
        journaliser(auteur=auteur, action="agent.modifier_droits", objet=profil, details={"avant": avant, "apres": apres})
    return consequences, avant, apres


def lire_agents(identifiants):
    ids = list(dict.fromkeys(verifier_identifiant(pk) for pk in identifiants))
    profils = ProfilAgent.objects.select_related("utilisateur").in_bulk(ids)
    if len(profils) != len(ids):
        raise ValidationError("Un profil agent n’existe plus.")
    for profil in profils.values():
        exiger_cible_operationnelle(profil.utilisateur)
    return [profils[pk] for pk in ids]


@sensitive_variables("operation")
def calculer_empreinte(auteur, operation, *, initialiser=False):
    if operation["type"] == "lot":
        from .lots_habilitations import empreinte_lot
        return empreinte_lot(auteur, operation, initialiser)
    if operation["type"] == "agent":
        agent = lire_agent(operation["agent"])
        profil_ids = set(operation["profils"])
        cibles = [agent.utilisateur]
    elif operation["type"] == "attributions":
        profil = lire_profil(operation["profil"])
        profil_ids = [profil.pk]
        cibles = [p.utilisateur for p in lire_agents(operation["agents"])]
    elif operation["type"] in {"statut", "sessions", "mot_de_passe", "courriel"}:
        profil_ids = []
        cibles = [lire_agent(operation["agent"]).utilisateur]
    elif operation["type"] == "profil":
        profil = lire_profil(operation["profil"]) if operation.get("profil") else None
        profil_ids = [profil.pk] if profil else []
        cibles = list(profil.groupe.user_set.order_by("pk")) if profil else []
    else:
        raise ValidationError("Opération d’habilitation inconnue.")
    if initialiser:
        SecuriteCompte.objects.bulk_create(
            [SecuriteCompte(utilisateur_id=pk) for pk in {auteur.pk, *(u.pk for u in cibles)}],
            ignore_conflicts=True,
        )
    utilisateurs = [auteur, *cibles]
    attributions = charger_attributions(utilisateurs)
    etats = etats_securite(utilisateurs, attributions)
    if operation["type"] == "agent":
        profil_ids.update(attributions[cibles[0].pk].profils)
    profils = [(p.pk, p.revision, etat_profil(p)) for p in ProfilHabilitation.objects.filter(
        pk__in=profil_ids,
    ).select_related("groupe").order_by("pk")]
    disponibilites = []
    if operation["type"] == "statut" and "reference_disponibilites" in operation:
        from datetime import datetime
        from ..models import Disponibilite
        disponibilites = list(Disponibilite.objects.filter(
            profil_id=operation["agent"], fin__gt=datetime.fromisoformat(operation["reference_disponibilites"]),
        ).order_by("debut").values_list("debut", "fin", "statut_id"))
    return empreinte([
        etats[auteur.pk], profils, [etats[u.pk] for u in cibles],
        list(administrateurs_actifs().order_by("pk").values_list("pk", flat=True)),
        disponibilites,
    ])


def appliquer_attributions(auteur, operation):
    profil = lire_profil(operation["profil"])
    if type(operation["attribuer"]) is not bool or not operation["agents"]:
        raise ValidationError("Sélection d’agents invalide.")
    assigner = operation["attribuer"]
    agents = lire_agents(operation["agents"])
    cibles = [p.utilisateur for p in agents]
    attributions = charger_attributions(cibles)
    if assigner:
        verifier_profil_attribuable(profil)
        if profil.archive:
            raise ValidationError("Ce profil d’habilitations est archivé.")
    modifies = [agent for agent in agents if (
        profil.pk in attributions[agent.utilisateur_id].profils
    ) != assigner]
    utilisateurs = [agent.utilisateur_id for agent in modifies]
    if utilisateurs:
        if assigner:
            profil.groupe.user_set.add(*utilisateurs)
        else:
            profil.groupe.user_set.remove(*utilisateurs)
        actions = []
        for agent in modifies:
            avant = etat_droits_agent(agent.utilisateur, attributions=attributions[agent.utilisateur_id])
            profils = set(avant["profils"])
            if assigner:
                profils.add(profil.pk)
            else:
                profils.remove(profil.pk)
            actions.append(JournalAction(**valeurs_action(
                auteur=auteur, action="agent.modifier_droits", objet=agent,
                details={"avant": avant, "apres": {**avant, "profils": sorted(profils)}},
            )))
        JournalAction.objects.bulk_create(actions)
    consequences = calculer_consequences(cibles, attributions)
    return consequences, None, {"compte": profil.nom, "operation": "Attribuer" if assigner else "Retirer"}


@sensitive_variables("operation")
def appliquer_operation(auteur, operation, *, request=None, apercu=False, identifiant=None):
    type_operation = operation["type"]
    if type_operation in {"statut", "sessions", "mot_de_passe", "courriel"}:
        agent = lire_agent(operation["agent"])
        cible = agent.utilisateur
        nom = cible.get_full_name() or cible.username
        if type_operation == "mot_de_passe":
            from .mots_de_passe import appliquer_mot_de_passe

            return appliquer_mot_de_passe(auteur, agent, operation)
        if type_operation == "courriel":
            return preparer_courriel(auteur, agent, request=request)
        if type_operation == "statut":
            verifier_gestion_statut(auteur, cible)
            actif = operation["actif"]
            if actif == cible.is_active:
                raise ValidationError("Le statut du compte a changé. Rechargez la fiche.")
            choix = "conserver" if apercu else request.POST.get("disponibilites_futures") if request else None
            modifier_statut_agent(
                auteur_id=auteur.pk, profil_id=agent.pk, actif=actif,
                choix_disponibilites=choix, identifiant=identifiant,
            )
            apres = {"compte": nom, "etat": "Actif" if actif else "Désactivé", "sessions": "Révoquées"}
            if actif:
                apres["reconnexion"] = "Nécessaire"
            if actif and changement_mot_de_passe_requis(cible.pk):
                apres["changement de mot de passe à la connexion"] = "Obligatoire"
            return [], {"compte": nom, "etat": "Actif" if cible.is_active else "Désactivé"}, apres
        exiger_gestion_compte(auteur, cible, cat.REVOCATION)
        revoquer_acces_compte(cible.pk)
        journaliser(auteur=auteur, action="compte.revoquer_sessions", objet=agent,
                    details={"sessions_revoquees": True, "reconnexion_requise": cible.is_active})
        apres = {"compte": nom, "sessions": "Révoquées"}
        if cible.is_active:
            apres["reconnexion"] = "Nécessaire"
        return [], None, apres

    exiger_administrateur_dispo(auteur)
    configure = administrateurs_actifs().exists()
    if type_operation == "lot":
        from .lots_habilitations import appliquer_lot
        resultat = appliquer_lot(auteur, operation)
    elif type_operation == "agent":
        resultat = appliquer_agent(auteur, operation)
    elif type_operation == "attributions":
        resultat = appliquer_attributions(auteur, operation)
    else:
        resultat = appliquer_profil(auteur, operation)
    verifier_dernier_administrateur(configure)
    return resultat


@sensitive_variables("jeton")
def preparer_courriel(auteur, profil, *, request):
    from ..identites import comptes_par_email
    from ..limitations_securite import reserver_courriel
    from ..securite_jetons import generateur_jetons_compte

    agent = profil.utilisateur
    recuperation = agent.has_usable_password()
    exiger_gestion_compte(auteur, agent, cat.RECUPERATION if recuperation else cat.ACTIVATION)
    if (not agent.is_active or not agent.email
            or list(comptes_par_email(agent.email).values_list("pk", flat=True)[:2]) != [agent.pk]):
        raise ValidationError("Ce compte ne peut pas recevoir de lien par e-mail.")
    if request is None:
        return [], None, {
            "compte": agent.get_full_name() or agent.username, "adresse officielle": agent.email,
            "courriel": "Lien de récupération" if recuperation else "Lien d’activation",
        }
    if not reserver_courriel(request, agent.pk, auteur.pk, maintenant=timezone.now()):
        return None
    jeton = generateur_jetons_compte.make_token(agent)
    journaliser(auteur=auteur, action="compte.preparer_lien", objet=profil, details={
        "nature": "recuperation" if recuperation else "activation",
    })
    return profil, jeton


@transaction.atomic
@sensitive_variables("operation")
def preparer_operation(*, auteur_id, operation):
    auteur = charger_auteur(auteur_id)
    verifier_protection_confirmations()
    if operation["type"] in {"profil", "agent", "attributions", "lot"}:
        exiger_administrateur_dispo(auteur)
    if operation["type"] == "statut":
        operation = {**operation, "reference_disponibilites": timezone.now().isoformat()}
    initial = calculer_empreinte(auteur, operation, initialiser=True)
    # La même écriture sert à calculer l’aperçu, sous un point de sauvegarde
    # toujours annulé. Seul le contenu préparé est conservé.
    with transaction.atomic():
        apercu = appliquer_operation(auteur, operation, apercu=True)
        transaction.set_rollback(True)
    maintenant = timezone.now()
    ConfirmationHabilitations.objects.filter(expire_le__lte=maintenant).delete()
    brouillon, _ = ConfirmationHabilitations.objects.update_or_create(
        auteur=auteur, defaults={
            "identifiant": uuid4(), "operation": operation, "empreinte": initial,
            "expire_le": maintenant + timedelta(minutes=30),
        },
    )
    return brouillon, apercu


@transaction.atomic
@sensitive_variables("brouillon")
def confirmer_operation(*, auteur_id, identifiant, request=None):
    auteur = charger_auteur(auteur_id)
    verifier_protection_confirmations()
    brouillon = ConfirmationHabilitations.objects.filter(
        auteur=auteur, identifiant=identifiant, expire_le__gt=timezone.now(),
    ).first()
    if not brouillon or brouillon.empreinte != calculer_empreinte(auteur, brouillon.operation):
        raise ValidationError(CONFIRMATION_INDISPONIBLE)
    if brouillon.operation["type"] == "courriel" and request is None:
        raise ValidationError("La demande d’envoi doit être confirmée depuis la fiche.")
    brouillon.delete()
    resultat = appliquer_operation(auteur, brouillon.operation, request=request, identifiant=identifiant)
    if brouillon.operation["type"] in {"agent", "profil", "attributions", "lot"}:
        JournalAction.objects.bulk_create([
            JournalAction(**valeurs_action(
                auteur=auteur, action="compte.revoquer_sessions_habilitations", objet=ligne["utilisateur"],
                details={
                    "sessions_revoquees": True, "reconnexion_requise": True,
                    "changement_requis": ligne["changement_mot_de_passe_requis"],
                },
            ))
            for ligne in resultat[0] if ligne["sessions_revoquees"]
        ])
    return resultat
