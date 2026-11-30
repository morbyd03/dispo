from django import forms
from django.conf import settings
from django.contrib.admin.forms import AdminAuthenticationForm
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, SetPasswordForm, UsernameField
from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import ValidationError
from django.utils import timezone

from .identites import cle_matricule, comptes_par_email, comptes_par_matricule
from .limitations_securite import atteint, cle_ip, enregistrer_tentative, lire_compteur
from .services.securite import changement_mot_de_passe_requis


def resoudre_identifiant(identifiant, technique=False):
    comptes = get_user_model().objects
    if technique:
        return comptes.filter(username=identifiant).first()
    if "@" in identifiant:
        comptes = comptes_par_email(identifiant) | comptes.filter(username=identifiant)
    else:
        cle = cle_matricule(identifiant)
        comptes = comptes_par_matricule(cle) if cle is not None else comptes.filter(username=identifiant)
    candidats = list(comptes.order_by("pk")[:2])
    return candidats[0] if len(candidats) == 1 else None


class LimitationConnexionMixin:
    technique = False

    def clean(self):
        identifiant = self.cleaned_data.get("username")
        mot_de_passe = self.cleaned_data.get("password")
        if not identifiant or not mot_de_passe:
            return super().clean()

        maintenant = timezone.now()
        fenetre = settings.DISPO_CONNEXION_FENETRE
        blocage = settings.DISPO_CONNEXION_BLOCAGE
        seuil_ip = settings.DISPO_CONNEXION_SEUIL_IP
        seuil_compte = settings.DISPO_CONNEXION_SEUIL_COMPTE
        ip = cle_ip("connexion:ip", self.request)
        compteur_ip = lire_compteur(ip, maintenant)
        if atteint(compteur_ip, seuil_ip):
            raise self.get_invalid_login_error()

        compte = resoudre_identifiant(identifiant, self.technique)
        cle = f"connexion:compte:{compte.pk}" if compte else None
        compteur = lire_compteur(cle, maintenant) if cle else None
        compte_bloque = atteint(compteur, seuil_compte)
        try:
            if compte is None or compte_bloque or not compte.has_usable_password():
                make_password(mot_de_passe)
                raise self.get_invalid_login_error()
            self.cleaned_data["username"] = compte.get_username()
            resultat = super().clean()
        except ValidationError:
            enregistrer_tentative(ip, compteur_ip, maintenant, seuil_ip, fenetre, blocage)
            if cle and not compte_bloque:
                enregistrer_tentative(cle, compteur, maintenant, seuil_compte, fenetre, blocage)
            raise self.get_invalid_login_error() from None
        finally:
            self.cleaned_data["username"] = identifiant

        if compteur:
            compteur.delete()
        return resultat


class ConnexionForm(LimitationConnexionMixin, AuthenticationForm):
    username = UsernameField(
        label="Matricule, identifiant ou adresse e-mail",
        max_length=254,
        widget=forms.TextInput(attrs={"autofocus": True, "autocomplete": "username"}),
    )
    rester_connecte = forms.BooleanField(label="Rester connecté", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        champ = self.fields["username"]
        champ.max_length = 254
        champ.widget.attrs["maxlength"] = 254


class ConnexionTechniqueForm(LimitationConnexionMixin, AdminAuthenticationForm):
    technique = True

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser:
            raise self.get_invalid_login_error()


class DefinitionMotDePasseForm(SetPasswordForm):
    confirmation = forms.CharField(widget=forms.HiddenInput)
    exiger_changement = forms.BooleanField(
        label="Exiger le changement du mot de passe à la prochaine connexion",
        initial=True, required=False,
    )


class NouveauMotDePasseDifferentMixin:
    def clean(self):
        donnees = super().clean()
        nouveau = donnees.get("new_password2")
        if (
            nouveau
            and changement_mot_de_passe_requis(self.user.pk)
            and check_password(nouveau, self.user.password)
        ):
            self.add_error("new_password2", "Choisissez un mot de passe différent du mot de passe actuel.")
        return donnees


class ReinitialisationMotDePasseForm(NouveauMotDePasseDifferentMixin, SetPasswordForm):
    pass


class ChangementMotDePasseForm(NouveauMotDePasseDifferentMixin, PasswordChangeForm):
    pass
