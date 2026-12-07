from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from ..autorisations import exiger_gestion_referentiel
from ..galons import GALONS
from ..models import CategorieQualification, Competence, CompetenceAgent, FonctionAgent, Grade, ProfilAgent
from .agents import charger_auteur
from .journal import differences_etats, journaliser
from .statuts_disponibilite import OPERATIONS_STATUT


REFERENTIELS = {
    "grades": (Grade, ("code", "nom", "ordre", "galon"), "Grades"),
    "fonctions": (FonctionAgent, ("nom", "description", "profil_habilitation"), "Fonctions"),
    "qualifications": (Competence, ("code", "nom", "categorie", "description"), "Qualifications"),
    "categories-qualifications": (
        CategorieQualification, ("ordre", "nom", "description"), "Catégories de qualifications",
    ),
}

# Références sans FK des moteurs historiques couverture.py et incendie.py.
CODES_COUVERTURE_HISTORIQUE = frozenset({
    "chef_ssuap", "equipier_ssuap", "permis_pl", "chef_inc", "equipier_inc", "cod1",
})


class ConflitReferentiel(ValidationError):
    pass


def references(modele, identifiant):
    if modele is Grade:
        return ProfilAgent.objects.filter(grade_id=identifiant)
    if modele is FonctionAgent:
        return ProfilAgent.objects.filter(fonctions=identifiant)
    if modele is CategorieQualification:
        return Competence.objects.filter(categorie_id=identifiant)
    return CompetenceAgent.objects.filter(competence_id=identifiant)


def suppression_protegee(objet, utilise):
    if isinstance(objet, CategorieQualification):
        if utilise:
            return "Des qualifications actives ou archivées sont associées à cette catégorie."
        if objet.active:
            return "Archivez cette catégorie avant de la supprimer."
        return ""
    if isinstance(objet, Competence) and objet.code in CODES_COUVERTURE_HISTORIQUE:
        return "Cette qualification est référencée par les moteurs historiques SSUAP ou INC."
    if utilise:
        return "Des agents utilisent cet élément. Vous pouvez l’archiver."
    return ""


def relire_objet(modele, pk, version):
    objet = modele.objects.filter(pk=pk).first()
    if objet is None or objet.version != version:
        raise ConflitReferentiel("Cet élément a changé depuis l’ouverture de la page. Rouvrez le catalogue.")
    return objet


def valider_catalogue(objet, avant):
    objet.full_clean()
    if isinstance(objet, Grade) and objet.galon != avant.get("galon") and objet.galon:
        if objet.galon not in GALONS:
            raise ValidationError({"galon": "Sélectionnez un galon du catalogue."})
    if isinstance(objet, Competence) and not objet.pk:
        from .import_agents import COLONNES_FACULTATIVES, COLONNES_OBLIGATOIRES

        if (
            objet.code.lower() in COLONNES_OBLIGATOIRES | COLONNES_FACULTATIVES
            or Competence.objects.filter(code__iexact=objet.code).exists()
        ):
            raise ValidationError({"code": "Ce code est déjà utilisé ou réservé dans les CSV."})
    if isinstance(objet, FonctionAgent) and objet.profil_habilitation_id != avant.get("profil_habilitation"):
        if objet.profil_habilitation_id:
            from .droits import lire_profil, verifier_profil_attribuable

            profil = lire_profil(objet.profil_habilitation_id)
            verifier_profil_attribuable(profil)
            if profil.archive or not objet.active:
                raise ValidationError("Associez uniquement une fonction et un profil actifs.")
    if isinstance(objet, FonctionAgent) and objet.nom != avant.get("nom"):
        noms = FonctionAgent.objects.exclude(pk=objet.pk).values_list("nom", flat=True)
        if any(nom.strip().casefold() == objet.nom.strip().casefold() for nom in noms):
            raise ValidationError({"nom": "Ce nom de fonction est déjà utilisé."})


def etat_element(objet, champs):
    return {champ: getattr(objet, objet._meta.get_field(champ).attname) for champ in champs}


def enregistrer_element(*, auteur_id, catalogue, donnees, pk=None, version=None, confirmer=False):
    modele, champs, _ = REFERENTIELS[catalogue]
    try:
        with transaction.atomic():
            auteur = charger_auteur(auteur_id)
            exiger_gestion_referentiel(auteur, modele._meta.model_name, "change" if pk else "add")
            objet = relire_objet(modele, pk, version) if pk else modele()
            avant = etat_element(objet, champs)
            if pk and "code" in champs and donnees.get("code", objet.code) != objet.code:
                raise ValidationError("Le code est immuable après création.")
            for champ in champs:
                if champ in donnees:
                    setattr(objet, champ, donnees[champ])
            valider_catalogue(objet, avant)
            apres = etat_element(objet, champs)
            changements = differences_etats(avant, apres)
            if pk and not changements:
                return objet
            if pk and references(modele, pk).exists() and confirmer is not True:
                if modele is CategorieQualification:
                    raise ValidationError("Confirmez l’application des modifications aux qualifications associées.")
                raise ValidationError("Confirmez l’application des modifications aux agents concernés.")
            objet.version = uuid4()
            objet.save()
            journaliser(
                auteur=auteur, action=f"referentiel.{catalogue}.{'modifier' if pk else 'creer'}", objet=objet,
                details={"changements": changements} if pk else {**apres, "active": objet.active},
            )
            return objet
    except IntegrityError as erreur:
        raise ConflitReferentiel("Impossible d’enregistrer cet élément. Rouvrez le catalogue.") from erreur


def appliquer_operation(*, auteur_id, catalogue, pk, version, operation, confirmer=False):
    modele, champs, _ = REFERENTIELS[catalogue]
    try:
        with transaction.atomic():
            auteur = charger_auteur(auteur_id)
            exiger_gestion_referentiel(auteur, modele._meta.model_name, OPERATIONS_STATUT[operation])
            objet = relire_objet(modele, pk, version)
            if confirmer is not True:
                raise ValidationError("Confirmez cette opération.")
            if operation == "supprimer":
                motif = suppression_protegee(objet, references(modele, pk).exists())
                if motif:
                    raise ValidationError(motif)
                details = etat_element(objet, (*champs, "active"))
            else:
                actif = operation == "reactiver"
                if actif == objet.active:
                    return
                objet.active = actif
                objet.version = uuid4()
                objet.save(update_fields=["active", "version"])
                details = {"active": {"avant": not actif, "apres": actif}}
            journaliser(auteur=auteur, action=f"referentiel.{catalogue}.{operation}", objet=objet, details=details)
            if operation == "supprimer":
                objet.delete()
    except IntegrityError as erreur:
        raise ConflitReferentiel("Impossible de terminer cette opération. Rouvrez le catalogue.") from erreur
