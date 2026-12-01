import sys
import warnings
from getpass import GetPassWarning, getpass

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.views.decorators.debug import sensitive_variables

from planning.identites import verifier_email_unique
from planning.models import ProfilAgent
from planning.services.journal import journaliser
from planning.services.securite import revoquer_acces_compte


def saisir_secret(invite):
    # Refuser le repli de getpass si la saisie ne peut pas être masquée.
    with warnings.catch_warnings():
        warnings.simplefilter("error", GetPassWarning)
        try:
            return getpass(invite)
        except (GetPassWarning, EOFError) as erreur:
            raise CommandError("La saisie masquée est indisponible.") from erreur


class Command(BaseCommand):
    help = "Répare un compte opérationnel par adresse officielle ou mot de passe provisoire."

    def add_arguments(self, parser):
        parser.add_argument("--auteur", required=True, help="Identifiant exact du superutilisateur technique.")
        parser.add_argument("--compte", required=True, help="Matricule ou identifiant exact du compte opérationnel.")
        parser.add_argument(
            "--mode", choices=("email", "mot-de-passe"), default="email",
            help="Choisir le mode de récupération après vérification de l’identité du titulaire.",
        )

    @sensitive_variables("mot_de_passe", "provisoire")
    def handle(self, *args, **options):
        if not sys.stdin.isatty():
            raise CommandError("Une session terminal interactive est requise.")
        mot_de_passe = saisir_secret("Mot de passe du superutilisateur technique : ")
        adresse = provisoire = None
        if options["mode"] == "email":
            adresse = input("Nouvelle adresse officielle vérifiée hors application : ")
        else:
            provisoire = saisir_secret("Mot de passe provisoire : ")
            if saisir_secret("Confirmer le mot de passe provisoire : ") != provisoire:
                raise CommandError("Les mots de passe provisoires diffèrent.")

        if input("Confirmer la récupération (saisir l’identifiant exact du compte) : ") != options["compte"]:
            raise CommandError("Récupération annulée.")
        try:
            self.reparer(options["auteur"], options["compte"], mot_de_passe,
                         adresse=adresse, mot_de_passe_provisoire=provisoire)
        except ValidationError as erreur:
            raise CommandError(" ".join(erreur.messages)) from erreur
        if options["mode"] == "email":
            self.stdout.write("Adresse enregistrée. Le titulaire peut demander un lien de récupération.")
        else:
            self.stdout.write("Mot de passe provisoire enregistré. Son changement est obligatoire à la connexion.")

    @transaction.atomic
    @sensitive_variables("mot_de_passe", "mot_de_passe_provisoire")
    def reparer(self, auteur, compte, mot_de_passe, adresse=None, *, mot_de_passe_provisoire=None):
        User = get_user_model()
        technique = User.objects.filter(username=auteur, is_staff=True, is_superuser=True, is_active=True).first()
        if technique is None or not check_password(mot_de_passe, technique.password):
            raise CommandError("Authentification technique refusée.")
        cible = User.objects.filter(username=compte, is_staff=False, is_superuser=False).first()
        if cible is None or not ProfilAgent.objects.filter(utilisateur=cible).exists():
            raise CommandError("Compte opérationnel introuvable.")
        if (adresse is None) == (mot_de_passe_provisoire is None):
            raise CommandError("Choisissez un mode unique de récupération.")

        changement_requis = mot_de_passe_provisoire is not None
        if changement_requis:
            validate_password(mot_de_passe_provisoire, cible)
            if check_password(mot_de_passe_provisoire, cible.password):
                raise ValidationError("Choisissez un mot de passe provisoire différent du mot de passe actuel.")
            cible.set_password(mot_de_passe_provisoire)
            cible.save(update_fields=["password"])
        else:
            cible.email = verifier_email_unique(adresse, cible.pk)
            cible.set_unusable_password()
            cible.save(update_fields=["email", "password"])
        revoquer_acces_compte(cible.pk, changement_requis=changement_requis, mot_de_passe_administre=True)
        journaliser(
            auteur=technique, action="compte.recuperation_technique", objet=cible,
            details={"mode": "mot-de-passe" if changement_requis else "email"},
        )
