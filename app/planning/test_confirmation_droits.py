from datetime import timedelta
from uuid import uuid4

from django.contrib.auth.models import Group, Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase
from django.utils import timezone

from . import catalogue_habilitations as cat
from .autorisations import a_habilitation
from .models import ConfirmationHabilitations
from .services.securite import revoquer_acces_compte
from .test_services_droits import BaseHabilitations


class ConfirmationDroitsTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()

    def test_usage_unique_et_liaison_auteur(self):
        brouillon, _ = self.preparer(self.operation_agent(delegations=[cat.CONSULTER]))
        self.assertFalse(a_habilitation(self.cible.utilisateur, cat.CONSULTER))
        with self.assertRaises(ValidationError):
            self.confirmer(brouillon, auteur=self.technique)
        self.confirmer(brouillon)
        self.assertTrue(a_habilitation(self.cible.utilisateur, cat.CONSULTER))
        with self.assertRaises(ValidationError):
            self.confirmer(brouillon)

    def test_expiration_identifiant_aleatoire_et_nouvelle_preparation(self):
        ancien, _ = self.preparer(self.operation_agent())
        nouveau, _ = self.preparer(self.operation_agent())
        with self.assertRaises(ValidationError):
            self.confirmer(ancien)
        ConfirmationHabilitations.objects.filter(pk=nouveau.pk).update(expire_le=timezone.now() - timedelta(seconds=1))
        with self.assertRaises(ValidationError):
            self.confirmer(nouveau)
        nouveau.identifiant = uuid4()
        with self.assertRaises(ValidationError):
            self.confirmer(nouveau)

    def test_empreinte_de_la_cible(self):
        groupe = Group.objects.create(name="Autre groupe")
        permission = Permission.objects.get(codename="add_competenceagent")
        cible = self.cible.utilisateur
        modifications = (
            lambda: cible.groups.add(groupe),
            lambda: cible.user_permissions.add(permission),
            lambda: revoquer_acces_compte(cible.pk),
            lambda: type(cible).objects.filter(pk=cible.pk).update(is_active=False),
        )
        for modifier in modifications:
            with self.subTest(modifier=modifier):
                brouillon, _ = self.preparer(self.operation_agent(delegations=[cat.CONSULTER]))
                modifier()
                with self.assertRaises(ValidationError):
                    self.confirmer(brouillon)

    def test_empreinte_auteur_revocation_et_perte_retablie(self):
        auteur = self.admin.utilisateur
        brouillon, _ = self.preparer(self.operation_agent())
        revoquer_acces_compte(auteur.pk)
        with self.assertRaises(ValidationError):
            self.confirmer(brouillon)
        brouillon, _ = self.preparer(self.operation_agent())
        auteur.groups.remove(self.groupe)
        auteur.groups.add(self.groupe)
        with self.assertRaises(ValidationError):
            self.confirmer(brouillon)
        type(auteur).objects.filter(pk=auteur.pk).update(is_active=False)
        with self.assertRaises(PermissionDenied):
            self.confirmer(brouillon)

    def test_titulaire_ajoute_apres_apercu_et_modification_concurrente_profil(self):
        profil = self.creer_profil("Un profil", cat.CONSULTER)
        operation = self.operation_profil(profil.nom, cat.CONSULTER, cat.MODIFIER, profil=profil)
        brouillon, _ = self.preparer(operation)
        self.appliquer(self.operation_agent(profils=[profil.pk]), auteur=self.technique)
        with self.assertRaises(ValidationError):
            self.confirmer(brouillon)
        brouillon, _ = self.preparer(operation)
        self.appliquer(self.operation_profil(profil.nom, cat.CONSULTER, cat.CREER, profil=profil), auteur=self.technique)
        with self.assertRaises(ValidationError):
            self.confirmer(brouillon)
