from django.utils import timezone
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError, PermissionDenied
from django.db import IntegrityError, transaction

from .. import catalogue_habilitations as cat
from ..autorisations import (
    administrateurs_actifs, compte_privilegie, est_administrateur_dispo,
    exiger_cible_operationnelle, verifier_dernier_administrateur,
    exiger_superutilisateur,
    exiger_permission,
    exiger_gestion_compte,
)
from ..identites import (
    verifier_matricule_unique,
    verifier_email_unique,
    normaliser_nom,
    normaliser_prenom,
)
from ..models import Grade, ProfilAgent, FonctionAgent, SecuriteCompte
from .journal import (
    journaliser,
    etat_profil_agent,
    differences_etats,
)


def verifier_identifiant(valeur):
    if isinstance(valeur, bool):
        raise ValidationError("Identifiant invalide.")

    if isinstance(valeur, int):
        identifiant = valeur
    elif isinstance(valeur, str):
        valeur = valeur.strip()

        if not valeur.isascii() or not valeur.isdigit():
            raise ValidationError("Identifiant invalide.")

        if len(valeur) > 19:
            raise ValidationError("Identifiant invalide.")

        identifiant = int(valeur)
    else:
        raise ValidationError("Identifiant invalide.")

    if not 0 < identifiant <= 9223372036854775807:
        raise ValidationError("Identifiant invalide.")

    return identifiant


def charger_auteur(auteur_id):
    auteur_id = verifier_identifiant(auteur_id)

    auteur = get_user_model().objects.filter(
        pk=auteur_id,
        is_active=True,
    ).exclude(securite_compte__changement_mot_de_passe_requis=True).first()

    if auteur is None:
        raise PermissionDenied("Auteur non autorise.")

    return auteur


def normaliser_telephone(telephone):
    telephone = str(telephone or "").strip()

    if len(telephone) > 30:
        raise ValidationError(
            "Le numero de telephone est trop long."
        )

    return telephone


def verifier_profil(grade_id, telephone, fonctions_ids, profil=None):
    return (
        verifier_grade_agent(grade_id, profil),
        normaliser_telephone(telephone),
        verifier_fonctions_agent(fonctions_ids, profil),
    )


def verifier_grade_agent(grade_id, profil):
    grade_id = verifier_identifiant(grade_id)

    grade = Grade.objects.filter(pk=grade_id).first()

    if grade is not None and not grade.active:
        if profil is None or profil.grade_id != grade.pk:
            grade = None

    if grade is None:
        raise ValidationError(
            "Un grade actif est obligatoire."
        )

    return grade


def verifier_fonctions_agent(fonctions_ids, profil):
    if not isinstance(
        fonctions_ids, (list, tuple, set, frozenset)
    ):
        raise ValidationError("Liste de fonctions invalide.")

    fonctions_ids = {
        verifier_identifiant(identifiant)
        for identifiant in fonctions_ids
    }

    fonctions = list(
        FonctionAgent.objects.filter(pk__in=fonctions_ids)
    )

    anciennes_fonctions = (
        set(profil.fonctions.values_list("pk", flat=True))
        if profil is not None else set()
    )

    fonctions = [
        fonction for fonction in fonctions
        if fonction.active or fonction.pk in anciennes_fonctions
    ]

    if len(fonctions) != len(fonctions_ids):
        raise ValidationError(
            "Une ou plusieurs fonctions sont invalides ou inactives."
        )

    return fonctions


def verifier_changements_fonctions(auteur, anciennes, fonctions):
    anciennes = set(anciennes)
    proposees = {fonction.pk for fonction in fonctions}
    if proposees - anciennes:
        exiger_permission(auteur, cat.FONCTION_AJOUT)
    if anciennes - proposees:
        exiger_permission(auteur, cat.FONCTION_RETRAIT)


def verifier_gestion_statut(auteur, cible, *, droits=None, cible_protegee=None):
    exiger_permission(auteur, cat.STATUT, droits=droits)
    exiger_cible_operationnelle(cible)
    if cible_protegee is None:
        cible_protegee = compte_privilegie(cible)
    if cible_protegee and not est_administrateur_dispo(auteur, droits=droits):
        raise PermissionDenied("Le statut de ce compte protégé nécessite un administrateur Dispo.")


def creer_agent(
    *,
    auteur_id,
    matricule,
    nom,
    prenom,
    email,
    grade_id,
    telephone="",
    actif=True,
    fonctions_ids=(),
):
    try:
        with transaction.atomic():
            auteur = charger_auteur(auteur_id)

            exiger_permission(auteur, cat.CREER)

            if not isinstance(actif, bool):
                raise ValidationError("Statut du compte invalide.")
            if not actif:
                exiger_permission(auteur, cat.STATUT)

            matricule = verifier_matricule_unique(matricule)
            email = verifier_email_unique(email)
            nom = normaliser_nom(nom)
            prenom = normaliser_prenom(prenom)

            grade, telephone, fonctions = verifier_profil(
                grade_id, telephone, fonctions_ids
            )

            verifier_changements_fonctions(auteur, (), fonctions)

            utilisateur = get_user_model().objects.create_user(
                username=matricule,
                first_name=prenom,
                last_name=nom,
                email=email,
                password=None,
                is_active=actif,
                is_staff=False,
                is_superuser=False,
            )

            profil = ProfilAgent.objects.create(
                utilisateur=utilisateur,
                grade=grade,
                telephone=telephone,
            )

            profil.fonctions.set(fonctions)

            journaliser(
                auteur=auteur,
                action="agent.creer",
                objet=profil,
                details={
                    "utilisateur_id": utilisateur.pk,
                    "grade_id": profil.grade_id,
                    "actif": utilisateur.is_active,
                },
            )

            return profil

    except IntegrityError as erreur:
        raise ValidationError(
            "Impossible de creer cet agent : conflit de donnees."
        ) from erreur


def modifier_agent(
    *,
    auteur_id,
    profil_id,
    nom,
    prenom,
    grade_id,
    telephone,
    fonctions_ids=None,
    matricule=None,
    origine_import=False,
):
    try:
        with transaction.atomic():
            auteur = charger_auteur(auteur_id)

            profil_id = verifier_identifiant(profil_id)

            profil = ProfilAgent.objects.select_related(
                "utilisateur"
            ).filter(pk=profil_id).first()

            if profil is None:
                raise ValidationError(
                    "Ce profil agent n'existe pas."
                )

            exiger_cible_operationnelle(profil.utilisateur)
            exiger_permission(auteur, cat.CONSULTER)

            nom = normaliser_nom(nom)
            prenom = normaliser_prenom(prenom)

            telephone = normaliser_telephone(telephone)
            grade = verifier_grade_agent(grade_id, profil) if grade_id is not None or profil.grade_id else None
            avant = etat_profil_agent(profil)

            utilisateur = profil.utilisateur
            matricule = (
                verifier_matricule_unique(matricule, utilisateur.pk)
                if matricule is not None and matricule != utilisateur.username else utilisateur.username
            )
            if (nom, prenom, grade.pk if grade else None, telephone, matricule) != (
                utilisateur.last_name, utilisateur.first_name, profil.grade_id, profil.telephone, utilisateur.username,
            ):
                exiger_permission(auteur, cat.MODIFIER)
            if fonctions_ids is not None:
                fonctions = verifier_fonctions_agent(fonctions_ids, profil)
                verifier_changements_fonctions(auteur, avant["fonctions_ids"], fonctions)
            utilisateur.last_name = nom
            utilisateur.first_name = prenom

            champs = ["last_name", "first_name"]
            if matricule != utilisateur.username:
                utilisateur.username = matricule
                champs.append("username")
            utilisateur.save(update_fields=champs)

            profil.grade = grade
            profil.telephone = telephone

            profil.save(
                update_fields=["grade", "telephone"]
            )

            if fonctions_ids is not None:
                profil.fonctions.set(fonctions)
            if "username" in champs:
                from .securite import revoquer_acces_compte

                revoquer_acces_compte(utilisateur.pk)

            apres = etat_profil_agent(profil)

            changements = differences_etats(avant, apres)

            if changements:
                journaliser(
                    auteur=auteur,
                    action="agent.modifier",
                    objet=profil,
                    details={
                        "changements": sorted(changements) if origine_import else changements,
                        **({"modification_personnelle": True} if auteur.pk == utilisateur.pk else {}),
                    },
                )

            return profil

    except IntegrityError as erreur:
        raise ValidationError(
            "Impossible de modifier cet agent : conflit de donnees."
        ) from erreur


def rattacher_profil_agent(
    *,
    auteur_id,
    utilisateur_id,
    grade_id,
    telephone="",
    fonctions_ids=(),
):
    try:
        with transaction.atomic():
            auteur = charger_auteur(auteur_id)

            exiger_superutilisateur(auteur)

            utilisateur_id = verifier_identifiant(
                utilisateur_id
            )

            utilisateur = get_user_model().objects.filter(
                pk=utilisateur_id
            ).first()

            if utilisateur is None:
                raise ValidationError(
                    "Ce compte utilisateur n'existe pas."
                )

            if ProfilAgent.objects.filter(
                utilisateur=utilisateur
            ).exists():
                raise ValidationError(
                    "Ce compte possede deja un profil agent."
                )

            if utilisateur.is_superuser or utilisateur.is_staff:
                raise ValidationError(
                    "Ce compte privilegie necessite un traitement specifique."
                )

            exiger_gestion_compte(auteur, utilisateur)

            verifier_matricule_unique(
                utilisateur.username, utilisateur.pk
            )

            verifier_email_unique(
                utilisateur.email, utilisateur.pk
            )

            normaliser_nom(utilisateur.last_name)
            normaliser_prenom(utilisateur.first_name)

            grade, telephone, fonctions = verifier_profil(
                grade_id, telephone, fonctions_ids
            )

            profil = ProfilAgent.objects.create(
                utilisateur=utilisateur,
                grade=grade,
                telephone=telephone,
            )

            profil.fonctions.set(fonctions)

            journaliser(
                auteur=auteur,
                action="agent.rattacher",
                objet=profil,
                details={
                    "utilisateur_id": utilisateur.pk,
                    "grade_id": profil.grade_id,
                },
            )

            return profil

    except IntegrityError as erreur:
        raise ValidationError(
            "Impossible de rattacher le profil : conflit de donnees."
        ) from erreur


@transaction.atomic
def modifier_statut_agent(*, auteur_id, profil_id, actif, choix_disponibilites=None, identifiant=None):
    from .journal import journaliser

    auteur = charger_auteur(auteur_id)

    if not isinstance(actif, bool):
        raise ValidationError("Statut du compte invalide.")

    profil_id = verifier_identifiant(profil_id)

    profil = ProfilAgent.objects.select_related(
        "utilisateur"
    ).filter(pk=profil_id).first()

    if profil is None:
        raise ValidationError("Ce profil agent n'existe pas.")

    utilisateur = profil.utilisateur

    verifier_gestion_statut(auteur, utilisateur)

    ancien_statut = utilisateur.is_active

    if ancien_statut == actif:
        return False

    if actif:
        from ..models import Disponibilite
        reference = timezone.now()
        futur = Disponibilite.objects.filter(profil=profil, fin__gt=reference).exists()
        if futur and choix_disponibilites not in {"conserver", "supprimer"}:
            raise ValidationError("Choisissez de conserver ou de supprimer les disponibilités futures.")
        if choix_disponibilites == "supprimer":
            from .ecritures_disponibilites import effacer_futur_a_la_reactivation
            effacer_futur_a_la_reactivation(auteur, profil, reference, identifiant)

    changement_requis = actif and utilisateur.has_usable_password() and compte_privilegie(utilisateur) and SecuriteCompte.objects.filter(
        utilisateur=utilisateur, mot_de_passe_administre=True,
    ).exists()
    configure = administrateurs_actifs().exists()
    utilisateur.is_active = actif
    utilisateur.save(update_fields=["is_active"])
    verifier_dernier_administrateur(configure)

    from .securite import revoquer_acces_compte

    revoquer_acces_compte(utilisateur.pk, changement_requis=True if changement_requis else None)

    journaliser(
        auteur=auteur,
        action="agent.activer" if actif else "agent.desactiver",
        objet=profil,
        details={
            "avant": ancien_statut,
            "apres": actif,
            "sessions_revoquees": True,
            "reconnexion_requise": actif,
            "changement_requis": actif and SecuriteCompte.objects.filter(
                utilisateur=utilisateur, changement_mot_de_passe_requis=True,
            ).exists(),
        },
    )

    return True


def appliquer_grade_demande(*, auteur, profil, valeur, element_demande_id):
    """Applique le grade dans la transaction de décision."""
    exiger_cible_operationnelle(profil.utilisateur)
    exiger_permission(auteur, cat.MODIFIER)
    grade = Grade.objects.filter(pk=valeur, active=True).first()
    if grade is None:
        raise ValidationError("Ce grade est archivé ou introuvable.")
    profil.grade = grade
    profil.save(update_fields=["grade"])
    journaliser(auteur=auteur, action="agent.identite_validee", objet=profil, details={"champ": "grade"},
                element_demande_id=element_demande_id)
