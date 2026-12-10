from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, UTC
from threading import Barrier
from unittest import skipUnless
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, OperationalError, connection, connections, transaction
from django.test import TestCase, TransactionTestCase

from . import catalogue_habilitations as cat
from .models import (
    Disponibilite, EpoqueDisponibilites, JournalAction, ProfilAgent, ProfilHabilitation, RecuDisponibilite, StatutDisponibilite,
)
from .services import ecritures_disponibilites as service
from .services.agents import modifier_statut_agent
from .services.statuts_disponibilite import appliquer_operation_statut
from .test_calcul_disponibilites import utc


REFERENCE = utc("2027-01-03T11:00")


def creer_profil(nom):
    return ProfilAgent.objects.create(utilisateur=get_user_model().objects.create_user(nom))


def donner(profil, droit):
    profil.utilisateur.user_permissions.add(Permission.objects.get(
        content_type__app_label="planning", codename=droit.split(".")[1],
    ))


def declarer(debut="08:00", fin="10:00", jour="2027-01-04", *, statut_id):
    return {"type": "declarer", "debut": [jour, debut], "fin": [jour, fin], "statut": statut_id}


class EcrituresDisponibilitesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.profil = creer_profil("auteur-b2")
        cls.autre = creer_profil("autre-b2")
        cls.statut = StatutDisponibilite.objects.get(code="A1")

    def setUp(self):
        horloge = patch("django.utils.timezone.now", return_value=REFERENCE)
        self.horloge = horloge.start()
        self.addCleanup(horloge.stop)

    def preparer(self, commande=None, *, auteur=None, profil=None):
        return service.preparer_disponibilites(
            auteur_id=(auteur or self.profil).utilisateur_id, profil_id=(profil or self.profil).pk,
            commande=commande or declarer(statut_id=self.statut.pk),
        )

    def confirmer(self, apercu, auteur=None):
        return service.confirmer_disponibilites(
            auteur_id=(auteur or self.profil).utilisateur_id, preuve=apercu.preuve,
        )

    def creer(self, debut, fin, *, profil=None, statut=None):
        return Disponibilite.objects.create(
            profil=profil or self.profil, debut=utc(debut), fin=utc(fin), statut=statut or self.statut,
        )

    def test_sql_insertion_groupee_et_mise_a_jour(self):
        premiere = self.creer("2027-01-04T07:00", "2027-01-04T09:00")
        seconde = self.creer("2027-01-04T09:00", "2027-01-04T10:00")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Disponibilite.objects.bulk_create([
                Disponibilite(profil=self.profil, statut=self.statut,
                              debut=utc("2027-01-04T08:30"), fin=utc("2027-01-04T09:30")),
            ])
        with self.assertRaises(IntegrityError), transaction.atomic():
            Disponibilite.objects.filter(pk=seconde.pk).update(debut=utc("2027-01-04T08:00"))
        with self.assertRaises(IntegrityError), transaction.atomic():
            Disponibilite.objects.filter(pk=premiere.pk).update(fin=utc("2027-01-04T09:01"))
        self.assertEqual(Disponibilite.objects.count(), 2)

    def test_rejeu_apres_expiration_et_refus_autre_auteur_ou_contenu(self):
        apercu = self.preparer()
        resultat = self.confirmer(apercu)
        with patch("django.core.signing.time.time", return_value=9999999999):
            self.assertEqual(self.confirmer(apercu), resultat)
        self.assertEqual(Disponibilite.objects.count(), 1)
        self.assertEqual(RecuDisponibilite.objects.count(), 1)
        self.assertEqual(JournalAction.objects.filter(action="disponibilite.declarer").count(), 1)
        with self.assertRaises(PermissionDenied):
            self.confirmer(apercu, self.autre)
        donnees = signing.loads(apercu.preuve, salt=service.SEL)
        donnees["commande"]["debut"][1] = "07:00"
        preuve = signing.dumps(donnees, salt=service.SEL)
        with self.assertRaises(PermissionDenied):
            service.confirmer_disponibilites(auteur_id=self.profil.utilisateur_id, preuve=preuve)

    def test_sans_effet_recu_sans_journal_et_avec_pk_intact(self):
        self.creer("2027-01-04T07:30", "2027-01-04T09:00")
        apercu = self.preparer()
        self.confirmer(apercu)
        nouveau = self.confirmer(self.preparer())
        self.assertTrue(nouveau["sans_effet"])
        self.assertEqual(RecuDisponibilite.objects.count(), 2)
        self.assertEqual(JournalAction.objects.filter(action="disponibilite.declarer").count(), 1)

    def test_transaction_annulee_si_journal_ou_recu_en_echec(self):
        for point in ("journaliser", "RecuDisponibilite.objects.create"):
            apercu = self.preparer()
            chemin = "planning.services.ecritures_disponibilites." + point
            with self.subTest(point=point), patch(chemin, side_effect=RuntimeError("incident")):
                with self.assertRaises(RuntimeError):
                    self.confirmer(apercu)
                self.assertFalse(Disponibilite.objects.exists())
                self.assertFalse(RecuDisponibilite.objects.exists())
                self.assertFalse(JournalAction.objects.filter(action="disponibilite.declarer").exists())

    def test_conflit_aba_sur_etat_retabli(self):
        ancien = self.preparer()
        self.confirmer(self.preparer())
        pk = Disponibilite.objects.get().pk
        self.confirmer(self.preparer({"type": "supprimer", "pk": pk, "jour": "2027-01-04"}))
        conflit = self.confirmer(ancien)
        self.assertIsInstance(conflit, service.ConflitDisponibilites)
        self.assertFalse(Disponibilite.objects.exists())
        self.assertTrue(self.confirmer(conflit.apercu)["creations"])

    def test_modifications_disjointes_sur_la_meme_ligne_apres_scission(self):
        ligne = self.creer("2027-01-04T07:00", "2027-01-06T09:00")
        premier = self.preparer({"type": "supprimer", "pk": ligne.pk, "jour": "2027-01-05"})
        second = self.preparer({"type": "supprimer", "pk": ligne.pk, "jour": "2027-01-06"})
        self.confirmer(premier)
        self.assertFalse(self.confirmer(second)["sans_effet"])
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, utc("2027-01-04T23:00"))

    def test_frontiere_seule_pertinente_et_portee_du_journal(self):
        self.creer("2027-01-04T07:00", "2027-01-04T13:00")
        ancien = self.preparer()
        self.confirmer(self.preparer(declarer("08:30", "09:30", statut_id=self.statut.pk)))
        self.assertIsInstance(self.confirmer(ancien), service.ConflitDisponibilites)
        details = JournalAction.objects.get(action="disponibilite.declarer").details
        self.assertEqual(details["plages"], [])
        self.assertTrue(details["bornes"])

    def test_copie_source_vide_changee_depuis_apercu(self):
        commande = {"type": "copier", "sources": ["2027-01-04"], "ancres": ["2027-01-05"]}
        ancien = self.preparer(commande)
        self.confirmer(self.preparer())
        self.assertIsInstance(self.confirmer(ancien), service.ConflitDisponibilites)
        self.assertEqual(Disponibilite.objects.count(), 1)

    def test_horloge_recalcule_protection_sans_conflit(self):
        premiere = self.creer("2027-01-03T09:00", "2027-01-03T15:00")
        apercu = self.preparer({"type": "supprimer", "pk": premiere.pk, "jour": "2027-01-03"})
        self.horloge.return_value = REFERENCE + timedelta(seconds=3)
        self.assertFalse(self.confirmer(apercu)["sans_effet"])
        premiere.refresh_from_db()
        self.assertEqual(premiere.fin, self.horloge.return_value)

    def test_conflit_catalogue_ou_restauration(self):
        apercu = self.preparer()
        StatutDisponibilite.objects.filter(pk=self.statut.pk).update(version=uuid4())
        conflit = self.confirmer(apercu)
        self.assertIsInstance(conflit, service.ConflitDisponibilites)
        EpoqueDisponibilites.objects.filter(pk=1).update(version=uuid4())
        self.assertIsNone(self.confirmer(conflit.apercu).apercu)
        self.assertFalse(Disponibilite.objects.exists())

    def test_droits_retires_sur_confirmation_et_restitution(self):
        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        apercu = self.preparer(profil=self.autre)
        self.confirmer(apercu)
        suivant = self.preparer(declarer("10:00", "11:00", statut_id=self.statut.pk), profil=self.autre)
        self.profil.utilisateur.user_permissions.clear()
        for preuve in (apercu, suivant):
            with self.assertRaises(PermissionDenied):
                self.confirmer(preuve)

    def test_independance_des_droits_et_jour_courant_entier(self):
        passe = self.creer("2027-01-02T07:00", "2027-01-02T09:00", profil=self.autre)
        courant = self.creer("2027-01-03T07:00", "2027-01-03T09:00", profil=self.autre)
        auteur = self.profil.utilisateur_id
        self.assertEqual(service.lire_disponibilites(auteur_id=auteur, collectif=True), [courant])
        donner(self.profil, cat.HISTORIQUE_DISPONIBILITES)
        self.assertEqual(service.lire_disponibilites(auteur_id=auteur, collectif=True), [passe, courant])
        with self.assertRaises(PermissionDenied):
            self.preparer(profil=self.autre)
        self.autre.utilisateur.is_active = False
        self.autre.utilisateur.save(update_fields=["is_active"])
        self.assertEqual(service.lire_disponibilites(auteur_id=auteur, profil_id=self.autre.pk), [passe, courant])

    def test_heritage_par_profil_et_fermeture_du_profil(self):
        groupe = Group.objects.create(name="équipe de recette B2")
        profil_droits = ProfilHabilitation.objects.create(groupe=groupe, nom="Recette des disponibilités")
        groupe.permissions.add(Permission.objects.get(codename="gerer_disponibilites_autrui"))
        self.profil.utilisateur.groups.add(groupe)
        apercu = self.preparer(profil=self.autre)
        profil_droits.archive = True
        profil_droits.save(update_fields=["archive"])
        with self.assertRaises(PermissionDenied):
            self.confirmer(apercu)
        self.assertFalse(Disponibilite.objects.exists())

    def test_controle_direct_http_et_historique_inactif(self):
        from django.urls import reverse

        self.autre.utilisateur.is_active = False
        self.autre.utilisateur.save(update_fields=["is_active"])
        self.creer("2027-01-03T08:00", "2027-01-03T12:00", profil=self.autre)
        self.client.force_login(self.profil.utilisateur)
        fiche = reverse("modifier_agent", args=[self.autre.pk])
        url = reverse("mes_disponibilites") + f"?agent={self.autre.pk}"
        self.assertEqual(self.client.get(url, secure=True).status_code, 403)
        donner(self.profil, cat.HISTORIQUE_DISPONIBILITES)
        self.assertContains(self.client.get(fiche, secure=True), "Consulter l’historique")
        resultat = self.client.get(url, secure=True)
        portions = [p for jour in resultat.context["calendrier"]["jours"] for p in jour["portions"]]
        self.assertEqual(portions[0]["fin"]["utc"], REFERENCE.isoformat())
        self.assertFalse(portions[0]["modifiable"])
        self.assertEqual(
            self.client.post(reverse("ajouter_disponibilite") + f"?agent={self.autre.pk}", {}, secure=True).status_code,
            403,
        )

    def test_apercu_autrui_masque_les_jours_passes_sans_droit_historique(self):
        from django.urls import reverse

        donner(self.profil, cat.DISPONIBILITES_AUTRUI)
        ligne = self.creer("2027-01-02T07:00", "2027-01-03T13:00", profil=self.autre)
        self.client.force_login(self.profil.utilisateur)
        url = reverse("supprimer_disponibilite", args=[ligne.pk]) + f"?agent={self.autre.pk}"
        reponse = self.client.get(url, secure=True)
        self.assertEqual(reponse.status_code, 200)
        self.assertNotContains(reponse, "02/01/2027")
        for cote in ("avant", "apres"):
            self.assertEqual(reponse.context[cote][0].intervalle.debut, utc("2027-01-02T23:00"))
        donner(self.profil, cat.HISTORIQUE_DISPONIBILITES)
        reponse = self.client.get(url, secure=True)
        self.assertEqual(reponse.context["avant"][0].intervalle.debut, ligne.debut)

    def test_usage_durable_apres_derniere_suppression(self):
        donner(self.profil, cat.REFERENTIELS["statutdisponibilite"])
        statut = StatutDisponibilite.objects.create(code="FICTIF", libelle="Fictif", couleur="#aaaaaa")
        ligne = self.creer("2027-01-04T07:00", "2027-01-04T09:00", statut=statut)
        self.confirmer(self.preparer({"type": "supprimer", "pk": ligne.pk, "jour": "2027-01-04"}))
        statut.refresh_from_db()
        self.assertTrue(statut.deja_utilise)
        with self.assertRaises(ValidationError):
            appliquer_operation_statut(
                auteur_id=self.profil.utilisateur_id, statut_id=statut.pk, version=statut.version,
                operation="supprimer", confirmer=True,
            )

    def test_reactivation_atomique_avec_effacement_de_la_queue(self):
        for droit in (cat.CONSULTER, cat.STATUT, cat.DISPONIBILITES_AUTRUI):
            donner(self.profil, droit)
        self.autre.utilisateur.is_active = False
        self.autre.utilisateur.save(update_fields=["is_active"])
        ligne = self.creer("2027-01-03T07:00", "2027-01-03T13:00", profil=self.autre)
        arguments = {"auteur_id": self.profil.utilisateur_id, "profil_id": self.autre.pk, "actif": True}
        with self.assertRaises(ValidationError):
            modifier_statut_agent(**arguments)
        with patch("planning.services.journal.journaliser", side_effect=RuntimeError("incident")):
            with self.assertRaises(RuntimeError):
                modifier_statut_agent(**arguments, choix_disponibilites="supprimer")
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, utc("2027-01-03T13:00"))
        self.assertFalse(RecuDisponibilite.objects.exists())
        modifier_statut_agent(**arguments, choix_disponibilites="supprimer")
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, REFERENCE)
        self.assertEqual(JournalAction.objects.filter(objet_id=self.autre.pk).count(), 2)

    def test_incident_resultat_incertain_et_rejeu(self):
        apercu = self.preparer()
        with patch.object(service, "_confirmer", side_effect=OperationalError("locked")):
            with self.assertRaises(service.ResultatDisponibilitesIncertain):
                self.confirmer(apercu)
        self.assertTrue(self.confirmer(apercu)["creations"])


@skipUnless(connection.settings_dict["TEST"]["NAME"], "Nécessite SQLite sur fichier.")
class ConcurrenceDisponibilitesTests(TransactionTestCase):
    def test_deux_connexions_et_double_soumission(self):
        # TransactionTestCase nettoie les tables entre tests, y compris les données de catalogue.
        statut = StatutDisponibilite.objects.create(code="FICTIF", libelle="Fictif", couleur="#aaaaaa")
        profil = creer_profil("test-fichier")
        barriere = Barrier(2)
        with patch("django.utils.timezone.now", return_value=REFERENCE):
            apercu = service.preparer_disponibilites(
                auteur_id=profil.utilisateur_id, profil_id=profil.pk, commande=declarer(statut_id=statut.pk),
            )

            def confirmer():
                try:
                    barriere.wait(timeout=10)
                    return service.confirmer_disponibilites(auteur_id=profil.utilisateur_id, preuve=apercu.preuve)
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=2) as executant:
                taches = [executant.submit(confirmer) for _ in range(2)]
                resultats = [tache.result(timeout=30) for tache in taches]
        self.assertEqual(resultats[0], resultats[1])
        self.assertEqual(RecuDisponibilite.objects.count(), 1)
        self.assertEqual(Disponibilite.objects.count(), 1)

    def test_deux_fragments_disjoints_concurrents_d_une_meme_ligne(self):
        statut = StatutDisponibilite.objects.create(code="DISJOINT", libelle="Fictif", couleur="#aaaaaa")
        profil = creer_profil("disjoint-fichier")
        ligne = Disponibilite.objects.create(
            profil=profil, statut=statut, debut=utc("2027-01-04T07:00"), fin=utc("2027-01-06T09:00"),
        )
        barriere = Barrier(2)
        with patch("django.utils.timezone.now", return_value=REFERENCE):
            apercus = [service.preparer_disponibilites(
                auteur_id=profil.utilisateur_id, profil_id=profil.pk,
                commande={"type": "supprimer", "pk": ligne.pk, "jour": jour},
            ) for jour in ("2027-01-05", "2027-01-06")]

            def confirmer(apercu):
                try:
                    barriere.wait(timeout=10)
                    return service.confirmer_disponibilites(auteur_id=profil.utilisateur_id, preuve=apercu.preuve)
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=2) as executant:
                taches = [executant.submit(confirmer, apercu) for apercu in apercus]
                resultats = [tache.result(timeout=30) for tache in taches]
        self.assertTrue(all(not r["sans_effet"] for r in resultats))
        self.assertEqual(RecuDisponibilite.objects.count(), 2)
        ligne.refresh_from_db()
        self.assertEqual(ligne.fin, utc("2027-01-04T23:00"))
        self.assertEqual(Disponibilite.objects.count(), 1)


class MigrationDisponibilitesTests(TransactionTestCase):
    def test_inventaire_bloquant_reprise_et_replication_des_declencheurs(self):
        from django.db.migrations.executor import MigrationExecutor
        from .migrations import _declencheurs_disponibilites_0035 as protection

        ancien = [("planning", "0034_preference_ordre_matrice")]
        nouveau = [("planning", "0035_ecritures_disponibilites")]
        executant = MigrationExecutor(connection)
        executant.migrate(ancien)
        apps = executant.loader.project_state(ancien).apps
        collision = None
        try:
            statut = apps.get_model("planning", "StatutDisponibilite").objects.first()
            if statut is None:
                statut = apps.get_model("planning", "StatutDisponibilite").objects.create(
                    code="FICTIF", libelle="Fictif", couleur="#aaaaaa",
                )
            profil = creer_profil("migration-b2")
            with connection.cursor() as c:
                cotation = "INSERT INTO planning_disponibilite (profil_id, statut_id, debut, fin, cree_le, modifie_le) VALUES (%s,%s,%s,%s,%s,%s)"
                premier = [profil.pk, statut.pk, "2027-01-03 08:00:00", "2027-01-03 10:00:00", REFERENCE, REFERENCE]
                c.execute(cotation, premier)
                conserve = c.lastrowid
                c.execute(cotation, [*premier[:2], "2027-01-03 09:00:00", *premier[3:]])
                collision = c.lastrowid
            with self.assertRaisesRegex(RuntimeError, "superposées"):
                MigrationExecutor(connection).migrate(nouveau)
            with connection.cursor() as c:
                c.execute("DELETE FROM planning_disponibilite WHERE id=%s", [collision])
                collision = None
            MigrationExecutor(connection).migrate(nouveau)
            self.assertTrue(Disponibilite.objects.filter(pk=conserve, statut_id=statut.pk).exists())
            self.assertTrue(StatutDisponibilite.objects.get(pk=statut.pk).deja_utilise)
            self.assertEqual(protection.lire_declencheurs(connection), set(protection.NOMS))
            # L'éditeur SQLite remet les déclencheurs lors d'un remake réel.
            with connection.schema_editor() as editeur:
                editeur._remake_table(Disponibilite)
            self.assertEqual(protection.lire_declencheurs(connection), set(protection.NOMS))
            with connection.cursor() as c:
                c.execute(
                    "EXPLAIN QUERY PLAN SELECT id FROM planning_disponibilite WHERE profil_id=%s AND debut < %s AND fin > %s",
                    [profil.pk, "2027-01-04", "2027-01-01"],
                )
                self.assertIn("dispo_profil_debut_idx", str(c.fetchall()))
        finally:
            if collision is not None:
                with connection.cursor() as c:
                    c.execute("DELETE FROM planning_disponibilite WHERE id=%s", [collision])
            MigrationExecutor(connection).migrate(MigrationExecutor(connection).loader.graph.leaf_nodes())
