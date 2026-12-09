from dataclasses import dataclass, field

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q

from . import catalogue_habilitations as cat
from .models import ProfilAgent


GROUPE_ADMINISTRATEURS = "Administrateurs Dispo"
PERMISSIONS_DELEGATION_QUALIFICATIONS = cat.PERMISSIONS_QUALIFICATIONS
ADMINISTRATION = "administration_dispo"


def utilisateur_actif(utilisateur):
    return bool(utilisateur and utilisateur.is_authenticated and utilisateur.is_active)


def est_superutilisateur(utilisateur):
    return utilisateur_actif(utilisateur) and utilisateur.is_superuser


def est_administrateur_dispo(utilisateur, *, droits=None):
    if droits is not None:
        return ADMINISTRATION in droits
    return utilisateur_actif(utilisateur) and (
        utilisateur.is_superuser
        or (not utilisateur.is_staff and utilisateur.groups.filter(name=GROUPE_ADMINISTRATEURS).exists())
    )


def exiger_administrateur_dispo(utilisateur, *, droits=None):
    if not est_administrateur_dispo(utilisateur, droits=droits):
        raise PermissionDenied("Cette opération nécessite un administrateur Dispo.")


def exiger_superutilisateur(utilisateur):
    if not est_superutilisateur(utilisateur):
        raise PermissionDenied("Cette opération est réservée aux superutilisateurs.")


def permissions_catalogue():
    """Filtre aussi le modèle du ContentType, notamment pour les anciens droits."""
    anciens = [identifiant.split(".")[1] for identifiant in cat.PERMISSIONS_QUALIFICATIONS]
    nouveaux = [identifiant.split(".")[1] for identifiant in cat.CATALOGUE
                if identifiant not in cat.PERMISSIONS_QUALIFICATIONS]
    return Permission.objects.filter(content_type__app_label="planning").filter(
        Q(content_type__model="competenceagent", codename__in=anciens)
        | Q(content_type__model="profilhabilitation", codename__in=nouveaux)
    )


def sensibilite_habilitations(droits):
    return ADMINISTRATION in droits or any(cat.CATALOGUE[droit].sensible for droit in droits)


@dataclass
class Attributions:
    groupes: set = field(default_factory=set)
    profils: set = field(default_factory=set)
    permissions_individuelles: set = field(default_factory=set)
    delegations: set = field(default_factory=set)
    sources: dict = field(default_factory=dict)
    administrateur: bool = False

    def provenance(self, utilisateur, *, inclure_inactifs=False):
        if not (utilisateur.is_active or inclure_inactifs):
            return {}
        if utilisateur.is_staff and not utilisateur.is_superuser:
            return {}
        sources = self.sources
        if utilisateur.is_superuser or self.administrateur:
            source = "Superutilisateur technique" if utilisateur.is_superuser else "Administration Dispo"
            sources = {
                **sources,
                **{droit: [source, *sources.get(droit, ())]
                   for droit, definition in cat.CATALOGUE.items() if not definition.octroi_explicite},
                ADMINISTRATION: [source],
            }

        effectifs = {}
        for droit in cat.CATALOGUE:
            if droit in sources and all(dep in effectifs for dep in cat.CATALOGUE[droit].dependances):
                effectifs[droit] = sources[droit]
        if ADMINISTRATION in sources:
            effectifs[ADMINISTRATION] = sources[ADMINISTRATION]
        return effectifs


def charger_attributions(utilisateurs):
    """Lit les attributions de chaque compte en deux requêtes, pour cet état de la base."""
    comptes = {utilisateur.pk: Attributions() for utilisateur in utilisateurs}
    if not comptes:
        return comptes

    User = get_user_model()
    permissions = permissions_catalogue()
    directes = User.user_permissions.through.objects.filter(user_id__in=comptes).annotate(
        catalogue=Q(permission_id__in=permissions),
    ).values_list("user_id", "permission_id", "permission__codename", "catalogue")
    for pk, permission, code, catalogue in directes:
        attributions = comptes[pk]
        attributions.permissions_individuelles.add(permission)
        if catalogue:
            droit = f"planning.{code}"
            attributions.delegations.add(droit)
            attributions.sources[droit] = ["Habilitation individuelle"]

    groupes = User.groups.through.objects.filter(user_id__in=comptes).annotate(
        catalogue=Q(group__permissions__in=permissions),
    ).order_by("group__name").values_list(
        "user_id", "group_id", "group__name", "group__profil_habilitation__id",
        "group__profil_habilitation__nom", "group__profil_habilitation__archive",
        "group__permissions__codename", "catalogue",
    )
    for pk, groupe, nom, profil, libelle, archive, code, catalogue in groupes:
        attributions = comptes[pk]
        attributions.groupes.add(groupe)
        if nom == GROUPE_ADMINISTRATEURS:
            attributions.administrateur = True
        elif profil is not None:
            attributions.profils.add(profil)
            if not archive and catalogue:
                attributions.sources.setdefault(f"planning.{code}", []).append(libelle)
    return comptes


def provenance_habilitations(utilisateur, *, inclure_inactifs=False):
    """Lit l’état courant indépendamment des caches Django."""
    if not utilisateur_actif(utilisateur) and not inclure_inactifs:
        return {}
    if utilisateur.is_staff or utilisateur.is_superuser:
        return Attributions().provenance(utilisateur, inclure_inactifs=inclure_inactifs)
    return charger_attributions([utilisateur])[utilisateur.pk].provenance(
        utilisateur, inclure_inactifs=inclure_inactifs,
    )


def habilitations_requete(request):
    """Partage la lecture de présentation des GET, à l’échelle de la requête."""
    utilisateur = getattr(request, "user", None)
    if request.method not in {"GET", "HEAD"}:
        return provenance_habilitations(utilisateur)
    compte = getattr(utilisateur, "pk", None)
    lecture = getattr(request, "_dispo_habilitations", None)
    if lecture is None or lecture[0] != compte:
        lecture = (compte, provenance_habilitations(utilisateur))
        request._dispo_habilitations = lecture
    return lecture[1]


def a_habilitation(utilisateur, permission):
    return permission in provenance_habilitations(utilisateur)


def exiger_permission(utilisateur, permission, *, droits=None):
    if droits is None:
        droits = provenance_habilitations(utilisateur)
    if permission not in droits:
        raise PermissionDenied("Vous ne disposez pas des habilitations nécessaires.")


def exiger_cible_operationnelle(utilisateur):
    if utilisateur.is_staff or utilisateur.is_superuser:
        raise PermissionDenied("Ce compte technique est protégé.")


def compte_privilegie(utilisateur, *, droits=None):
    if utilisateur.is_staff or utilisateur.is_superuser:
        return True
    if droits is None:
        droits = provenance_habilitations(utilisateur, inclure_inactifs=True)
    return sensibilite_habilitations(droits)


def exiger_gestion_compte(auteur, cible, permission=None, *, droits=None, cible_protegee=None):
    if permission is None:
        exiger_administrateur_dispo(auteur, droits=droits)
    else:
        exiger_permission(auteur, permission, droits=droits)
    exiger_cible_operationnelle(cible)
    if auteur.pk == cible.pk:
        raise PermissionDenied("Utilisez le parcours personnel pour votre compte.")
    if cible_protegee is None:
        cible_protegee = compte_privilegie(cible)
    if cible_protegee and (permission == cat.MOT_DE_PASSE or not est_superutilisateur(auteur)):
        raise PermissionDenied("Ce compte nécessite une récupération personnelle ou technique.")


def peut_gerer_qualifications(utilisateur, *, droits=None):
    if droits is None:
        droits = provenance_habilitations(utilisateur)
    return bool(droits.keys() & set(cat.PERMISSIONS_QUALIFICATIONS))


def peut_gerer_fonctions(utilisateur, *, droits=None):
    if droits is None:
        droits = provenance_habilitations(utilisateur)
    return bool(droits.keys() & {cat.FONCTION_AJOUT, cat.FONCTION_RETRAIT})


def peut_consulter_gestion_agents(utilisateur):
    return a_habilitation(utilisateur, cat.CONSULTER)


def peut_consulter_annuaire(utilisateur, *, profil_present=None, droits=None):
    if not utilisateur_actif(utilisateur):
        return False
    if droits is None:
        droits = provenance_habilitations(utilisateur)
    if {cat.CONSULTER, cat.CONSULTER_QUALIFICATIONS}.intersection(droits):
        return True
    if utilisateur.is_staff or utilisateur.is_superuser:
        return False
    if profil_present is None:
        profil_present = ProfilAgent.objects.filter(utilisateur=utilisateur).exists()
    return profil_present


def profils_visibles_annuaire(droits, *, coordonnees=False):
    profils = ProfilAgent.objects.filter(utilisateur__is_staff=False, utilisateur__is_superuser=False)
    if cat.CONSULTER in droits or (not coordonnees and cat.CONSULTER_QUALIFICATIONS in droits):
        return profils
    return profils.filter(utilisateur__is_active=True)


def exiger_gestion_referentiel(utilisateur, modele, action="view", *, droits=None):
    exiger_permission(utilisateur, cat.REFERENTIELS[modele], droits=droits)


def exiger_gestion_statuts(utilisateur, action="view"):
    exiger_gestion_referentiel(utilisateur, "statutdisponibilite", action)


def peut_consulter_planning(utilisateur, *, profil_present=None, droits=None):
    if not utilisateur_actif(utilisateur):
        return False
    if profil_present is None:
        profil_present = ProfilAgent.objects.filter(utilisateur=utilisateur).exists()
    if utilisateur.is_staff and not utilisateur.is_superuser:
        return False
    if droits is None:
        droits = provenance_habilitations(utilisateur)
    return bool(profil_present or {ADMINISTRATION, cat.DISPONIBILITES_AUTRUI, cat.HISTORIQUE_DISPONIBILITES} & droits.keys())


def administrateurs_actifs():
    return get_user_model().objects.filter(
        is_active=True, is_staff=False, is_superuser=False, groups__name=GROUPE_ADMINISTRATEURS,
    )


def verifier_dernier_administrateur(configuration_existante):
    if configuration_existante and not administrateurs_actifs().exists():
        raise ValidationError("L’installation doit conserver un administrateur Dispo actif.")
