from django.test import TestCase

from . import catalogue_habilitations as cat
from .habilitations import HabilitationsAgentForm
from .models import ConfirmationHabilitations
from .test_services_droits import BaseHabilitations


class FormulaireDroitsTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()

    def test_initialisation_composition_et_attribution(self):
        profil = self.creer_profil("Profil initial", cat.CONSULTER)
        self.appliquer(self.operation_agent(profils=[profil.pk], delegations=[cat.MODIFIER], administrateur_dispo=True))
        form = HabilitationsAgentForm(agent=self.cible)
        self.assertEqual(form.initial, {
            "profils": [profil.pk], "delegations": [cat.MODIFIER], "administrateur_dispo": True,
        })

    def test_validation_sans_ecriture_et_champs_techniques_ignores(self):
        form = HabilitationsAgentForm({
            "delegations": [cat.MODIFIER], "administrateur_dispo": "on", "is_staff": "on",
        }, agent=self.cible)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.operation(self.cible), self.operation_agent(
            delegations=[cat.MODIFIER], administrateur_dispo=True,
        ))
        self.assertFalse(ConfirmationHabilitations.objects.exists())
        self.assertFalse(self.cible.utilisateur.user_permissions.exists())

    def test_profil_archive_peut_etre_retire_par_le_formulaire(self):
        profil = self.creer_profil("Profil initial", cat.CONSULTER)
        self.appliquer(self.operation_agent(profils=[profil.pk]))
        self.appliquer(self.operation_profil(profil.nom, profil=profil, mode="archiver"))
        self.assertIn(profil, HabilitationsAgentForm(agent=self.cible).fields["profils"].queryset)
        self.assertNotIn(profil, HabilitationsAgentForm(agent=self.autre).fields["profils"].queryset)
        form = HabilitationsAgentForm({}, agent=self.cible)
        self.assertTrue(form.is_valid())
        self.assertEqual(form.operation(self.cible)["profils"], [])
