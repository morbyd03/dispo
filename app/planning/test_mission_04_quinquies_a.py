from django.contrib.auth.models import Group, Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from . import catalogue_habilitations as cat
from .autorisations import a_habilitation, compte_privilegie
from .models import CompetenceAgent, Grade, JournalAction, SecuriteCompte
from .services.demandes_profil import creer_demande
from .test_demandes_groupees import decision_unitaire
from .services.export_agents import exporter_agents_csv
from .services.import_agents import executer_import_agents, preparer_confirmation_import
from .test_services_droits import BaseHabilitations


class MissionQuinquiesTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()

    def accorder(self, profil, *droits):
        self.appliquer(self.operation_agent(profil, delegations=[cat.CONSULTER, *droits]))

    def test_agent_ordinaire_garde_ses_parcours_sans_groupe(self):
        utilisateur = self.cible.utilisateur
        self.client.force_login(utilisateur)
        for route in ("mon_profil", "liste_agents", "mes_disponibilites", "planning_hebdomadaire", "changer_mot_de_passe"):
            self.assertEqual(self.client.get(reverse(route), secure=True).status_code, 200)
        profil = self.client.get(reverse("mon_profil"), secure=True)
        self.assertNotContains(profil, "Mes responsabilités")
        self.assertNotContains(profil, 'id="habilitations"')
        self.assertFalse(utilisateur.groups.exists())

    def test_compte_ordinaire_sans_profil_ne_consulte_pas_le_planning_collectif(self):
        from django.contrib.auth import get_user_model

        utilisateur = get_user_model().objects.create_user(username="sans-profil")
        self.client.force_login(utilisateur)
        self.assertRedirects(
            self.client.get(reverse("mes_disponibilites"), secure=True), reverse("mon_profil"),
            fetch_redirect_response=False,
        )
        for route in ("planning_hebdomadaire", "couverture_ssuap_calendrier"):
            self.assertEqual(self.client.get(reverse(route), secure=True).status_code, 403)

    def test_groupe_vide_et_source_de_consultation_session_ordinaire(self):
        cible = self.cible.utilisateur
        cible.groups.add(Group.objects.create(name="Groupe sans droit"))
        self.assertFalse(compte_privilegie(cible))
        self.accorder(self.cible)
        self.assertFalse(compte_privilegie(cible))
        self.accorder(self.cible, cat.EXPORT)
        self.assertTrue(compte_privilegie(cible))

    def test_retrait_du_droit_evacue_la_session_et_ignore_les_caches_django(self):
        cible = self.cible.utilisateur
        self.accorder(self.cible, cat.EXPORT)
        self.assertTrue(cible.has_perm(cat.EXPORT))
        self.client.force_login(cible)
        url = reverse("telecharger_export_agents")
        self.assertEqual(self.client.get(url, secure=True).status_code, 200)
        self.accorder(self.cible)
        self.assertFalse(a_habilitation(cible, cat.EXPORT))
        self.assertIn("next=", self.client.get(url, secure=True).url)
        self.client.force_login(cible)
        self.assertEqual(self.client.get(url, secure=True).status_code, 403)

    def test_export_et_import_independants_et_autorisations_dans_csv(self):
        self.accorder(self.cible, cat.EXPORT)
        self.assertIn(b"matricule", exporter_agents_csv(utilisateur_id=self.cible.utilisateur_id))
        contenu = b"matricule;nom;prenom;grade;email\n00990;Martin;Iris;SAP1;iris@example.test\n"
        arguments = {"contenu": contenu, "utilisateur_id": self.cible.utilisateur_id}
        with self.assertRaises(PermissionDenied):
            preparer_confirmation_import(**arguments)
        self.accorder(self.cible, cat.IMPORT)
        with self.assertRaises(PermissionDenied):
            exporter_agents_csv(utilisateur_id=self.cible.utilisateur_id)
        with self.assertRaises(PermissionDenied):
            preparer_confirmation_import(**arguments)
        self.accorder(self.cible, cat.IMPORT, cat.CREER)
        jeton = preparer_confirmation_import(**arguments)["jeton"]
        bilan = executer_import_agents(**arguments, jeton=jeton)
        self.assertEqual(bilan["creations"], 1)

    def test_import_ne_retire_pas_de_fonction_avec_le_seul_droit_dattribution(self):
        from .models import FonctionAgent

        profil = self.creer_agent("007")
        profil.grade = Grade.objects.get(code="SAP1")
        profil.save(update_fields=["grade"])
        utilisateur = profil.utilisateur
        utilisateur.first_name = "Iris"
        utilisateur.last_name = "Martin"
        utilisateur.save(update_fields=["first_name", "last_name"])
        fonction = FonctionAgent.objects.create(nom="Responsabilité fictive")
        conservee = FonctionAgent.objects.create(nom="Responsabilité conservée")
        profil.fonctions.add(fonction, conservee)
        self.accorder(self.cible, cat.IMPORT, cat.MODIFIER, cat.FONCTION_AJOUT)
        contenu = "matricule;nom;prenom;grade;email;fonction\n007;Martin;Iris;SAP1;007@example.test;Responsabilité conservée\n".encode()
        with self.assertRaises(PermissionDenied):
            preparer_confirmation_import(contenu=contenu, utilisateur_id=self.cible.utilisateur_id)
        self.assertTrue(profil.fonctions.filter(pk=fonction.pk).exists())

    def test_import_qualification_personnelle_demande_un_accord_supplementaire(self):
        profil = self.creer_agent("006")
        profil.grade = Grade.objects.get(code="SAP1")
        profil.save(update_fields=["grade"])
        utilisateur = profil.utilisateur
        utilisateur.first_name = "Iris"
        utilisateur.last_name = "Martin"
        utilisateur.save(update_fields=["first_name", "last_name"])
        self.accorder(profil, cat.IMPORT, cat.CONSULTER_QUALIFICATIONS, cat.QUALIFICATION_AJOUT)
        contenu = b"matricule;nom;prenom;grade;email;cod1\n006;Martin;Iris;SAP1;006@example.test;1\n"
        arguments = {"contenu": contenu, "utilisateur_id": utilisateur.pk}
        preparation = preparer_confirmation_import(**arguments)
        self.assertTrue(preparation["confirmation_personnelle"])
        with self.assertRaisesMessage(ValidationError, "propres qualifications"):
            executer_import_agents(**arguments, jeton=preparation["jeton"])
        self.assertFalse(CompetenceAgent.objects.exists())
        executer_import_agents(**arguments, jeton=preparation["jeton"], confirmation_personnelle=True)
        self.assertTrue(JournalAction.objects.filter(
            auteur=utilisateur, action="competence.attribuer", details__qualification_personnelle=True,
        ).exists())

    def test_mot_de_passe_administre_permet_email_et_conditionne_lusage_des_droits_sensibles(self):
        cible = self.cible.utilisateur
        self.client.force_login(self.admin.utilisateur)
        url = reverse("definir_mot_de_passe", args=[self.cible.pk])
        signature = self.client.get(url, secure=True).context["form"]["confirmation"].value()
        mot_de_passe = "Fictif-test-mot-de-passe!5678"
        apercu = self.client.post(url, {
            "confirmation": signature, "new_password1": mot_de_passe, "new_password2": mot_de_passe,
        }, secure=True)
        self.assertNotContains(apercu, mot_de_passe)
        cible.refresh_from_db()
        self.assertFalse(cible.has_usable_password())
        confirmation = reverse("confirmer_habilitations", args=[apercu.context["identifiant"]])
        self.assertEqual(self.client.post(confirmation, secure=True).status_code, 302)
        cible.refresh_from_db()
        self.assertTrue(cible.check_password(mot_de_passe))
        from .services.verification_email import preparer_changement_email

        self.assertTrue(SecuriteCompte.objects.get(utilisateur=cible).changement_mot_de_passe_requis)
        with self.assertRaises(PermissionDenied):
            preparer_changement_email(
                auteur_id=cible.pk, valeur="nouvelle@example.test", mot_de_passe=mot_de_passe,
            )
        self.accorder(self.cible)
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=cible).changement_mot_de_passe_requis)
        self.appliquer(self.operation_agent(administrateur_dispo=True))
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=cible).changement_mot_de_passe_requis)
        with self.assertRaises(PermissionDenied):
            exporter_agents_csv(utilisateur_id=cible.pk)
        client = Client()
        client.force_login(cible)
        changer = reverse("changer_mot_de_passe")
        self.assertRedirects(
            client.get(reverse("liste_habilitations"), secure=True), changer, fetch_redirect_response=False,
        )
        self.assertEqual(client.post(changer, {
            "old_password": mot_de_passe, "new_password1": mot_de_passe + "propre",
            "new_password2": mot_de_passe + "propre",
        }, secure=True).status_code, 302)
        etat = SecuriteCompte.objects.get(utilisateur=cible)
        self.assertFalse(etat.mot_de_passe_administre or etat.changement_mot_de_passe_requis)
        demande = preparer_changement_email(
            auteur_id=cible.pk, valeur="nouvelle@example.test", mot_de_passe=mot_de_passe + "propre",
        )
        self.assertEqual(demande.etat, "verification")
        self.assertEqual(client.get(reverse("liste_habilitations"), secure=True).status_code, 200)
        self.assertEqual(self.client.get(url, secure=True).status_code, 403)

    def test_demandes_droits_cumules_et_compte_administrateur_operationnel(self):
        self.accorder(self.cible, cat.MODIFIER, cat.DEMANDE_GRADE)
        grade = Grade.objects.create(nom="Grade demandé", code="GD")
        demande = creer_demande(
            auteur_id=self.admin.utilisateur_id, nature="grade", operation="modifier", valeur=grade.pk,
        )
        self.client.force_login(self.cible.utilisateur)
        reponse = self.client.get(reverse("demandes_a_traiter"), secure=True)
        self.assertContains(reponse, grade.nom)
        self.assertEqual(reponse.context["dispo_compteur_demandes"], 1)
        with self.assertRaisesMessage(ValidationError, "propre demande"):
            decision_unitaire(demande, self.admin.utilisateur)
        decision_unitaire(demande, self.cible.utilisateur)
        self.admin.refresh_from_db()
        self.assertEqual(self.admin.grade, grade)

    def test_groupes_reserves_proteges_dans_django_admin(self):
        self.client.force_login(self.technique)
        for groupe in (self.groupe, self.creer_profil("Fonctionnel", cat.CONSULTER).groupe):
            modifier = reverse("admin:auth_group_change", args=[groupe.pk])
            supprimer = reverse("admin:auth_group_delete", args=[groupe.pk])
            self.assertEqual(self.client.post(modifier, {"name": "Autre"}, secure=True).status_code, 403)
            self.assertEqual(self.client.post(supprimer, {"post": "yes"}, secure=True).status_code, 403)

    def test_reactivation_impose_changement_et_restauration_technique_reste_possible(self):
        from .management.commands.reparer_compte_dispo import Command
        from .models import DemandeRecuperation
        from .services.agents import modifier_statut_agent

        self.accorder(self.cible, cat.MODIFIER)
        cible = self.cible.utilisateur
        cible.set_password("Fictif-test-ancien!0345")
        cible.is_active = False
        cible.save(update_fields=["is_active", "password"])
        SecuriteCompte.objects.filter(utilisateur=cible).update(mot_de_passe_administre=True)
        arguments = {"auteur_id": self.admin.utilisateur_id, "profil_id": self.cible.pk, "actif": True}
        self.assertTrue(modifier_statut_agent(**arguments))
        self.assertTrue(SecuriteCompte.objects.get(utilisateur=cible).changement_mot_de_passe_requis)
        self.assertTrue(modifier_statut_agent(**{**arguments, "actif": False}))
        mot_de_passe = "Fictif-test-technique!3456"
        self.technique.set_password(mot_de_passe)
        self.technique.save(update_fields=["password"])
        Command().reparer(self.technique.username, cible.username, mot_de_passe, "recuperation@example.test")
        cible.refresh_from_db()
        self.assertFalse(cible.has_usable_password())
        self.assertTrue(cible.user_permissions.filter(pk=Permission.objects.get(codename="modifier_agent").pk).exists())
        self.assertTrue(modifier_statut_agent(**arguments))
        self.assertEqual(self.client.post(reverse("password_reset"), {"email": cible.email}, secure=True).status_code, 302)
        self.assertTrue(DemandeRecuperation.objects.filter(utilisateur=cible).exists())
        self.assertTrue(JournalAction.objects.filter(
            auteur=self.technique, action="compte.recuperation_technique", objet_id=cible.pk,
        ).exists())

    def test_referent_revoque_uniquement_les_sessions_dun_compte_ordinaire(self):
        self.accorder(self.cible, cat.REVOCATION)
        client_cible = Client()
        client_cible.force_login(self.autre.utilisateur)
        self.client.force_login(self.cible.utilisateur)
        route = reverse("securite_agent", args=[self.autre.pk, "sessions"])
        apercu = self.client.post(route, secure=True)
        self.assertContains(apercu, "Révoquées")
        self.assertEqual(client_cible.get(reverse("mon_profil"), secure=True).status_code, 200)
        url = reverse("confirmer_habilitations", args=[apercu.context["identifiant"]])
        self.assertEqual(self.client.post(url, secure=True).status_code, 302)
        self.assertEqual(client_cible.get(reverse("mon_profil"), secure=True).status_code, 302)
        self.assertEqual(self.client.post(
            reverse("securite_agent", args=[self.admin.pk, "sessions"]), secure=True,
        ).status_code, 403)

    def test_changement_personnel_avant_attribution_leve_le_marqueur(self):
        cible = self.cible.utilisateur
        ancien = "Fictif-test-administre!4567"
        nouveau = "Fictif-test-personnel!5678"
        cible.set_password(ancien)
        cible.save(update_fields=["password"])
        SecuriteCompte.objects.create(utilisateur=cible, mot_de_passe_administre=True)
        self.client.force_login(cible)
        self.assertEqual(self.client.post(reverse("changer_mot_de_passe"), {
            "old_password": ancien, "new_password1": nouveau, "new_password2": nouveau,
        }, secure=True).status_code, 302)
        self.accorder(self.cible, cat.EXPORT)
        etat = SecuriteCompte.objects.get(utilisateur=cible)
        self.assertFalse(etat.mot_de_passe_administre or etat.changement_mot_de_passe_requis)
