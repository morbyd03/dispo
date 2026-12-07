"""Lots C3. Les écritures et l'aperçu utilisent la transaction de services.droits."""
from collections import defaultdict

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db.models import Exists, OuterRef, Q

from .. import catalogue_habilitations as cat
from ..autorisations import (
    GROUPE_ADMINISTRATEURS, administrateurs_actifs, charger_attributions, permissions_catalogue,
)
from ..models import JournalAction, ProfilHabilitation, SecuriteCompte
from . import droits
from .agents import verifier_identifiant
from .journal import valeurs_action

MODES = {"profils", "individuelles", "gestion", "combine"}
ADMIN = "administration"
CONFLIT = "Les attributions ont changé. Rechargez la matrice avant de préparer le lot."


def catalogue_profils():
    hors_catalogue = Group.permissions.through.objects.filter(group_id=OuterRef("groupe_id")).exclude(
        permission_id__in=permissions_catalogue())
    techniques = get_user_model().objects.filter(groups=OuterRef("groupe_id")).filter(Q(is_staff=True) | Q(is_superuser=True))
    profils = list(ProfilHabilitation.objects.select_related("groupe").annotate(
        protege=Exists(hors_catalogue) | Exists(techniques) | Q(groupe__name=GROUPE_ADMINISTRATEURS),
    ).order_by("pk"))
    par_groupe = {p.groupe_id: p for p in profils}
    for p in profils:
        p.codes = set()
    for groupe, code in Group.permissions.through.objects.filter(
        group_id__in=par_groupe, permission__in=permissions_catalogue(),
    ).values_list("group_id", "permission__codename"):
        par_groupe[groupe].codes.add(f"planning.{code}")
    return {p.pk: p for p in profils}


def normaliser(mode, cellules, creations):
    if mode not in MODES or not isinstance(cellules, list) or not isinstance(creations, list):
        raise ValidationError("Format du lot invalide.")
    if not 0 < len(cellules) + len(creations) <= 5000 or (creations and mode != "gestion"):
        raise ValidationError("Sélection ou taille du lot invalide.")
    resultat = {}
    for cellule in cellules:
        if not isinstance(cellule, list) or len(cellule) != 3:
            raise ValidationError("Cellule invalide.")
        ligne, colonne, attribuer = cellule
        ligne = verifier_identifiant(ligne)
        if mode in {"profils", "combine"}:
            colonne = ADMIN if colonne == ADMIN and mode == "profils" else verifier_identifiant(colonne)
        elif not isinstance(colonne, str) or colonne not in cat.CATALOGUE:
            raise ValidationError("Habilitation inconnue.")
        if type(attribuer) is not bool or (ligne, colonne) in resultat:
            raise ValidationError("Opération dupliquée ou invalide.")
        resultat[ligne, colonne] = attribuer
    for creation in creations:
        if (not isinstance(creation, dict) or set(creation) != {"nom", "droits"}
                or not isinstance(creation["nom"], str) or not isinstance(creation["droits"], list)
                or any(not isinstance(d, str) or d not in cat.CATALOGUE for d in creation["droits"])):
            raise ValidationError("Nouveau profil invalide.")
    return {"type": "lot", "mode": mode, "cellules": [[*cle, valeur] for cle, valeur in resultat.items()],
            "creations": creations}


def cibles_lot(operation, profils):
    lignes = {ligne for ligne, _, _ in operation["cellules"]}
    if operation["mode"] == "gestion":
        if lignes - profils.keys():
            raise ValidationError(CONFLIT)
        return list(get_user_model().objects.filter(groups__profil_habilitation__in=lignes).distinct().order_by("pk"))
    return [p.utilisateur for p in droits.lire_agents(sorted(lignes))]


def empreinte_lot(auteur, operation, initialiser):
    normalise = normaliser(operation["mode"], operation["cellules"], operation["creations"])
    if normalise["cellules"] != operation["cellules"]:
        raise ValidationError("Les identifiants du lot doivent être normalisés.")
    profils = catalogue_profils()
    cibles = cibles_lot(operation, profils)
    utilisateurs = {u.pk: u for u in [auteur, *cibles]}
    if initialiser:
        SecuriteCompte.objects.bulk_create([SecuriteCompte(utilisateur_id=pk) for pk in utilisateurs],
                                           ignore_conflicts=True)
    attributions = charger_attributions(utilisateurs.values())
    etats = droits.etats_securite(utilisateurs.values(), attributions)
    references = {pk for attr in attributions.values() for pk in attr.profils}
    if operation["mode"] == "gestion":
        references.update(ligne for ligne, _, _ in operation["cellules"])
    elif operation["mode"] in {"profils", "combine"}:
        references.update(col for _, col, _ in operation["cellules"] if col != ADMIN)
    if references - profils.keys():
        raise ValidationError(CONFLIT)
    fonctions = None
    if operation["mode"] == "combine":
        fonctions = analyser_combinaison(auteur, operation)["empreinte"]
    return droits.empreinte([etats, [(p.pk, p.revision, p.archive, sorted(p.codes)) for p in profils.values()
                                     if p.pk in references], fonctions,
                             list(administrateurs_actifs().order_by("pk").values_list("pk", flat=True))])


def analyser_combinaison(auteur, operation):
    from .fonctions_collectives import analyser_selection
    from .qualifications_collectives import normaliser_operations
    fonctions = normaliser_operations(operation["fonctions"], fonctions=True)
    apercu = analyser_selection(auteur=auteur, lot=fonctions)
    possibles = {(p["agent"], p["profil"], p["attribuer"]) for p in apercu["propositions"]}
    if any(tuple(cellule) not in possibles for cellule in operation["cellules"]):
        raise ValidationError(CONFLIT)
    return apercu


def modifier_attributions(operation, auteur, profils, avant):
    par_agent = {p.pk: p for p in droits.lire_agents({l for l, _, _ in operation["cellules"]})}
    permissions = droits.permissions_delegables()
    groupe_admin = None
    relations = defaultdict(list)
    details = []
    etats = {pk: droits.etat_droits_agent(p.utilisateur, attributions=avant[p.utilisateur_id])
             for pk, p in par_agent.items()}
    projetes = {pk: {**etat, "profils": set(etat["profils"]), "delegations": set(etat["delegations"])}
                for pk, etat in etats.items()}
    for ligne, colonne, ajouter in operation["cellules"]:
        cible = par_agent[ligne]
        etat = projetes[ligne]
        if operation["mode"] == "individuelles":
            champ, objet, nom = "delegations", permissions[colonne], cat.CATALOGUE[colonne].libelle
        elif colonne == ADMIN:
            if groupe_admin is None:
                groupe_admin = Group.objects.filter(name=GROUPE_ADMINISTRATEURS).first()
                if groupe_admin is None or groupe_admin.permissions.exists():
                    raise ValidationError("Le groupe réservé est absent ou contient des permissions inattendues.")
            champ, objet, nom = None, groupe_admin, GROUPE_ADMINISTRATEURS
        else:
            profil = profils[colonne]
            champ, objet, nom = "profils", profil.groupe, profil.nom
            if ajouter and profil.archive:
                raise ValidationError("Ce profil est archivé.")
        present = colonne in etat[champ] if champ else etat["administrateur_dispo"]
        if present == ajouter:
            raise ValidationError(CONFLIT)
        if champ:
            (etat[champ].add if ajouter else etat[champ].discard)(colonne)
        else:
            etat["administrateur_dispo"] = ajouter
        relations[objet, ajouter].append(cible.utilisateur_id)
        details.append((str(cible), nom, ajouter))
    for (objet, ajouter), ids in relations.items():
        if ajouter and isinstance(objet, Group) and objet.name != GROUPE_ADMINISTRATEURS:
            droits.verifier_profil_attribuable(objet.profil_habilitation)
        (objet.user_set.add if ajouter else objet.user_set.remove)(*ids)
    journaux = []
    for pk, etat in projetes.items():
        for champ in ("profils", "delegations"):
            etat[champ] = sorted(etat[champ])
        journaux.append(JournalAction(**valeurs_action(auteur=auteur, action="agent.modifier_droits",
            objet=par_agent[pk], details={"avant": etats[pk], "apres": etat})))
    JournalAction.objects.bulk_create(journaux)
    return details


def appliquer_lot(auteur, operation):
    profils = catalogue_profils()
    cibles = cibles_lot(operation, profils)
    avant = charger_attributions(cibles)
    details = []
    if operation["mode"] == "gestion":
        changements = defaultdict(set)
        for ligne, code, ajouter in operation["cellules"]:
            profil = profils[ligne]
            if profil.archive or (code in profil.codes) == ajouter:
                raise ValidationError(CONFLIT)
            changements[ligne].add(code)
            details.append((profil.nom, cat.CATALOGUE[code].libelle, ajouter))
        for pk, codes in changements.items():
            p = profils[pk]
            droits.appliquer_profil(auteur, {"profil": pk, "mode": "enregistrer", "nom": p.nom,
                "description": p.description, "droits": sorted(p.codes ^ codes)}, consequences_differees=True)
        for nouveau in operation["creations"]:
            droits.appliquer_profil(auteur, {**nouveau, "mode": "enregistrer", "description": ""}, consequences_differees=True)
            details.append((nouveau["nom"], "Création du profil", True))
            details.extend((nouveau["nom"], cat.CATALOGUE[code].libelle, True) for code in nouveau["droits"])
    else:
        if operation["mode"] == "combine":
            from .fonctions_collectives import appliquer_operations_verifiees
            operations = analyser_combinaison(auteur, operation)["operations"]
            appliquer_operations_verifiees(auteur, operations)
            for op in operations:
                details.append((str(op["profil"]), op["fonction"].nom, op["attribuer"]))
        details.extend(modifier_attributions(operation, auteur, profils, avant))
    return droits.calculer_consequences(cibles, avant), None, {"lot": details}
