from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from threading import Barrier
from unittest import skipUnless
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import IntegrityError, connection, connections, transaction
from django.db.migrations.executor import MigrationExecutor
from django.db.models import ProtectedError
from django.test import Client, TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .autorisations import GROUPE_ADMINISTRATEURS
from .tests_outils_disponibilites import copier_journee, confirmer_vue
from .couverture import analyser_periode_ssuap, couverture_ssuap_a_un_instant
from .incendie import analyser_periode_inc, couverture_inc_a_un_instant
from .models import (
    Competence, CompetenceAgent, Disponibilite, JournalAction, ProfilAgent, StatutDisponibilite,
)
from .services.statuts_disponibilite import (
    CHAMPS_STATUT, ConflitStatut, appliquer_operation_statut, enregistrer_statut,
)


DONNEES_STATUT = {
    "code": "ESSAI", "libelle": "Statut fictif", "description": "", "couleur": "#c07814",
    "priorite": 12, "mobilisable": True,
}


def instant(jour, heure=0):
    return timezone.make_aware(datetime(2027, 1, jour, heure))


class CatalogueStatutsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        utilisateurs = get_user_model().objects
        cls.superutilisateur = utilisateurs.create_superuser(username="racine")
        cls.administrateur = utilisateurs.create_user(username="gestionnaire")
        cls.delegue = utilisateurs.create_user(username="delegue")
        cls.agent = utilisateurs.create_user(username="declarant")
        cls.inactif = utilisateurs.create_superuser(username="inactif", is_active=False)
        cls.profil = ProfilAgent.objects.create(utilisateur=cls.agent)
        call_command("initialiser_dispo", verbosity=0)
        cls.groupe = Group.objects.get(name=GROUPE_ADMINISTRATEURS)
        cls.administrateur.groups.add(cls.groupe)
        cls.delegue.user_permissions.add(Permission.objects.get(codename="change_competenceagent"))

    def setUp(self):
        self.client.force_login(self.administrateur)
        self.liste = reverse("liste_statuts_disponibilite")
        self.ajout = reverse("ajouter_statut_disponibilite")

    def modifier(self, statut, **champs):
        return self.client.post(reverse("modifier_statut_disponibilite", args=[statut.pk]), {
            **{champ: getattr(statut, champ) for champ in CHAMPS_STATUT},
            "version": statut.version,
            **champs,
        }, secure=True)

    def operation(self, statut, operation, *, confirmer=True):
        url = reverse("operation_statut_disponibilite", args=[statut.pk, operation])
        return self.client.post(url, {"version": statut.version, "confirmer": confirmer}, secure=True)

    def test_droits_consultation_et_action(self):
        for utilisateur, code in (
            (self.superutilisateur, 200), (self.administrateur, 200),
            (self.delegue, 403), (self.agent, 403), (self.inactif, 302),
        ):
            with self.subTest(utilisateur=utilisateur.username):
                client = Client()
                client.force_login(utilisateur)
                self.assertEqual(client.get(self.liste, secure=True).status_code, code)
        statut = StatutDisponibilite.objects.get(code="A1")
        for route, args in (
            ("ajouter_statut_disponibilite", []),
            ("modifier_statut_disponibilite", [statut.pk]),
            ("operation_statut_disponibilite", [statut.pk, "archiver"]),
        ):
            self.client.force_login(self.delegue)
            url = reverse(route, args=args)
            self.assertEqual(self.client.get(url, secure=True).status_code, 403)
            self.assertEqual(self.client.post(url, {}, secure=True).status_code, 403)

        permission = Permission.objects.get(codename="delete_statutdisponibilite")
        self.delegue.user_permissions.add(permission)
        self.client.force_login(self.delegue)
        self.assertEqual(self.operation(statut, "supprimer").status_code, 403)
        for auteur in (self.delegue, self.inactif):
            with self.assertRaises(PermissionDenied):
                enregistrer_statut(auteur_id=auteur.pk, donnees=DONNEES_STATUT)
        self.client.force_login(self.administrateur)
        self.assertEqual(self.client.get(self.liste, secure=True).status_code, 200)

    def test_creation_validation_et_unicite_en_base(self):
        for champs, invalide in (
            ({"code": "X Y"}, "code"), ({"libelle": " "}, "libelle"),
            ({"couleur": "#bbzz88"}, "couleur"), ({"priorite": "0"}, "priorite"),
            ({"priorite": "tres haute"}, "priorite"),
        ):
            reponse = self.client.post(self.ajout, {**DONNEES_STATUT, **champs}, secure=True)
            self.assertEqual(reponse.status_code, 200)
            self.assertIn(invalide, reponse.context["formulaire"].errors)
        self.assertRedirects(self.client.post(self.ajout, DONNEES_STATUT, secure=True), self.liste, fetch_redirect_response=False)
        self.assertContains(self.client.get(self.liste, secure=True), "#c07814")

        donnees_doublon = {**DONNEES_STATUT, "code": "essai"}
        self.assertContains(
            self.client.post(self.ajout, donnees_doublon, secure=True), "quelle que soit sa casse",
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            StatutDisponibilite.objects.create(**donnees_doublon)
        self.assertEqual(JournalAction.objects.filter(action="statut_disponibilite.creer").count(), 1)

    def test_longueur_du_code_a_la_creation_et_a_la_modification(self):
        page = self.client.get(self.ajout, secure=True)
        self.assertContains(page, 'maxlength="6"')
        self.assertContains(page, "6 caractères maximum.")
        autorise = {**DONNEES_STATUT, "code": "WWWWWW", "libelle": "L" * 100}
        refuse = {**autorise, "code": "WWWWWWW"}
        self.assertRedirects(self.client.post(self.ajout, autorise, secure=True), self.liste,
                             fetch_redirect_response=False)
        statut = StatutDisponibilite.objects.get(code="WWWWWW")
        for reponse in (self.client.post(self.ajout, refuse, secure=True), self.modifier(statut, code=refuse["code"])):
            self.assertEqual(reponse.context["formulaire"].errors.as_data()["code"][0].code, "max_length")
        with self.assertRaises(ValidationError) as refus:
            enregistrer_statut(auteur_id=self.administrateur.pk, donnees=refuse)
        self.assertEqual(refus.exception.error_dict["code"][0].code, "max_length")
        self.assertFalse(StatutDisponibilite.objects.filter(code=refuse["code"]).exists())
        self.assertEqual(StatutDisponibilite.objects.get(pk=statut.pk).code, "WWWWWW")

    def test_modification_utilisee_confirmee_et_conflit_version(self):
        statut = StatutDisponibilite.objects.get(code="A1")
        declaration = Disponibilite.objects.create(
            statut=statut, profil=self.profil, debut=instant(4, 8), fin=instant(4, 10),
        )
        route = reverse("modifier_statut_disponibilite", args=[statut.pk])
        self.assertContains(self.client.get(route, secure=True), "calculs de couverture")
        self.assertContains(self.modifier(statut, libelle="Nouveau"), "Confirmez l’application")
        reponse = self.modifier(statut, code="N1", libelle="Nouveau", mobilisable=False, confirmer=True)
        self.assertRedirects(reponse, self.liste, fetch_redirect_response=False)
        declaration.refresh_from_db()
        self.assertEqual(declaration.statut_id, statut.pk)
        self.assertEqual(declaration.statut.libelle, "Nouveau")
        self.assertFalse(declaration.statut.mobilisable)
        self.assertContains(self.modifier(statut, libelle="Périmé"), "a changé", status_code=409)
        self.assertEqual(self.operation(statut, "archiver").status_code, 409)
        statut.refresh_from_db()
        self.assertRedirects(self.modifier(statut), self.liste, fetch_redirect_response=False)
        self.assertEqual(JournalAction.objects.filter(action="statut_disponibilite.modifier").count(), 1)

    def test_archivage_reactivation_suppression_et_initialisation(self):
        statut = StatutDisponibilite.objects.get(code="A1")
        declaration = Disponibilite.objects.create(
            statut=statut, profil=self.profil, debut=instant(4, 8), fin=instant(4, 10),
        )
        self.assertContains(self.operation(statut, "archiver", confirmer=False), "Confirmez cette opération")
        self.assertRedirects(self.operation(statut, "archiver"), self.liste, fetch_redirect_response=False)
        statut.refresh_from_db()
        self.assertFalse(statut.actif)
        self.assertTrue(statut.mobilisable)
        self.assertEqual(statut.couleur, "#008000")
        self.assertContains(self.client.get(self.liste, secure=True), "A1 (archivé)")
        self.assertContains(self.operation(statut, "supprimer"), "L’absence d’utilisation de ce statut n’est pas établie")
        with self.assertRaises(ProtectedError):
            statut.delete()
        self.assertRedirects(self.operation(statut, "reactiver"), self.liste, fetch_redirect_response=False)
        statut.refresh_from_db()
        self.assertTrue(statut.actif)
        self.assertEqual(declaration.statut_id, statut.pk)

        a2 = StatutDisponibilite.objects.get(code="A2")
        self.assertContains(self.operation(a2, "supprimer"), "L’absence d’utilisation de ce statut n’est pas établie")
        neuf = StatutDisponibilite.objects.create(**{**DONNEES_STATUT, "code": "INEDIT"})
        self.assertRedirects(self.operation(neuf, "supprimer"), self.liste, fetch_redirect_response=False)
        self.assertRedirects(self.client.post(self.ajout, DONNEES_STATUT, secure=True), self.liste, fetch_redirect_response=False)
        call_command("initialiser_dispo", verbosity=0)
        self.assertTrue(StatutDisponibilite.objects.filter(code="A2").exists())
        self.assertTrue(StatutDisponibilite.objects.filter(code="ESSAI").exists())
        self.assertCountEqual(JournalAction.objects.values_list("action", flat=True), [
            "statut_disponibilite.archiver", "statut_disponibilite.reactiver",
            "statut_disponibilite.supprimer", "statut_disponibilite.creer",
        ])

    def test_atomicite_du_journal(self):
        with patch("planning.services.statuts_disponibilite.journaliser", side_effect=IntegrityError):
            with self.assertRaises(IntegrityError):
                enregistrer_statut(auteur_id=self.administrateur.pk, donnees=DONNEES_STATUT)
        self.assertFalse(StatutDisponibilite.objects.filter(code="ESSAI").exists())

    def test_csrf_et_admin_technique_en_lecture_seule(self):
        statut = StatutDisponibilite.objects.get(code="A1")
        self.superutilisateur.is_staff = True
        self.superutilisateur.save(update_fields=["is_staff"])
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.superutilisateur)
        self.assertEqual(client.post(self.ajout, DONNEES_STATUT, secure=True).status_code, 403)
        url_modifier = reverse("admin:planning_statutdisponibilite_change", args=[statut.pk])
        self.assertEqual(client.get(url_modifier, secure=True).status_code, 200)
        for route, args in (
            ("admin:planning_statutdisponibilite_add", []),
            ("admin:planning_statutdisponibilite_delete", [statut.pk]),
        ):
            self.assertEqual(client.get(reverse(route, args=args), secure=True).status_code, 403)
        self.client.force_login(self.superutilisateur)
        self.assertEqual(self.client.post(url_modifier, {"libelle": "Interdit"}, secure=True).status_code, 403)


class StatutsDesDeclarationsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.utilisateur = get_user_model().objects.create_user(username="declarant")
        cls.profil = ProfilAgent.objects.create(utilisateur=cls.utilisateur)
        cls.a1 = StatutDisponibilite.objects.get(code="A1")
        cls.a2 = StatutDisponibilite.objects.get(code="A2")
        cls.indispo = StatutDisponibilite.objects.get(code="INDISP")

    def setUp(self):
        horloge = patch("django.utils.timezone.now", return_value=instant(3))
        horloge.start()
        self.addCleanup(horloge.stop)
        self.client.force_login(self.utilisateur)

    def declarer(self, statut, debut, fin, profil=None):
        return Disponibilite.objects.create(
            profil=profil or self.profil, statut=statut, debut=debut, fin=fin,
        )

    def test_formulaire_actif_et_conservation_du_statut_archive_existant(self):
        self.a2.actif = False
        self.a2.save(update_fields=["actif"])
        dispo = self.declarer(self.a2, instant(4, 8), instant(4, 10))
        url = reverse("ajouter_disponibilite")
        donnees = {
            "statut": self.a2.pk, "debut_0": "2027-01-04", "debut_1": "09:00",
            "fin_0": "2027-01-04", "fin_1": "10:00",
        }
        self.assertNotContains(self.client.get(url, secure=True), "A2 (archivé)")
        self.assertContains(self.client.post(url, donnees, secure=True), "Sélectionnez un choix valide")
        route_modification = reverse("modifier_disponibilite", args=[dispo.pk])
        page = self.client.get(route_modification, secure=True)
        self.assertContains(page, "A2 (archivé)")
        donnees["origine"] = page.context["formulaire"]["origine"].value()
        self.assertEqual(confirmer_vue(self.client, self.client.post(route_modification, donnees, secure=True)).status_code, 302)
        dispo.refresh_from_db()
        self.assertEqual(dispo.statut_id, self.a2.pk)
        self.assertEqual(dispo.debut, instant(4, 9))
        donnees["statut"] = self.indispo.pk
        donnees["origine"] = self.client.get(route_modification, secure=True).context["formulaire"]["origine"].value()
        self.assertEqual(confirmer_vue(self.client, self.client.post(route_modification, donnees, secure=True)).status_code, 302)
        self.assertEqual(confirmer_vue(self.client, self.client.post(url, donnees, secure=True)).status_code, 302)
        self.assertEqual(Disponibilite.objects.get(profil=self.profil).statut_id, self.indispo.pk)

    def test_affichage_indisponibilite_archivee_absence_et_couleur_invalides(self):
        StatutDisponibilite.objects.filter(pk=self.indispo.pk).update(
            actif=False, couleur="red;display:none", libelle="<script>fictif</script>",
        )
        self.declarer(self.indispo, instant(4, 8), instant(4, 10))
        collectif = self.client.get(reverse("planning_hebdomadaire"), {"semaine": "2027-01-04"}, secure=True)
        self.assertContains(collectif, "Aucune déclaration", count=6)
        self.assertContains(collectif, "Non mobilisable")
        self.assertContains(collectif, "--couleur-statut: #808080")
        self.assertContains(collectif, "&lt;script&gt;fictif&lt;/script&gt;")
        self.assertNotContains(collectif, "red;display:none")
        individuel = self.client.get(reverse("mes_disponibilites"), {"date": "2027-01-04"}, secure=True)
        evenement = individuel.context["evenements"][0]
        self.assertEqual(evenement["backgroundColor"], "#808080")
        self.assertEqual(evenement["borderColor"], "#808080")
        self.assertIn("(archivé) · Non mobilisable", evenement["title"])
        self.assertContains(individuel, "&lt;script&gt;fictif&lt;/script&gt;")
        self.assertNotContains(individuel, "<script>fictif</script>")
        mois = self.client.get(reverse("mes_disponibilites"), {"date": "2027-01-04", "vue": "mois"}, secure=True)
        self.assertContains(mois, "&lt;script&gt;fictif&lt;/script&gt;")
        self.assertContains(mois, "mini-frise-archive")
        self.assertNotContains(mois, "<script>fictif</script>")
        self.assertNotContains(mois, "red;display:none")

    def test_couleur_personnalisee_et_texte_contraste_dans_le_calendrier(self):
        couleurs = (
            ("#000000", "#FFFFFF"), ("#757575", "#FFFFFF"),
            ("#767676", "#000000"), ("#FFFFFF", "#000000"),
        )
        for index, (couleur, _) in enumerate(couleurs):
            statut = StatutDisponibilite.objects.create(
                **{**DONNEES_STATUT, "code": f"TEST{index}", "couleur": couleur},
            )
            self.declarer(statut, instant(4, 8 + index), instant(4, 9 + index))

        reponse = self.client.get(reverse("mes_disponibilites"), {"date": "2027-01-04"}, secure=True)
        self.assertEqual(len(reponse.context["evenements"]), len(couleurs))
        for index, (evenement, (couleur, texte)) in enumerate(zip(reponse.context["evenements"], couleurs)):
            with self.subTest(couleur=couleur):
                self.assertEqual(evenement["backgroundColor"], couleur)
                self.assertEqual(evenement["borderColor"], couleur)
                self.assertEqual(evenement["textColor"], texte)
                self.assertEqual(evenement["codeStatut"], f"TEST{index}")

    def test_copie_conserve_statuts_source_et_portions_preservees(self):
        self.declarer(self.a1, instant(4, 8), instant(4, 10))
        self.declarer(self.indispo, instant(4, 10), instant(4, 12))
        self.declarer(self.a2, instant(5, 22), instant(7, 2))
        copier_journee(self.profil, date(2027, 1, 4), [date(2027, 1, 6)])
        self.assertEqual(list(Disponibilite.objects.filter(debut__gte=instant(5)).values_list(
            "statut_id", "debut", "fin",
        )), [
            (self.a2.pk, instant(5, 22), instant(6)),
            (self.a1.pk, instant(6, 8), instant(6, 10)),
            (self.indispo.pk, instant(6, 10), instant(6, 12)),
            (self.a2.pk, instant(7), instant(7, 2)),
        ])

    def test_copie_refuse_source_archivee_sans_ecriture(self):
        self.a2.actif = False
        self.a2.save(update_fields=["actif"])
        self.declarer(self.a2, instant(4, 8), instant(4, 10))
        destination = self.declarer(self.a1, instant(6, 8), instant(6, 10))
        reponse = self.client.post(reverse("copier_journee"), {
            "date_source": "2027-01-04", "dates_destination": "2027-01-06,2027-01-07",
        }, secure=True, HTTP_X_REQUESTED_WITH="XMLHttpRequest")
        self.assertContains(reponse, "Choisissez une substitution active")
        self.assertEqual(Disponibilite.objects.count(), 2)
        self.assertTrue(Disponibilite.objects.filter(pk=destination.pk).exists())

    def test_copie_conserve_les_deux_portions_archivees_hors_cible(self):
        self.a2.actif = False
        self.a2.save(update_fields=["actif"])
        self.declarer(self.a1, instant(4, 8), instant(4, 10))
        archive = self.declarer(self.a2, instant(5, 22), instant(7, 2))
        copier_journee(self.profil, date(2027, 1, 4), [date(2027, 1, 6)])
        archive.refresh_from_db()
        self.assertEqual(archive.fin, instant(6))
        self.assertTrue(Disponibilite.objects.filter(statut=self.a2, debut=instant(7), fin=instant(7, 2)).exists())

    def test_couverture_ssuap_inc_mobilisabilite_et_dedoublonnage(self):
        self.a2.actif = False
        self.a2.save(update_fields=["actif"])
        debut, milieu, fin = instant(4, 8), instant(4, 10), instant(4, 12)
        for index, codes in enumerate((
            ("chef_ssuap", "chef_inc"), ("permis_pl", "cod1", "equipier_ssuap"),
            ("equipier_ssuap", "equipier_inc"), ("equipier_inc",),
        )):
            profil = ProfilAgent.objects.create(
                utilisateur=get_user_model().objects.create_user(username=f"equipe-{index}"),
            )
            for code in codes:
                competence, _ = Competence.objects.get_or_create(code=code, defaults={"nom": code})
                CompetenceAgent.objects.create(profil=profil, competence=competence)
            if index < 2:
                self.declarer(self.a2, debut, fin, profil)
            else:
                self.declarer(self.indispo, debut, milieu, profil)
                self.declarer(self.a1, milieu, fin, profil)

        for couverture, analyse in (
            (couverture_ssuap_a_un_instant, analyser_periode_ssuap),
            (couverture_inc_a_un_instant, analyser_periode_inc),
        ):
            with self.subTest(couverture=couverture.__name__):
                self.assertFalse(couverture(debut)["couvert"])
                self.assertEqual(couverture(debut)["nombre_agents"], 2)
                self.assertTrue(couverture(milieu)["couvert"])
                self.assertEqual(couverture(milieu)["nombre_agents"], 4)
                self.assertEqual(
                    [(p["nombre_agents"], p["couvert"]) for p in analyse(debut, fin)],
                    [(2, False), (4, True)],
                )


class MigrationStatutsTests(TransactionTestCase):
    def test_migration_0023_conserve_declaration_et_protections(self):
        ancienne = ("planning", "0023_unicite_matricule_numerique")
        executant = MigrationExecutor(connection)
        executant.migrate([ancienne])
        try:
            apps = executant.loader.project_state([ancienne]).apps
            utilisateur = apps.get_model("auth", "User").objects.create(username="00018")
            profil = apps.get_model("planning", "ProfilAgent").objects.create(utilisateur=utilisateur)
            ancien = apps.get_model("planning", "Disponibilite").objects.create(
                profil=profil, debut=instant(4, 21), fin=instant(5, 6),
            )
        finally:
            executant = MigrationExecutor(connection)
            executant.migrate(executant.loader.graph.leaf_nodes("planning"))

        declaration = Disponibilite.objects.get(pk=ancien.pk)
        self.assertEqual(declaration.profil_id, ancien.profil_id)
        self.assertEqual((declaration.debut, declaration.fin), (ancien.debut, ancien.fin))
        self.assertEqual((declaration.cree_le, declaration.modifie_le), (ancien.cree_le, ancien.modifie_le))
        self.assertEqual(declaration.statut.code, "A1")
        self.assertEqual(list(StatutDisponibilite.objects.values_list(
            "code", "couleur", "mobilisable", "priorite",
        )), [
            ("A1", "#008000", True, 1), ("A2", "#90EE90", True, 2),
            ("D1", "#007BFF", True, 3), ("D2", "#87CEFA", True, 4),
            ("CONV", "#FFA500", True, 5), ("IND", "#808080", False, None),
            ("INDISP", "#808080", False, None),
        ])
        call_command("check", databases=["default"], verbosity=0)
        with connection.cursor() as curseur:
            curseur.execute("SELECT name FROM sqlite_master WHERE name='dispo_unique_email'")
            self.assertIsNotNone(curseur.fetchone())
        with self.assertRaises(IntegrityError):
            get_user_model().objects.create(username="18")


@skipUnless(connection.settings_dict["TEST"]["NAME"] == "/data/test_concurrence.sqlite3",
            "Nécessite deux connexions à SQLite sur disque.")
class ConcurrenceStatutsTests(TransactionTestCase):
    def test_deux_modifications_du_meme_etat_initial(self):
        auteur = get_user_model().objects.create_superuser(username="gestionnaire")
        statut = StatutDisponibilite.objects.create(**DONNEES_STATUT)
        barriere = Barrier(2)

        def modifier(libelle):
            try:
                barriere.wait(timeout=5)
                enregistrer_statut(
                    auteur_id=auteur.pk, statut_id=statut.pk, version=statut.version,
                    donnees={**DONNEES_STATUT, "libelle": libelle},
                )
                return libelle
            except ConflitStatut:
                return None
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as executant:
            taches = [executant.submit(modifier, libelle) for libelle in ("Premier", "Second")]
            resultats = [tache.result(timeout=30) for tache in taches]

        statut.refresh_from_db()
        self.assertCountEqual(resultats, [statut.libelle, None])
        self.assertEqual(JournalAction.objects.filter(action="statut_disponibilite.modifier").count(), 1)
