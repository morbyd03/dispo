from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import ValidationError
from django.db import connection
from django.test import Client, TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from . import catalogue_habilitations as cat
from .models import (
    Competence, CompetenceAgent, DemandeProfil, FonctionAgent, Grade, JournalAction, ProfilAgent, ProfilHabilitation,
)
from .services.demandes_profil import (
    charger_situations_demandes, contexte_decision, creer_demande_groupee, decider_demande,
    demandes_avec_elements, droits_demandes,
)


def decision_unitaire(demande, auteur, *, decision="accepte", motif="", confirmer_personnel=False):
    demande = demandes_avec_elements(DemandeProfil.objects).get(pk=demande.pk)
    revision = (contexte_decision(demande, droits_demandes(auteur), charger_situations_demandes([demande]))
                if demande.etat == DemandeProfil.Etat.ATTENTE else "")
    return decider_demande(
        auteur_id=auteur.pk, identifiant=demande.pk,
        decisions={element.pk: (decision, motif) for element in demande.elements.all()},
        revision=revision, confirmer_personnel=confirmer_personnel,
    )


class DemandesGroupeesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        comptes = get_user_model().objects
        cls.admin = comptes.create_superuser("gestion-fictive", "gestion@example.test", "mon-secret-fictif")
        cls.agent = comptes.create_user("00051", "agent@example.test", "mon-secret-fictif")
        cls.profil = ProfilAgent.objects.create(utilisateur=cls.agent)
        cls.fonction_a = FonctionAgent.objects.create(nom="Responsable fictif")
        cls.fonction_b = FonctionAgent.objects.create(nom="Appui fictif")
        cls.grade_a = Grade.objects.create(nom="Grade fictif un", code="G1")
        cls.grade_b = Grade.objects.create(nom="Grade fictif deux", code="G2")
        cls.qual_a = Competence.objects.create(nom="Qualification fictive un", code="q1")
        cls.qual_b = Competence.objects.create(nom="Qualification fictive deux", code="q2")

    def permission(self, utilisateur, *cles):
        utilisateur.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="planning", codename__in=[cle.split(".")[1] for cle in cles],
        ))

    def creer(self, nature="fonction", propositions=None):
        return creer_demande_groupee(
            auteur_id=self.agent.pk, nature=nature,
            propositions=propositions if propositions is not None else [
                {"operation": "attribuer", "valeur": self.fonction_a.pk},
                {"operation": "attribuer", "valeur": self.fonction_b.pk},
            ],
            commentaire="Dépôt fictif",
        )

    def get(self, url, data=None):
        return self.client.get(url, data, secure=True)

    def post(self, url, data=None):
        return self.client.post(url, data, secure=True)

    def route(self, demande):
        return reverse("traiter_demande_profil", args=[demande.pk])

    def preparation(self, demande, *, choix="accepte", preuve=None, **champs):
        url = self.route(demande)
        if preuve is None:
            carte = self.get(url).context["demandes"][0]
            preuve = carte.preuve
        donnees = {
            "action": "preparer", "preuve": preuve,
            **{f"decision_{e.pk}": choix for e in demande.elements.all()},
            **champs,
        }
        return self.post(url, donnees)

    def confirmer(self, demande, apercu, **champs):
        return self.post(self.route(demande), {
            "action": "confirmer", "confirmation": "oui", "preuve": apercu.context["preuve"], **champs,
        })

    def test_creation_limitee_et_parcours_email_separe(self):
        self.client.force_login(self.agent)
        for nature in ("nom", "prenom", "matricule", "email"):
            with self.subTest(nature=nature):
                route = reverse("demander_profil", args=[nature])
                self.assertEqual(self.get(route).status_code, 404)
                self.assertEqual(self.post(route, {"valeur": "Fictif"}).status_code, 404)
        self.assertContains(self.get(reverse("changer_email_profil")), "Mot de passe actuel")
        self.assertFalse(DemandeProfil.objects.exists())

    def test_depot_mixte_reservation_et_annulation_entiere(self):
        self.client.force_login(self.agent)
        self.profil.fonctions.add(self.fonction_b)
        route = reverse("demander_profil", args=["fonction"])
        donnees = {
            f"operation_{self.fonction_a.pk}": "attribuer", f"operation_{self.fonction_b.pk}": "retirer",
            "commentaire": "Changement fictif",
        }
        self.assertEqual(self.post(route, donnees).status_code, 302)
        demande = DemandeProfil.objects.get()
        self.assertEqual(demande.elements.count(), 2)
        self.assertEqual(set(demande.elements.values_list("operation", flat=True)), {"attribuer", "retirer"})
        self.assertContains(self.get(route), "cet élément est déjà en attente.", count=2)
        self.assertContains(self.post(route, donnees), "en double ou indisponible")
        self.assertEqual(DemandeProfil.objects.count(), 1)
        annuler = reverse("annuler_demande_profil", args=[demande.pk])
        self.post(annuler)
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "attente")
        self.post(annuler, {"confirmation": "oui"})
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "annulee")
        self.assertFalse(demande.elements.filter(reserve_pour__isnull=False).exists())
        self.assertEqual(self.post(route, donnees).status_code, 302)
        self.assertEqual(list(self.profil.fonctions.all()), [self.fonction_b])

    def test_decision_partielle_avec_correction_et_rejeu(self):
        demande = self.creer()
        premier, second = list(demande.elements.all())
        self.client.force_login(self.admin)
        incomplet = self.preparation(demande, **{f"decision_{second.pk}": "refuse"})
        self.assertContains(incomplet, "Indiquez le motif du refus.")
        apercu = self.preparation(demande, **{
            f"decision_{second.pk}": "refuse", f"motif_{second.pk}": "Motif fictif",
        })
        self.assertTemplateUsed(apercu, "planning/confirmation_demande.html")
        self.assertFalse(self.profil.fonctions.exists())
        self.assertFalse(demande.elements.exclude(decision="").exists())
        correction = self.confirmer(demande, apercu, action="corriger")
        self.assertContains(correction, "Motif fictif")
        self.assertEqual(self.confirmer(demande, apercu).status_code, 302)
        demande.refresh_from_db()
        premier.refresh_from_db()
        second.refresh_from_db()
        self.assertEqual(demande.etat, "partielle")
        self.assertTrue(premier.bilan["applique"])
        self.assertFalse(second.bilan["applique"])
        self.assertEqual(second.motif, "Motif fictif")
        self.assertEqual(list(self.profil.fonctions.all()), [self.fonction_a])
        metier = JournalAction.objects.get(action="fonction.attribuer")
        self.assertEqual(metier.details["element_demande_id"], premier.pk)
        decision = JournalAction.objects.get(action="demande_profil.partielle")
        self.assertEqual([ligne["id"] for ligne in decision.details["elements"]], [premier.pk, second.pk])
        self.assertEqual(self.confirmer(demande, apercu).status_code, 409)
        self.assertEqual(JournalAction.objects.filter(action="fonction.attribuer").count(), 1)
        historique = self.get(reverse("demandes_a_traiter"), {"etat": "partielle", "agent": self.fonction_a.nom})
        self.assertContains(historique, "Partiellement acceptée")
        self.assertContains(historique, "Motif fictif")

    def test_element_deja_satisfait_et_aucune_attribution_de_profil(self):
        groupe = Group.objects.create(name="Profil fictif proposé")
        self.fonction_b.profil_habilitation = ProfilHabilitation.objects.create(groupe=groupe, nom=groupe.name)
        self.fonction_b.save(update_fields=["profil_habilitation"])
        demande = self.creer()
        self.profil.fonctions.add(self.fonction_a)
        self.client.force_login(self.admin)
        self.assertContains(self.get(self.route(demande)), "déjà officielle")
        apercu = self.preparation(demande)
        self.assertEqual(self.confirmer(demande, apercu).status_code, 302)
        bilan = demande.elements.order_by("pk").first().bilan
        self.assertTrue(bilan["deja_satisfait"])
        self.assertFalse(bilan["applique"])
        self.assertEqual(JournalAction.objects.filter(action="fonction.attribuer").count(), 1)
        self.assertFalse(self.agent.groups.exists())

    def test_aba_grade_avant_et_apres_apercu(self):
        demande = self.creer("grade", [{"operation": "modifier", "valeur": self.grade_b.pk}])
        self.client.force_login(self.admin)
        initial = self.get(self.route(demande)).context["demandes"][0].preuve

        def modifier_et_retablir():
            ProfilAgent.objects.filter(pk=self.profil.pk).update(grade=self.grade_a)
            ProfilAgent.objects.filter(pk=self.profil.pk).update(grade=None)

        modifier_et_retablir()
        self.assertContains(self.preparation(demande, preuve=initial), "nouvel aperçu", status_code=409)
        apercu = self.preparation(demande)
        modifier_et_retablir()
        self.assertContains(self.confirmer(demande, apercu), "nouvel aperçu", status_code=409)
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "attente")
        self.assertEqual(self.confirmer(demande, self.preparation(demande)).status_code, 302)

    def test_aba_qualification_recree_et_fonction_retiree(self):
        attribution = CompetenceAgent.objects.create(profil=self.profil, competence=self.qual_a)
        cle_attribution = attribution.pk
        qual = self.creer("qualification", [{"operation": "retirer", "valeur": self.qual_a.pk}])
        fonction = self.creer()
        self.client.force_login(self.admin)
        apercu_qual = self.preparation(qual)
        apercu_fonction = self.preparation(fonction)
        attribution.delete()
        CompetenceAgent.objects.create(pk=cle_attribution, profil=self.profil, competence=self.qual_a)
        self.profil.fonctions.add(self.fonction_a)
        self.profil.fonctions.remove(self.fonction_a)
        for demande, apercu in ((qual, apercu_qual), (fonction, apercu_fonction)):
            self.assertContains(self.confirmer(demande, apercu), "nouvel aperçu", status_code=409)
            demande.refresh_from_db()
            self.assertEqual(demande.etat, "attente")

    def test_echec_sur_second_element_annule_donnees_et_journal(self):
        from .services.demandes_profil import appliquer_proposition

        demande = self.creer()
        self.client.force_login(self.admin)
        apercu = self.preparation(demande)
        premier = demande.elements.first().pk

        def echec_apres_ecriture(auteur, element, *args, **kwargs):
            if element.pk != premier:
                raise RuntimeError("Échec du second élément")
            return appliquer_proposition(auteur, element, *args, **kwargs)

        with patch("planning.services.demandes_profil.appliquer_proposition", side_effect=echec_apres_ecriture):
            with self.assertRaisesMessage(RuntimeError, "Échec du second élément"):
                self.confirmer(demande, apercu)
        self.assertFalse(self.profil.fonctions.exists())
        self.assertFalse(JournalAction.objects.filter(action="fonction.attribuer").exists())
        self.assertFalse(demande.elements.exclude(decision="").exists())
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "attente")

    def test_perte_droit_et_csrf(self):
        demande = self.creer()
        delegue = get_user_model().objects.create_user("00072")
        self.permission(delegue, cat.CONSULTER, cat.DEMANDE_FONCTION, cat.FONCTION_AJOUT)
        self.client.force_login(delegue)
        apercu = self.preparation(demande)
        self.assertTemplateUsed(apercu, "planning/confirmation_demande.html")
        permission = Permission.objects.get(content_type__app_label="planning", codename="attribuer_fonction")
        delegue.user_permissions.remove(permission)
        self.assertEqual(self.confirmer(demande, apercu).status_code, 403)
        self.assertFalse(self.profil.fonctions.exists())
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        self.assertEqual(client.post(self.route(demande), {"action": "preparer"}, secure=True).status_code, 403)

    def test_delegation_heritee_ne_revele_pas_un_lot_hors_perimetre(self):
        self.profil.fonctions.add(self.fonction_b)
        demande = self.creer(propositions=[
            {"operation": "attribuer", "valeur": self.fonction_a.pk},
            {"operation": "retirer", "valeur": self.fonction_b.pk},
        ])
        delegue = get_user_model().objects.create_user("00072")
        groupe = Group.objects.create(name="Délégation fictive")
        ProfilHabilitation.objects.create(groupe=groupe, nom=groupe.name)
        groupe.permissions.add(*Permission.objects.filter(
            content_type__app_label="planning",
            codename__in=("consulter_agents", "traiter_demande_fonction", "attribuer_fonction"),
        ))
        delegue.groups.add(groupe)
        self.client.force_login(delegue)
        self.assertEqual(self.get(self.route(demande)).status_code, 404)
        liste = self.get(reverse("demandes_a_traiter"))
        self.assertEqual(liste.context["dispo_compteur_demandes"], 0)
        self.assertEqual(liste.context["nombre_elements_attente"], 0)
        self.permission(delegue, cat.FONCTION_RETRAIT)
        self.assertEqual(self.get(self.route(demande)).context["dispo_compteur_demandes"], 1)

    def test_archivage_apres_apercu_exige_une_nouvelle_decision(self):
        demande = self.creer()
        premier, second = list(demande.elements.all())
        self.client.force_login(self.admin)
        apercu = self.preparation(demande)
        FonctionAgent.objects.filter(pk=self.fonction_a.pk).update(active=False)
        self.assertContains(self.confirmer(demande, apercu), "nouvel aperçu", status_code=409)
        self.assertContains(self.get(self.route(demande)), "La référence est archivée.")
        apercu = self.preparation(demande, **{
            f"decision_{premier.pk}": "refuse", f"motif_{premier.pk}": "Référence archivée",
        })
        self.assertEqual(self.confirmer(demande, apercu).status_code, 302)
        premier.refresh_from_db()
        second.refresh_from_db()
        self.assertFalse(premier.bilan["applique"])
        self.assertTrue(second.bilan["applique"])

    def test_decisions_forgees_et_apercu_expire_ou_transfere(self):
        demande = self.creer()
        premier, second = list(demande.elements.all())
        self.client.force_login(self.admin)
        initial = self.get(self.route(demande)).context["demandes"][0].preuve
        base = {"action": "preparer", "preuve": initial, f"decision_{premier.pk}": "accepte"}
        self.assertContains(self.post(self.route(demande), base), "Ce champ est obligatoire.")
        incomplet = {**base, f"decision_{second.pk}": "accepte"}
        for falsification in ({f"decision_{second.pk}": ["accepte", "accepte"]}, {"decision_99999": "accepte"}):
            self.assertContains(self.post(self.route(demande), {**incomplet, **falsification}), "étrangère")
        apercu = self.preparation(demande)
        autre_session = Client()
        autre_session.force_login(self.admin)
        self.assertEqual(autre_session.post(self.route(demande), {
            "action": "confirmer", "confirmation": "oui", "preuve": apercu.context["preuve"],
        }, secure=True).status_code, 409)
        self.assertEqual(self.confirmer(demande, apercu, confirmation="").status_code, 409)
        with patch("django.core.signing.time.time", return_value=(timezone.now() + timedelta(hours=1)).timestamp()):
            self.assertEqual(self.confirmer(demande, apercu).status_code, 409)
        self.assertFalse(self.profil.fonctions.exists())

    def test_dates_operations_mixtes_et_doublons(self):
        affectation = CompetenceAgent.objects.create(profil=self.profil, competence=self.qual_a)
        items = [
            {"operation": "modifier", "valeur": self.qual_a.pk, "debut": "2026-03-08", "fin": "2027-01-19"},
            {"operation": "attribuer", "valeur": self.qual_b.pk, "debut": "2026-05-01"},
        ]
        with self.assertRaisesMessage(ValidationError, "plusieurs fois"):
            self.creer("qualification", [items[0], items[0]])
        with self.assertRaisesMessage(ValidationError, "précède la validation"):
            self.creer("qualification", [items[0], {**items[1], "fin": "2026-04-30"}])
        self.assertFalse(DemandeProfil.objects.exists())
        demande = self.creer("qualification", items)
        with self.assertRaisesMessage(ValidationError, "déjà ouverte"):
            self.creer("qualification", [items[0]])
        self.client.force_login(self.admin)
        self.assertEqual(self.confirmer(demande, self.preparation(demande)).status_code, 302)
        affectation.refresh_from_db()
        self.assertEqual(affectation.date_expiration.isoformat(), "2027-01-19")
        self.assertEqual(self.profil.attributions_competences.get(competence=self.qual_b).date_validation.isoformat(),
                         "2026-05-01")

    def test_requetes_stables_cartes_elements_et_recherche(self):
        self.creer()
        self.client.force_login(self.admin)
        url = reverse("demandes_a_traiter")
        with CaptureQueriesContext(connection) as petit:
            page = self.get(url, {"agent": "fictif"})
        self.assertContains(page, "1 demande(s) · 2 élément(s)")
        fonctions = [FonctionAgent.objects.create(nom=f"Appui fictif {i}") for i in range(12)]
        for fonction in fonctions[:8]:
            self.creer(propositions=[
                {"operation": "attribuer", "valeur": fonction.pk},
            ])
        self.creer(propositions=[{"operation": "attribuer", "valeur": f.pk} for f in fonctions[8:]])
        with CaptureQueriesContext(connection) as grand:
            page = self.get(url, {"agent": "fictif"})
        self.assertContains(page, "10 demande(s) · 14 élément(s)")
        self.assertEqual(len(petit), len(grand))
