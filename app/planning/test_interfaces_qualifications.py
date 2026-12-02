from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone

from .models import (
    Grade,
    ProfilAgent,
    Competence,
    CompetenceAgent,
    JournalAction,
)
from .qualifications import possede_competence
from .services.competences import empreinte_qualifications


class InterfacesQualificationsTests(TestCase):

    def setUp(self):
        User = get_user_model()

        self.admin = User.objects.create_user(
            username="admin",
            is_superuser=True,
            is_staff=True,
        )

        self.agent = User.objects.create_user(
            username="00123",
            first_name="Jean",
            last_name="Dupont",
        )

        self.validateur = User.objects.create_user(
            username="validateur",
        )

        self.profil = ProfilAgent.objects.create(
            utilisateur=self.agent,
            grade=Grade.objects.get(code="SAP1"),
        )

        self.competence = Competence.objects.get(
            code="cod1",
        )

        self.pk = self.competence.pk

        self.url = reverse(
            "qualifications_agent",
            args=[self.profil.pk],
        )

        self.client.force_login(self.admin)

    def autoriser(self, codename):
        self.validateur.user_permissions.add(
            Permission.objects.get(codename="consulter_qualifications_agents"),
            Permission.objects.get(
                content_type__app_label="planning",
                codename=codename,
            )
        )

    def attribuer(self):
        return CompetenceAgent.objects.create(
            profil=self.profil,
            competence=self.competence,
            valide_par=self.admin,
            date_validation=date(2027, 1, 1),
            date_expiration=date(2027, 12, 31),
        )

    def soumettre(self, donnees=None, empreinte=None, confirmer=True):
        contenu = {
            "empreinte": (
                empreinte
                if empreinte is not None
                else empreinte_qualifications(self.profil)
            ),
        }

        contenu.update(donnees or {})

        apercu = self.client.post(self.url, contenu, secure=True)
        if confirmer and apercu.status_code == 200 and apercu.context["apercu"]:
            return self.confirmer(apercu, personnelle=True)
        return apercu

    def confirmer(self, apercu, *, personnelle=False, retraits=True):
        return self.client.post(self.url, {
            "mode": "confirmer", "confirmation": "oui",
            "confirmation_retraits": "oui" if retraits else "",
            "confirmation_personnelle": "oui" if personnelle else "",
            "confirmation_lot": apercu.context["apercu"]["preuve"],
        }, secure=True)

    def test_affichage(self):
        reponse = self.client.get(
            self.url,
            secure=True,
        )

        self.assertEqual(reponse.status_code, 200)
        self.assertContains(reponse, "Jean Dupont")
        self.assertContains(reponse, self.competence.nom)
        self.assertContains(
            reponse,
            empreinte_qualifications(self.profil),
        )

    def test_lien_depuis_liste_agents(self):
        reponse = self.client.get(
            reverse("liste_agents"),
            secure=True,
        )

        fiche = reverse("modifier_agent", args=[self.profil.pk])
        self.assertContains(reponse, fiche)
        self.assertContains(self.client.get(fiche, secure=True), self.url + "#qualifications")

    def test_gestion_directe_et_lecture_seule_des_qualifications(self):
        attribuee = self.attribuer()
        attribuee.date_validation = None
        attribuee.date_expiration = timezone.localdate() + timedelta(days=2)
        attribuee.save(update_fields=["date_validation", "date_expiration"])
        nouvelle = Competence.objects.create(nom="Qualification non détenue fictive", code="nouvelle-fictive")
        archivee = Competence.objects.create(nom="Qualification archivée non détenue", code="inactive-fictive", active=False)
        fiche = reverse("modifier_agent", args=[self.profil.pk])
        self.autoriser("add_competenceagent")
        self.client.force_login(self.validateur)
        page = self.client.get(fiche, secure=True)
        self.assertNotContains(page, "Gérer les qualifications")
        self.assertContains(page, f'name="competence_{nouvelle.pk}"')
        self.assertNotContains(page, f'name="competence_{self.pk}"')
        self.assertNotContains(page, archivee.nom)
        self.assertContains(page, "Expire bientôt")
        self.assertContains(page, "Non attribuée")
        apercu = self.soumettre({f"competence_{nouvelle.pk}": "on"},
                               empreinte=page.context["empreinte_qualifications"], confirmer=False)
        self.assertContains(apercu, "Confirmer les modifications")
        self.assertFalse(possede_competence(self.profil, nouvelle.code))
        self.assertEqual(self.confirmer(apercu).status_code, 302)
        self.assertTrue(possede_competence(self.profil, nouvelle.code))
        attribuee.refresh_from_db()
        self.assertEqual(attribuee.date_expiration, timezone.localdate() + timedelta(days=2))

        self.client.force_login(self.agent)
        page = self.client.get(reverse("mon_profil"), secure=True)
        self.assertContains(page, nouvelle.nom)
        self.assertNotContains(page, 'data-qualifications-fiche')
        self.assertNotContains(page, "Non attribuée")
        self.assertNotContains(page, archivee.nom)

    def test_attribution(self):
        reponse = self.soumettre({
            f"competence_{self.pk}": "on",
            f"date_validation_{self.pk}": "2027-01-01",
        })

        self.assertEqual(reponse.status_code, 302)

        attribution = CompetenceAgent.objects.get(
            profil=self.profil,
            competence=self.competence,
        )

        self.assertEqual(attribution.valide_par, self.admin)
        self.assertEqual(
            attribution.date_validation,
            date(2027, 1, 1),
        )

        self.assertTrue(
            JournalAction.objects.filter(
                action="competence.attribuer",
            ).exists()
        )

    def test_modification_dates(self):
        attribution = self.attribuer()

        reponse = self.soumettre({
            f"competence_{self.pk}": "on",
            f"date_expiration_{self.pk}": "2028-12-31",
        })

        self.assertEqual(reponse.status_code, 302)

        attribution.refresh_from_db()

        self.assertEqual(attribution.date_validation, date(2027, 1, 1))
        self.assertEqual(
            attribution.date_expiration,
            date(2028, 12, 31),
        )

    def test_retrait(self):
        attribution = self.attribuer()

        apercu = self.soumettre(confirmer=False)
        self.assertContains(apercu, "Je confirme les retraits présentés")
        self.assertEqual(self.confirmer(apercu, retraits=False).status_code, 302)
        self.assertTrue(CompetenceAgent.objects.filter(pk=attribution.pk).exists())
        reponse = self.confirmer(apercu)

        self.assertEqual(reponse.status_code, 302)

        self.assertFalse(
            CompetenceAgent.objects.filter(
                pk=attribution.pk,
            ).exists()
        )

        self.assertTrue(
            JournalAction.objects.filter(
                action="competence.retirer",
            ).exists()
        )

    def test_dates_invalides(self):
        reponse = self.soumettre({
            f"competence_{self.pk}": "on",
            f"date_validation_{self.pk}": "2027-12-31",
            f"date_expiration_{self.pk}": "2027-01-01",
        })

        self.assertEqual(reponse.status_code, 200)
        self.assertTrue(reponse.context["formulaire"].errors)
        self.assertFalse(CompetenceAgent.objects.exists())

    def test_competence_inactive_preservee(self):
        attribution = self.attribuer()

        self.competence.active = False
        self.competence.save(update_fields=["active"])

        reponse = self.soumettre()

        self.assertEqual(reponse.status_code, 302)

        self.assertTrue(
            CompetenceAgent.objects.filter(
                pk=attribution.pk,
            ).exists()
        )

    def test_agent_ordinaire_refuse(self):
        self.client.force_login(self.agent)

        self.assertEqual(
            self.client.get(
                self.url, secure=True
            ).status_code,
            403,
        )

        self.assertEqual(
            self.soumettre().status_code,
            403,
        )

    def test_validateur_delegue_autorise(self):
        self.autoriser("add_competenceagent")
        self.client.force_login(self.validateur)

        reponse = self.soumettre({
            f"competence_{self.pk}": "on",
        })

        self.assertEqual(reponse.status_code, 302)

        attribution = CompetenceAgent.objects.get(
            profil=self.profil,
        )

        self.assertEqual(
            attribution.valide_par,
            self.validateur,
        )

    def test_retrait_non_autorise(self):
        attribution = self.attribuer()

        self.autoriser("add_competenceagent")
        self.client.force_login(self.validateur)

        reponse = self.soumettre()

        self.assertEqual(reponse.status_code, 302)

        self.assertTrue(
            CompetenceAgent.objects.filter(
                pk=attribution.pk,
            ).exists()
        )

    def test_auto_attribution_exige_confirmation_personnelle(self):
        self.agent.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="planning", codename__in=["consulter_qualifications_agents", "add_competenceagent"],
        ))
        self.client.force_login(self.agent)
        donnees = {f"competence_{self.pk}": "on"}
        apercu = self.soumettre(donnees, confirmer=False)
        self.assertContains(apercu, "Je confirme les modifications de mes propres qualifications")
        self.assertEqual(self.confirmer(apercu).status_code, 302)
        self.assertFalse(CompetenceAgent.objects.exists())
        self.assertEqual(self.confirmer(apercu, personnelle=True).status_code, 302)
        self.assertTrue(CompetenceAgent.objects.filter(profil=self.profil, valide_par=self.agent).exists())

    def test_formulaire_obsolete_refuse(self):
        empreinte = empreinte_qualifications(self.profil)

        attribution = self.attribuer()

        reponse = self.soumettre(
            empreinte=empreinte,
        )

        self.assertEqual(reponse.status_code, 200)
        self.assertTrue(reponse.context["formulaire"].errors)

        self.assertTrue(
            CompetenceAgent.objects.filter(
                pk=attribution.pk,
            ).exists()
        )

    def test_empreinte_absente_refusee(self):
        reponse = self.client.post(
            self.url,
            {f"competence_{self.pk}": "on"},
            secure=True,
        )

        self.assertEqual(reponse.status_code, 200)
        self.assertTrue(reponse.context["formulaire"].errors)
        self.assertFalse(CompetenceAgent.objects.exists())

    def test_protection_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)

        reponse = client.post(
            self.url,
            {
                "empreinte": empreinte_qualifications(
                    self.profil
                ),
                f"competence_{self.pk}": "on",
            },
            secure=True,
        )

        self.assertEqual(reponse.status_code, 403)
        self.assertFalse(CompetenceAgent.objects.exists())

    def test_liste_accessible_au_validateur_delegue(self):
        self.autoriser("add_competenceagent")
        self.client.force_login(self.validateur)

        reponse = self.client.get(
            reverse("liste_agents"),
            secure=True,
        )

        self.assertEqual(reponse.status_code, 200)
        fiche = reverse("modifier_agent", args=[self.profil.pk])
        self.assertContains(reponse, fiche)
        self.assertContains(self.client.get(fiche, secure=True), self.url + "#qualifications")
        self.assertContains(reponse, "Annuaire")
        self.assertFalse(reponse.context["acces_administratif"])

    def test_validateur_sans_operations_administratives(self):
        self.autoriser("change_competenceagent")
        self.client.force_login(self.validateur)
        fiche = reverse("modifier_agent", args=[self.profil.pk])
        reponse = self.client.get(fiche, secure=True)
        self.assertEqual(reponse.status_code, 200)
        self.assertNotContains(reponse, 'id="compte-securite"')
        self.assertNotContains(reponse, "Modifier l’identité administrative")

    def test_validateur_sans_lien_creation(self):
        self.autoriser("add_competenceagent")
        self.client.force_login(self.validateur)

        reponse = self.client.get(
            reverse("liste_agents"),
            secure=True,
        )

        self.assertNotContains(
            reponse,
            reverse("ajouter_agent"),
        )

    def test_validateur_ne_peut_pas_modifier_profil(self):
        self.autoriser("change_competenceagent")
        self.client.force_login(self.validateur)

        url = reverse(
            "modifier_agent",
            args=[self.profil.pk],
        )

        self.assertEqual(self.client.get(url, secure=True).status_code, 200)

        self.assertEqual(
            self.client.post(url, {}, secure=True).status_code,
            403,
        )

    def test_validateur_ne_peut_pas_creer_agent(self):
        self.autoriser("add_competenceagent")
        self.client.force_login(self.validateur)

        url = reverse("ajouter_agent")

        self.assertEqual(
            self.client.get(url, secure=True).status_code,
            403,
        )

        self.assertEqual(
            self.client.post(url, {}, secure=True).status_code,
            403,
        )

    def test_validateur_ne_peut_pas_reinitialiser_compte(self):
        self.autoriser("change_competenceagent")
        self.client.force_login(self.validateur)

        reponse = self.client.post(
            reverse(
                "reinitialiser_agent",
                args=[self.profil.pk],
            ),
            secure=True,
        )

        self.assertEqual(reponse.status_code, 403)

    def test_agent_ordinaire_acces_liste(self):
        self.client.force_login(self.agent)

        reponse = self.client.get(
            reverse("liste_agents"),
            secure=True,
        )

        self.assertEqual(reponse.status_code, 200)
