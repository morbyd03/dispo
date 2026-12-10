from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse

from . import catalogue_habilitations as cat
from .autorisations import (
    GROUPE_ADMINISTRATEURS, a_habilitation, compte_privilegie,
    exiger_gestion_compte, permissions_catalogue, provenance_habilitations,
)
from .models import JournalAction, ProfilAgent, ProfilHabilitation, SecuriteCompte
from .services.agents import modifier_statut_agent
from .services.droits import confirmer_operation, etat_droits_agent, preparer_operation
from .services.securite import version_securite_compte


class BaseHabilitations:
    def preparer_agents(self):
        User = get_user_model()
        self.technique = User.objects.create_user(username="technique", is_superuser=True, is_staff=True)
        self.admin = self.creer_agent("admin")
        self.cible = self.creer_agent("agent")
        self.autre = self.creer_agent("autre")
        self.groupe, _ = Group.objects.get_or_create(name=GROUPE_ADMINISTRATEURS)
        self.admin.utilisateur.groups.add(self.groupe)

    def creer_agent(self, username):
        utilisateur = get_user_model().objects.create_user(username=username, email=f"{username}@example.test")
        return ProfilAgent.objects.create(utilisateur=utilisateur)

    def operation_agent(self, agent=None, **options):
        agent = agent or self.cible
        return {"type": "agent", "agent": agent.pk, **etat_droits_agent(agent.utilisateur), **options}

    def operation_profil(self, nom, *droits, profil=None, mode="enregistrer"):
        return {
            "type": "profil", "profil": profil.pk if profil else None, "mode": mode,
            "nom": nom, "description": "Profil fictif", "droits": list(droits),
        }

    def preparer(self, operation, *, auteur=None):
        return preparer_operation(auteur_id=(auteur or self.admin.utilisateur).pk, operation=operation)

    def confirmer(self, brouillon, *, auteur=None):
        return confirmer_operation(auteur_id=(auteur or self.admin.utilisateur).pk, identifiant=brouillon.identifiant)

    def appliquer(self, operation, *, auteur=None):
        brouillon, _ = self.preparer(operation, auteur=auteur)
        return self.confirmer(brouillon, auteur=auteur)

    def creer_profil(self, nom, *droits):
        self.appliquer(self.operation_profil(nom, *droits))
        return ProfilHabilitation.objects.get(nom=nom)


class ServicesDroitsTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()

    def test_initialisation_du_statut_et_profils_types_personnalisables(self):
        profil = ProfilHabilitation.objects.get(nom="Référent diSPo")
        self.appliquer(self.operation_profil("Aide locale", cat.CONSULTER, profil=profil))
        a_supprimer = ProfilHabilitation.objects.get(nom="Gestionnaire personnel")
        for mode in ("archiver", "supprimer"):
            self.appliquer(self.operation_profil(a_supprimer.nom, profil=a_supprimer, mode=mode))
        call_command("initialiser_dispo", verbosity=0)
        self.assertFalse(self.groupe.permissions.exists())
        self.assertTrue(ProfilHabilitation.objects.filter(pk=profil.pk, nom="Aide locale").exists())
        self.assertFalse(ProfilHabilitation.objects.filter(nom=a_supprimer.nom).exists())

    def test_statut_special_sans_droit_technique(self):
        for droit, definition in cat.CATALOGUE.items():
            self.assertEqual(a_habilitation(self.admin.utilisateur, droit), not definition.octroi_explicite)
        self.assertFalse(self.admin.utilisateur.has_perm("auth.change_user"))
        self.appliquer(self.operation_agent(administrateur_dispo=True))
        self.assertTrue(a_habilitation(self.cible.utilisateur, cat.IMPORT))
        self.cible.utilisateur.refresh_from_db()
        self.assertFalse(self.cible.utilisateur.is_staff or self.cible.utilisateur.is_superuser)
        self.appliquer(self.operation_agent(administrateur_dispo=False))
        self.assertFalse(a_habilitation(self.cible.utilisateur, cat.IMPORT))

    def test_dernier_administrateur_retrait_et_desactivation(self):
        with self.assertRaisesMessage(ValidationError, "conserver un administrateur"):
            self.preparer(self.operation_agent(self.admin, administrateur_dispo=False))
        with self.assertRaisesMessage(ValidationError, "conserver un administrateur"):
            modifier_statut_agent(auteur_id=self.admin.utilisateur_id, profil_id=self.admin.pk, actif=False)
        self.admin.utilisateur.refresh_from_db()
        self.assertTrue(self.admin.utilisateur.is_active)
        self.assertTrue(self.admin.utilisateur.groups.filter(pk=self.groupe.pk).exists())
        self.assertFalse(JournalAction.objects.exists())

    def test_profils_et_droits_individuels_cumules_archive_et_reactivation(self):
        personnel = self.creer_profil("Personnel local", cat.CONSULTER, cat.MODIFIER, cat.CONSULTER_QUALIFICATIONS)
        qualification = self.creer_profil("Qualifications locales", cat.QUALIFICATION_AJOUT)
        utilisateur = self.cible.utilisateur
        commande = self.operation_agent(
            profils=[personnel.pk, qualification.pk], delegations=[cat.QUALIFICATION_AJOUT],
        )
        self.appliquer(commande)
        self.assertEqual(provenance_habilitations(utilisateur)[cat.QUALIFICATION_AJOUT],
                         ["Habilitation individuelle", qualification.nom])
        version = version_securite_compte(utilisateur.pk)
        self.appliquer(self.operation_agent(delegations=[]))
        self.assertEqual(version_securite_compte(utilisateur.pk), version)
        self.assertTrue(a_habilitation(utilisateur, cat.QUALIFICATION_AJOUT))
        self.appliquer(self.operation_profil(personnel.nom, profil=personnel, mode="archiver"))
        self.assertEqual(provenance_habilitations(utilisateur), {})
        self.assertGreater(version_securite_compte(utilisateur.pk), version)
        self.appliquer(self.operation_profil(personnel.nom, profil=personnel, mode="reactiver"))
        self.assertTrue(a_habilitation(utilisateur, cat.QUALIFICATION_AJOUT))

    def test_modification_profil_partage_ne_revoque_que_perte_effective(self):
        profil = self.creer_profil("Profil commun", cat.CONSULTER, cat.MODIFIER)
        self.appliquer({
            "type": "attributions", "profil": profil.pk, "attribuer": True,
            "agents": [self.cible.pk, self.autre.pk],
        })
        self.appliquer(self.operation_agent(self.autre, delegations=[cat.MODIFIER]))
        versions = [version_securite_compte(p.utilisateur_id) for p in (self.cible, self.autre)]
        brouillon, (lignes, _, _) = self.preparer(self.operation_profil(profil.nom, cat.CONSULTER, profil=profil))
        self.assertEqual([ligne["perdus"] for ligne in lignes], [[cat.MODIFIER], []])
        self.assertTrue(a_habilitation(self.cible.utilisateur, cat.MODIFIER))
        self.confirmer(brouillon)
        self.assertEqual(version_securite_compte(self.cible.utilisateur_id), versions[0] + 1)
        self.assertEqual(version_securite_compte(self.autre.utilisateur_id), versions[1])
        self.assertFalse(a_habilitation(self.cible.utilisateur, cat.MODIFIER))

    def test_refus_technique_et_conservation_des_attributions_hors_catalogue(self):
        cible = self.cible.utilisateur
        groupe = Group.objects.create(name="Historique")
        droit = Permission.objects.get(content_type__app_label="auth", codename="change_user")
        cible.groups.add(groupe)
        cible.user_permissions.add(droit)
        for operation in (self.operation_agent(delegations=["auth.change_user"]),
                          self.operation_profil("Intrus", "auth.change_user")):
            with self.assertRaises(ValidationError):
                self.preparer(operation)
        with self.assertRaises(PermissionDenied):
            self.preparer(self.operation_agent(), auteur=cible)
        self.appliquer(self.operation_agent(delegations=[cat.CONSULTER]))
        self.assertTrue(cible.groups.filter(pk=groupe.pk).exists())
        self.assertTrue(cible.user_permissions.filter(pk=droit.pk).exists())
        self.assertFalse(a_habilitation(cible, cat.MODIFIER))
        cible.is_staff = True
        cible.save(update_fields=["is_staff"])
        with self.assertRaises(PermissionDenied):
            self.preparer(self.operation_agent())

    def test_retrait_rend_compte_ordinaire_et_restitution_impose_changement(self):
        cible = self.cible.utilisateur
        commande = self.operation_agent(delegations=[cat.CONSULTER, cat.MODIFIER])
        self.appliquer(commande)
        with self.assertRaises(PermissionDenied):
            exiger_gestion_compte(self.admin.utilisateur, cible, cat.MOT_DE_PASSE)
        self.appliquer(self.operation_agent(delegations=[]))
        self.assertFalse(compte_privilegie(cible))
        exiger_gestion_compte(self.admin.utilisateur, cible, cat.MOT_DE_PASSE)
        cible.set_password("Fictif-test-administre!4567")
        cible.save(update_fields=["password"])
        SecuriteCompte.objects.filter(utilisateur=cible).update(mot_de_passe_administre=True)
        brouillon, (lignes, _, _) = self.preparer(commande)
        self.assertTrue(lignes[0]["changement_mot_de_passe_requis"])
        self.assertFalse(SecuriteCompte.objects.get(utilisateur=cible).changement_mot_de_passe_requis)
        self.confirmer(brouillon)
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=cible).changement_mot_de_passe_requis)

    def test_controle_transactionnel_et_aucun_journal_pour_un_non_changement(self):
        self.appliquer(self.operation_agent())
        self.assertFalse(JournalAction.objects.exists())
        brouillon, _ = self.preparer(self.operation_agent(delegations=[cat.CONSULTER]))
        with patch("planning.services.droits.journaliser", side_effect=ValidationError("Échec du journal")):
            with self.assertRaises(ValidationError):
                self.confirmer(brouillon)
        self.assertFalse(a_habilitation(self.cible.utilisateur, cat.CONSULTER))
        self.confirmer(brouillon)
        self.assertTrue(a_habilitation(self.cible.utilisateur, cat.CONSULTER))
        self.assertEqual(
            JournalAction.objects.get(action="agent.modifier_droits").auteur, self.admin.utilisateur,
        )

    def test_fausse_permission_et_groupe_mixte_non_attribuables(self):
        profil = self.creer_profil("Ordinaires", cat.CONSULTER)
        permission = Permission.objects.get(content_type__app_label="auth", codename="change_user")
        self.assertNotIn(permission, permissions_catalogue())
        profil.groupe.permissions.add(permission)
        with self.assertRaises(ValidationError):
            self.preparer(self.operation_agent(profils=[profil.pk]))

    def test_gain_sensible_par_profil_partage_et_dependance(self):
        # Une attribution inopérante devient sensible seulement avec son prérequis.
        profil = self.creer_profil("Qualification ciblée", cat.QUALIFICATION_AJOUT)
        self.appliquer(self.operation_agent(profils=[profil.pk]))
        cible = self.cible.utilisateur
        cible.set_password("Fictif-test-administre!4567")
        cible.save(update_fields=["password"])
        SecuriteCompte.objects.filter(utilisateur=self.cible.utilisateur).update(mot_de_passe_administre=True)
        self.assertFalse(compte_privilegie(self.cible.utilisateur))
        operation = self.operation_profil(
            profil.nom, cat.CONSULTER_QUALIFICATIONS, cat.QUALIFICATION_AJOUT, profil=profil,
        )
        brouillon, (lignes, _, _) = self.preparer(operation)
        self.assertTrue(lignes[0]["changement_mot_de_passe_requis"])
        self.assertFalse(SecuriteCompte.objects.get(utilisateur=self.cible.utilisateur).changement_mot_de_passe_requis)
        self.confirmer(brouillon)
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=self.cible.utilisateur).changement_mot_de_passe_requis)

    def test_o02_secret_personnel_droits_directs_heritage_et_provenance(self):
        from .test_authentification import MOT_DE_PASSE, connexion

        cible = self.cible.utilisateur
        cible.set_password(MOT_DE_PASSE)
        cible.save(update_fields=["password"])
        profil = self.creer_profil("Disponibilités O02", cat.DISPONIBILITES_AUTRUI)
        route = reverse("mon_profil")
        clients = [Client(), Client()]
        for client in clients:
            self.assertEqual(connexion(client, cible.username, persistante=True).status_code, 302)

        lignes, _, _ = self.appliquer(self.operation_agent(
            profils=[profil.pk], delegations=[cat.HISTORIQUE_DISPONIBILITES],
        ))
        self.assertTrue(lignes[0]["sessions_revoquees"])
        self.assertFalse(lignes[0]["changement_mot_de_passe_requis"])
        for client in clients:
            self.assertEqual(client.get(route, secure=True).status_code, 302)
            self.assertEqual(connexion(client, cible.username, persistante=True).status_code, 302)
            self.assertEqual(client.get(route, secure=True).status_code, 200)

        version = version_securite_compte(cible.pk)
        lignes, _, _ = self.appliquer(self.operation_agent(
            profils=[], delegations=[cat.DISPONIBILITES_AUTRUI, cat.HISTORIQUE_DISPONIBILITES],
        ))
        self.assertFalse(lignes[0]["sessions_revoquees"])
        self.assertEqual(version_securite_compte(cible.pk), version)
        self.assertEqual(clients[0].get(route, secure=True).status_code, 200)
        evenement = JournalAction.objects.get(action="compte.revoquer_sessions_habilitations", objet_id=cible.pk)
        self.assertEqual(evenement.details, {
            "sessions_revoquees": True, "reconnexion_requise": True, "changement_requis": False,
        })

    def test_attribution_collective_annule_les_ecritures_si_le_journal_echoue(self):
        profil = self.creer_profil("Qualification ciblée", cat.CONSULTER)
        brouillon, _ = self.preparer({
            "type": "attributions", "profil": profil.pk, "attribuer": True,
            "agents": [self.cible.pk, self.autre.pk],
        })
        with patch("planning.services.droits.JournalAction.objects.bulk_create", side_effect=ValidationError("Journal")):
            with self.assertRaises(ValidationError):
                self.confirmer(brouillon)
        self.assertFalse(profil.groupe.user_set.exists())
        self.confirmer(brouillon)
        self.assertEqual(profil.groupe.user_set.count(), 2)
        self.assertEqual(JournalAction.objects.filter(action="agent.modifier_droits").count(), 2)
