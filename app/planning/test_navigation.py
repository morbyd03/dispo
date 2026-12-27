from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import Client, TestCase
from django.urls import reverse

from . import catalogue_habilitations as cat
from .models import FonctionAgent
from .services.demandes_profil import creer_demande_groupee
from .test_services_droits import BaseHabilitations


class NavigationTests(BaseHabilitations, TestCase):
    def setUp(self):
        self.preparer_agents()

    def accorder(self, utilisateur, *codes):
        codenames = [code.split(".")[1] for code in codes]
        utilisateur.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="planning", codename__in=codenames,
        ))

    def ouvrir(self, route, *args, **options):
        return self.client.get(reverse(route, args=args), secure=True, **options)

    def test_destinations_autorisees_selon_les_droits_effectifs(self):
        lecteur = get_user_model().objects.create_user("lecteur-fictif")
        delegue = self.autre.utilisateur
        agent = self.cible.utilisateur
        self.accorder(lecteur, cat.JOURNAL)
        self.accorder(delegue, cat.REFERENTIELS["grade"], cat.IMPORT)
        cases = (
            (agent, {"liste_agents", "mon_profil", "mes_disponibilites", "planning_hebdomadaire"}),
            (lecteur, {"mon_profil", "journal_actions"}),
            (delegue, {"liste_agents", "mon_profil", "mes_disponibilites", "planning_hebdomadaire", "referentiels"}),
        )
        for compte, attendues in cases:
            with self.subTest(compte=compte.username):
                self.client.force_login(compte)
                page = self.ouvrir("menu_mobile")
                self.assertEqual(page.status_code, 200)
                navigation = page.context["dispo_navigation"]
                cles = {lien["cle"] for groupe in navigation["groupes"] for lien in groupe["liens"]}
                self.assertEqual(cles, attendues)
                self.assertEqual({lien["cle"] for lien in navigation["mobile"]},
                                 attendues & {"planning_hebdomadaire", "mes_disponibilites"} | {"menu_mobile"})
                self.assertNotContains(page, 'data-destination="couverture"')
                self.assertNotContains(page, 'data-destination="accueil"')
                for route in ("import_agents", "demandes_a_traiter", "liste_habilitations", "qualifications_collectives"):
                    self.assertEqual(self.ouvrir(route).status_code, 403)

        self.accorder(delegue, cat.CONSULTER, cat.EXPORT, cat.FONCTION_AJOUT)
        self.client.force_login(delegue)
        nav = self.ouvrir("menu_mobile").context["dispo_navigation"]
        self.assertEqual(nav["destinations"]["matrices"]["url"], reverse("fonctions_collectives"))
        self.assertIn("export_agents", nav["destinations"])
        self.assertEqual(self.ouvrir("fonctions_collectives").status_code, 200)

    def test_demande_directe_et_personnelle_ont_des_parents_distincts(self):
        agent = self.cible.utilisateur
        gestionnaire = self.autre.utilisateur
        fonction = FonctionAgent.objects.create(nom="Fonction fictive")
        demande = creer_demande_groupee(
            auteur_id=agent.pk, nature="fonction", commentaire="Fictif",
            propositions=[{"operation": "attribuer", "valeur": fonction.pk}],
        )
        self.accorder(gestionnaire, cat.CONSULTER, cat.FONCTION_AJOUT, cat.DEMANDE_FONCTION)
        self.client.force_login(gestionnaire)
        gestion = self.ouvrir("traiter_demande_profil", demande.pk)
        self.assertContains(gestion, 'data-destination="demandes_a_traiter"', count=1)
        self.assertContains(gestion, 'data-destination="demandes_a_traiter"\n   title="Demandes à traiter · Demandes en attente" aria-current="page"')
        self.assertEqual(gestion.context["dispo_navigation"]["destinations"]["demandes_a_traiter"]["attention"], 1)
        self.assertEqual(gestion.context["emplacement"]["actif"], "demandes_a_traiter")

        self.client.force_login(agent)
        self.assertEqual(self.ouvrir("traiter_demande_profil", demande.pk).status_code, 403)
        perso = self.client.get(reverse("mon_profil") + "?rubrique=mes-demandes", secure=True)
        self.assertEqual(perso.context["emplacement"]["actif"], "mon_profil")
        self.assertEqual(perso.context["emplacement"]["titre"], "Mes demandes")
        self.assertNotContains(perso, "Demandes en attente de traitement")

    def test_liens_de_gestion_et_retour_de_fiche_depuis_une_matrice(self):
        self.client.force_login(self.admin.utilisateur)
        annuaire = self.ouvrir("liste_agents")
        self.assertIsNone(annuaire.context["emplacement"]["parent"])
        self.assertIsNone(annuaire.context["emplacement"]["retour"])
        menu = self.ouvrir("menu_mobile")
        for destination in ("liste_habilitations", "import_agents", "export_agents", "journal_actions"):
            self.assertContains(menu, f'data-destination="{destination}"', count=2)
        url = reverse("modifier_agent", args=[self.cible.pk])
        fiche = self.client.get(url, {"matrice": "qualifications", "retour_matrice": "recherche=agent"}, secure=True)
        self.assertEqual(fiche.context["emplacement"]["actif"], "matrices")
        self.assertEqual(fiche.context["emplacement"]["retour"],
                         reverse("qualifications_collectives") + f"?recherche=agent#agent-{self.cible.pk}")
        edition = self.ouvrir("ajouter_referentiel_agents", "grades")
        self.assertEqual(edition.context["emplacement"]["actif"], "referentiels")
        self.assertEqual(edition.context["emplacement"]["retour"],
                         reverse("liste_referentiel_agents", args=["grades"]))

    def test_menu_authentifie_et_deconnexion_post_protegee(self):
        navigateur = Client(enforce_csrf_checks=True)
        url = reverse("menu_mobile")
        self.assertEqual(navigateur.get(url, secure=True).status_code, 302)
        navigateur.force_login(self.cible.utilisateur)
        page = navigateur.get(url, secure=True)
        self.assertContains(page, 'id="dispo-compte"')
        self.assertContains(page, "data-preference-theme", count=1)
        self.assertEqual(navigateur.get(reverse("logout"), secure=True).status_code, 405)
        self.assertEqual(navigateur.post(reverse("logout"), secure=True).status_code, 403)
        jeton = navigateur.cookies["csrftoken"].value
        self.assertEqual(navigateur.post(reverse("logout"), secure=True, HTTP_X_CSRFTOKEN=jeton,
                                        HTTP_ORIGIN="https://testserver").status_code, 302)

    def test_copie_dates_autonome_et_ancien_lien_integre(self):
        self.client.force_login(self.cible.utilisateur)
        url = reverse("copier_journee")
        self.assertContains(self.client.get(url, secure=True), 'aria-label="Navigation mobile"')
        # L'ancien paramètre d'intégration n'a plus d'effet : même page « Copie dates ».
        integree = self.client.get(url + "?integree=1", secure=True)
        self.assertContains(integree, "data-copie-dates")
        self.assertNotContains(integree, 'id="formulaire-copie"')
        self.assertContains(integree, 'aria-label="Navigation mobile"')
