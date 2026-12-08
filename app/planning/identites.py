from django.core.exceptions import ValidationError
from django.core.validators import validate_email


def normaliser_matricule(valeur):
    matricule = str(valeur or "").strip()

    if not matricule:
        raise ValidationError("Le matricule est obligatoire.")

    if len(matricule) > 150:
        raise ValidationError("Le matricule est trop long.")

    if not matricule.isascii() or not matricule.isdigit():
        raise ValidationError(
            "Le matricule doit contenir uniquement des chiffres."
        )

    return matricule


def normaliser_email(valeur):
    email = str(valeur or "").strip().lower()

    if not email:
        raise ValidationError("L'adresse e-mail est obligatoire.")

    if not email.isascii():
        raise ValidationError(
            "L'adresse e-mail doit utiliser des caracteres ASCII."
        )

    if len(email) > 254:
        raise ValidationError("L'adresse e-mail est trop longue.")

    validate_email(email)

    return email


def normaliser_nom(valeur):
    nom = " ".join(str(valeur or "").split())

    if not nom:
        raise ValidationError("Le nom est obligatoire.")

    if len(nom) > 150:
        raise ValidationError("Le nom est trop long.")

    return nom


def normaliser_prenom(valeur):
    prenom = " ".join(str(valeur or "").split())

    if not prenom:
        raise ValidationError("Le prenom est obligatoire.")

    if len(prenom) > 150:
        raise ValidationError("Le prenom est trop long.")

    return prenom


def verifier_matricule_unique(valeur, utilisateur_id=None):
    matricule = normaliser_matricule(valeur)
    verifier_identifiant_numerique_unique(matricule, utilisateur_id)
    return matricule


def cle_matricule(matricule):
    if matricule.isascii() and matricule.isdigit():
        return matricule.lstrip("0") or "0"
    return None


def comptes_par_matricules(cles):
    from django.contrib.auth import get_user_model
    from django.db.models import Func, Value

    return get_user_model().objects.alias(
        matricule_sans_zeros=Func("username", Value("0"), function="LTRIM"),
    ).filter(
        username__regex=r"\A[0-9]+\Z",
        matricule_sans_zeros__in=["" if cle == "0" else cle for cle in cles],
    )


def comptes_par_matricule(cle):
    return comptes_par_matricules([cle])


def verifier_identifiant_numerique_unique(identifiant, utilisateur_id=None):
    cle = cle_matricule(identifiant)
    if cle is not None and comptes_par_matricule(cle).exclude(pk=utilisateur_id).exists():
        raise ValidationError("Ce matricule est déjà utilisé, avec ou sans ses zéros initiaux.")


def verifier_email_unique(valeur, utilisateur_id=None):
    email = normaliser_email(valeur)
    if comptes_par_email(email).exclude(pk=utilisateur_id).exists():
        raise ValidationError(
            "Cette adresse e-mail est déjà utilisée."
        )
    if identifiants_par_email(email).exclude(pk=utilisateur_id).exists():
        raise ValidationError(
            "Cette adresse e-mail correspond à l’identifiant d’un autre compte."
        )
    return email


def comptes_par_email(email):
    from django.contrib.auth import get_user_model
    from django.db.models import Func

    return get_user_model().objects.alias(
        email_normalise=Func("email", function="dispo_email_normalise"),
    ).filter(email_normalise=email.strip().casefold()).exclude(email="")


def identifiants_par_email(email):
    from django.contrib.auth import get_user_model
    from django.db.models import Func

    return get_user_model().objects.alias(
        identifiant_normalise=Func("username", function="dispo_email_normalise"),
    ).filter(identifiant_normalise=email.strip().casefold())
