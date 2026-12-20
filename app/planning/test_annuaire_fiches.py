from datetime import timedelta
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .autorisations import GROUPE_ADMINISTRATEURS
from .models import (
    CategorieQualification, Competence, CompetenceAgent, DemandeProfil, FonctionAgent, Grade, JournalAction,
    ProfilAgent, SecuriteCompte,
)
from .services.profil import modifier_photo


class AnnuaireFichesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.grade = Grade.objects.get(code="SAP1")
        cls.ordinaire = cls.agent("00010", "Robin")
        cls.collegue = cls.agent("00020", "Léger")
        cls.desactive = cls.agent("00030", "Désactivé", is_active=False)
        cls.technique = cls.agent("00040", "Technique", is_staff=True)
        cls.gestionnaire = cls.agent("00050", "Gestionnaire")
        cls.gestionnaire.utilisateur.groups.add(Group.objects.get(name=GROUPE_ADMINISTRATEURS))

    @classmethod
    def agent(cls, matricule, nom, **options):
        utilisateur = get_user_model().objects.create_user(
            username=matricule, last_name=nom, first_name="Camille",
            email=f"{matricule}@exemple.test", **options,
        )
        return ProfilAgent.objects.create(utilisateur=utilisateur, grade=cls.grade, telephone="+33 6 01 02 03 04")

    def setUp(self):
        self.client.force_login(self.ordinaire.utilisateur)
        self.annuaire = reverse("liste_agents")
        self.profil = reverse("mon_profil")
        self.fiche = reverse("modifier_agent", args=[self.collegue.pk])

    def get(self, url, data=None, **extra):
        return self.client.get(url, data=data, secure=True, **extra)

    def post(self, url, data):
        return self.client.post(url, data, secure=True)

    def autoriser(self, *droits):
        self.ordinaire.utilisateur.user_permissions.add(*Permission.objects.filter(
            content_type__app_label="planning", codename__in=droits,
        ))

    def test_annuaire_public_interne_et_fiche_sans_donnees_administratives(self):
        DemandeProfil.objects.create(
            demandeur=self.collegue.utilisateur, profil_origine=self.collegue.pk, nature="nom",
            operation="modifier", etat="refusee", proposee="Nom demandé privé",
        )
        reponse = self.get(self.annuaire, {"recherche": "leger"})
        self.assertEqual(reponse.context["profils"], [self.collegue])
        self.assertContains(reponse, "1 résultat")
        for reponse in (reponse, self.get(self.fiche)):
            self.assertContains(reponse, "00020")
            self.assertContains(reponse, 'href="tel:+33601020304"')
            self.assertContains(reponse, 'href="mailto:00020@exemple.test"')
            for prive in ('id="habilitations"', 'id="compte-securite"', "À activer", "Nom demandé privé"):
                self.assertNotContains(reponse, prive)
        for route in ("import_agents", "export_agents", "liste_habilitations", "demandes_a_traiter", "ajouter_agent"):
            url = reverse(route)
            self.assertNotContains(reponse, f'href="{url}"')
            self.assertEqual(self.get(url).status_code, 403)

    def test_invisibilite_avant_recherche_tri_compteur_et_acces_direct(self):
        fonction = FonctionAgent.objects.create(nom="Responsabilité hors annuaire")
        self.desactive.fonctions.add(fonction)
        for recherche in ("Désactivé", "00030", "00030@exemple.test", "Technique", "00040@exemple.test"):
            reponse = self.get(self.annuaire, {"desactives": "on", "recherche": recherche, "tri": "statut"})
            self.assertContains(reponse, "0 résultat")
            self.assertNotContains(reponse, 'name="desactives"')
            self.assertNotContains(reponse, 'value="statut"')
        self.assertContains(self.get(self.annuaire, {"fonction": fonction.pk, "desactives": "on"}), "0 résultat")
        for route in ("modifier_agent", "consulter_photo_agent"):
            for pk in (self.desactive.pk, self.technique.pk, 99999):
                for requete in ("", "?edition=identite", "?format=json"):
                    url = reverse(route, args=[pk]) + requete
                    self.assertEqual(self.get(url, HTTP_ACCEPT="application/json").status_code, 404)
                    self.assertEqual(self.client.head(url, secure=True).status_code, 404)

    def test_gestionnaires_et_visibilite_historique_des_desactives(self):
        self.autoriser("consulter_qualifications_agents", "add_competenceagent")
        url_fiche = reverse("modifier_agent", args=[self.desactive.pk])
        url_photo = reverse("consulter_photo_agent", args=[self.desactive.pk])
        self.assertNotIn(self.desactive, self.get(self.annuaire).context["profils"])
        self.assertIn(self.desactive, self.get(self.annuaire, {"desactives": "on"}).context["profils"])
        self.assertContains(self.get(self.annuaire, {"desactives": "on", "recherche": "00030@"}), "0 résultat")
        fiche = self.get(url_fiche)
        self.assertEqual(fiche.status_code, 200)
        self.assertNotContains(fiche, "00030@exemple.test")
        self.assertNotContains(fiche, 'id="compte-securite"')
        self.assertEqual(self.get(url_photo).status_code, 404)
        self.client.force_login(self.gestionnaire.utilisateur)
        self.assertNotIn(self.desactive, self.get(self.annuaire).context["profils"])
        self.assertIn(self.desactive, self.get(self.annuaire, {"desactives": "on"}).context["profils"])
        self.assertContains(self.get(url_fiche), "00030@exemple.test")
        self.assertContains(self.get(url_fiche), "Prévisualiser l’activation")
        self.assertNotIn(self.technique, self.get(self.annuaire, {"desactives": "on"}).context["profils"])

    def test_photos_privees_et_silhouette_apres_disparition_du_fichier(self):
        with TemporaryDirectory() as dossier, self.settings(DISPO_PHOTOS_DIR=dossier):
            octets = BytesIO()
            Image.new("RGB", (20, 20)).save(octets, format="PNG")
            for profil in (self.collegue, self.desactive):
                if profil == self.desactive:
                    profil.utilisateur.is_active = True
                    profil.utilisateur.save(update_fields=["is_active"])
                modifier_photo(profil.utilisateur_id, SimpleUploadedFile("fictive.png", octets.getvalue()))
                if profil == self.desactive:
                    profil.utilisateur.is_active = False
                    profil.utilisateur.save(update_fields=["is_active"])
            url = reverse("consulter_photo_agent", args=[self.collegue.pk])
            privee = reverse("consulter_photo_agent", args=[self.desactive.pk])
            self.assertContains(self.get(self.annuaire), f'src="{url}"', count=1)
            self.assertContains(self.get(self.annuaire), 'loading="lazy"')
            self.assertNotContains(self.get(self.annuaire), privee)
            reponse = self.get(url)
            self.assertEqual(reponse["Content-Type"], "image/jpeg")
            self.assertIn("no-store", reponse["Cache-Control"])
            self.assertTrue(b"".join(reponse.streaming_content).startswith(b"\xff\xd8"))
            entetes = self.client.head(url, secure=True)
            self.assertEqual(entetes.status_code, 200)
            self.assertEqual(b"".join(entetes.streaming_content), b"")
            self.assertEqual(self.get(privee).status_code, 404)
            self.client.force_login(self.gestionnaire.utilisateur)
            reponse = self.get(privee)
            self.assertEqual(reponse.status_code, 200)
            self.assertTrue(b"".join(reponse.streaming_content).startswith(b"\xff\xd8"))
            self.collegue.refresh_from_db()
            Path(dossier, self.collegue.photo).unlink()
            self.assertIn("planning/avatar", self.get(url).url)
            for chemin in (self.annuaire, self.fiche, url):
                self.assertTrue(Client().get(chemin, secure=True).url.startswith(reverse("login")))
            SecuriteCompte.objects.update_or_create(
                utilisateur=self.ordinaire.utilisateur, defaults={"changement_mot_de_passe_requis": True},
            )
            self.client.force_login(self.ordinaire.utilisateur)
            for chemin in (self.annuaire, self.fiche, url):
                self.assertRedirects(self.get(chemin), reverse("changer_mot_de_passe"), fetch_redirect_response=False)

    def test_fiche_partagee_qualifications_et_demandes(self):
        premier = CategorieQualification.objects.create(nom="Z premier", ordre=0, active=False)
        second = CategorieQualification.objects.create(nom="A second", ordre=1)
        CategorieQualification.objects.create(nom="Catégorie vide", ordre=2)
        reference = timezone.localdate()
        for code, categorie, debut, fin in (
            ("expiree-fictive", premier, reference - timedelta(days=100), reference - timedelta(days=1)),
            ("valide-fictive", premier, None, None),
            ("future-fictive", second, reference + timedelta(days=2), None),
            ("sans-categorie-fictive", None, None, None),
        ):
            competence = Competence.objects.create(nom=code, code=code, categorie=categorie)
            CompetenceAgent.objects.create(profil=self.collegue, competence=competence, date_validation=debut, date_expiration=fin)
        reponse = self.get(self.fiche)
        self.assertTemplateUsed(reponse, "planning/fiche_agent.html")
        self.assertEqual(list(reponse.context["rubriques"]), ["identite", "qualifications"])
        self.assertContains(reponse, 'href="#qualifications"')
        self.assertNotContains(reponse, "Catégorie vide")
        groupes = reponse.context["formations"]
        self.assertEqual([nom for nom, _ in groupes], ["Z premier (archivée)", "A second", "Sans catégorie"])
        self.assertEqual([ligne.code_etat for ligne in groupes[0][1]], ["expiree", "valide"])
        self.assertEqual(groupes[1][1][0].code_etat, "future")
        self.assertContains(reponse, (reference - timedelta(days=1)).strftime("%d/%m/%Y"))
        self.assertNotContains(self.get(self.annuaire), "expiree-fictive")
        mon_profil = self.get(self.profil)
        self.assertTemplateUsed(mon_profil, "planning/fiche_agent.html")
        self.assertNotContains(mon_profil, 'id="fonctions"')
        self.assertContains(mon_profil, reverse("nouvelle_demande_profil"))
        self.assertContains(mon_profil, reverse("changer_email_profil"))
        for nature in ("grade", "fonction", "qualification"):
            reponse = self.get(reverse("nouvelle_demande_profil"), {"nature": nature})
            self.assertRedirects(reponse, reverse("demander_profil", args=[nature]), fetch_redirect_response=False)
            self.assertEqual(self.get(reponse.url).status_code, 200)
        self.assertContains(mon_profil, 'id="mes-demandes"')
        self.assertContains(mon_profil, 'id="preferences"')

    def test_retour_conserve_les_filtres_et_la_ligne(self):
        fonction = FonctionAgent.objects.create(nom="Fictive")
        self.collegue.fonctions.add(fonction)
        reponse = self.get(self.annuaire, {"recherche": "Léger", "grade": self.grade.pk, "fonction": fonction.pk,
                                         "tri": "grade", "ordre": "desc"})
        self.assertEqual(reponse.context["profils"], [self.collegue])
        retour = reponse.context["retour_annuaire"]
        self.assertContains(reponse, self.fiche + retour)
        reponse = self.get(self.fiche + retour)
        self.assertIn("recherche=L%C3%A9ger", reponse.context["retour_annuaire"])
        self.assertIn("ordre=desc", reponse.context["retour_annuaire"])
        self.assertTrue(reponse.context["retour_annuaire"].endswith(f"#agent-{self.collegue.pk}"))
        self.assertTrue(self.get(self.fiche, {"retour": "//exemple.test"}).context["retour_annuaire"].startswith(self.annuaire))

    def test_actions_deleguees_par_la_navigation_et_habilitations_reservees(self):
        # C6.6-O03 : plus d'onglet « Mes responsabilités » ; les outils délégués restent dans la navigation.
        self.autoriser("consulter_agents", "attribuer_fonction", "traiter_demande_qualification")
        reponse = self.get(self.profil)
        self.assertNotContains(reponse, 'id="responsabilites"')
        self.assertNotContains(reponse, "Mes responsabilités")
        self.assertContains(reponse, f'href="{reverse("fonctions_collectives")}"')
        self.assertContains(reponse, f'href="{reverse("liste_agents")}"')
        self.assertContains(reponse, 'id="fonctions"')
        self.assertNotContains(reponse, "Traiter les demandes de qualifications")
        self.assertNotContains(reponse, "Administrer les fonctions")
        self.assertNotContains(reponse, 'id="habilitations"')
        self.assertEqual(self.get(reverse("droits_agent", args=[self.collegue.pk])).status_code, 403)
        self.client.force_login(self.gestionnaire.utilisateur)
        reponse = self.get(reverse("modifier_agent", args=[self.ordinaire.pk]))
        self.assertContains(reponse, 'id="habilitations"')
        self.assertContains(reponse, "Habilitation individuelle")
        self.assertContains(reponse, "Attribution individuelle sans effet")
        self.assertNotContains(reponse, "Création d’une permission Django")

    def test_modification_administrative_personnelle_liee_a_la_confirmation(self):
        url = self.profil + "?edition=identite"
        self.assertEqual(self.get(url).status_code, 403)
        self.assertEqual(self.post(url, {"nom": "Usurpation"}).status_code, 403)
        self.autoriser("consulter_agents", "modifier_agent")
        initial = self.get(url).context["empreinte"]
        donnees = {
            "nom": "Leroux", "prenom": "Camille", "matricule": "00010", "grade": self.grade.pk,
            "telephone": "0600000000", "empreinte": initial, "is_superuser": "on",
        }
        apercu = self.post(url, donnees)
        preuve = apercu.context["apercu"]["preuve"]
        self.assertContains(apercu, "Je confirme la modification de ma propre identité administrative")
        self.ordinaire.utilisateur.refresh_from_db()
        self.assertEqual(self.ordinaire.utilisateur.last_name, "Robin")
        confirmation = {**donnees, "mode": "confirmer", "confirmation_lot": preuve, "confirmation": "oui"}
        self.assertEqual(self.post(url, {**confirmation, "nom": "Altéré"}).status_code, 200)
        self.assertEqual(self.post(url, {**confirmation, "confirmation": ""}).status_code, 200)
        self.assertRedirects(self.post(url, confirmation), self.profil + "#identite", fetch_redirect_response=False)
        self.assertEqual(self.post(url, confirmation).status_code, 200)
        self.ordinaire.utilisateur.refresh_from_db()
        self.assertEqual(self.ordinaire.utilisateur.last_name, "Leroux")
        self.assertFalse(self.ordinaire.utilisateur.is_superuser)
        journal = JournalAction.objects.get(action="agent.modifier")
        self.assertTrue(journal.details["modification_personnelle"])
        self.assertEqual(journal.auteur_id, self.ordinaire.utilisateur_id)

    def test_crayon_propose_telephone_et_adresse_sans_second_formulaire(self):
        adresse = reverse("changer_email_profil")
        contexte = "?retour=recherche%3DRobin"
        page = self.get(self.profil + contexte)
        self.assertContains(page, "data-menu-secondaire", count=1)
        self.assertContains(page, f'href="{adresse}{contexte}#compte-securite"', count=1)
        self.assertContains(page, 'name="valeur"', count=1)
        self.assertNotContains(page, "Identité et téléphone")
        self.assertContains(self.get(adresse + contexte), 'name="securite-personnelle" open', count=1)

        # La fiche d'un autre agent garde son crayon direct et n'ouvre aucun changement d'adresse.
        self.client.force_login(self.gestionnaire.utilisateur)
        autre = self.get(self.fiche)
        self.assertContains(autre, 'aria-label="Modifier l’identité"', count=1)
        self.assertNotContains(autre, "data-menu-secondaire")
        self.assertNotContains(autre, adresse)
        self.assertContains(self.get(self.profil), "Identité et téléphone", count=1)

    def test_menu_annuaire_selon_les_habilitations(self):
        ajouter, exporter = reverse("ajouter_agent"), reverse("export_agents")
        entree = 'class="dispo-entree-menu" href="{}"'.format
        page = self.get(self.annuaire)
        self.assertContains(page, 'id="menu-annuaire" hidden')
        self.assertNotContains(page, entree(ajouter))
        self.assertNotContains(page, entree(exporter))
        self.client.force_login(self.gestionnaire.utilisateur)
        page = self.get(self.annuaire)
        self.assertNotContains(page, 'id="menu-annuaire" hidden')
        self.assertContains(page, entree(ajouter), count=1)
        self.assertContains(page, entree(exporter), count=1)
        self.assertContains(page, 'name="grade"', count=1)

    def test_crayon_unique_et_telephone_personnel_dans_identite(self):
        contexte = "?retour=recherche%3DRobin"
        consultation = self.get(self.profil + contexte)
        edition = self.profil + contexte + "&edition=telephone#identite"
        self.assertContains(consultation, 'aria-label="Modifier l’identité"', count=1)
        self.assertContains(consultation, 'aria-label="Gérer ma photo"', count=1)
        self.assertContains(consultation, f'href="{edition.replace("&", "&amp;")}"')
        self.assertNotContains(consultation, 'name="telephone"')
        self.assertNotContains(self.get(self.fiche), 'aria-label="Modifier l’identité"')

        page = self.get(edition)
        self.assertContains(page, 'name="telephone"', count=1)
        for champ in ("nom", "prenom", "matricule", "grade"):
            self.assertNotContains(page, f'name="{champ}"')
        telephone = reverse("telephone_personnel") + contexte
        erreur = self.post(telephone, {"telephone": "0" * 31, "nom": "Usurpation"})
        self.assertContains(erreur, "30 caractères")
        self.assertEqual(erreur.context["rubrique"], "identite")
        self.assertContains(erreur, 'name="telephone"', count=1)

        self.client.force_login(self.gestionnaire.utilisateur)
        page = self.get(self.profil + contexte + "&edition=identite")
        self.assertContains(page, 'name="matricule"', count=1)
        self.assertContains(page, 'name="grade"', count=1)
        self.assertContains(page, 'name="telephone"', count=1)
        self.assertRedirects(self.post(telephone, {"telephone": "0612345678"}), self.profil + contexte + "#identite",
                             fetch_redirect_response=False)
        self.gestionnaire.refresh_from_db()
        self.assertEqual(self.gestionnaire.telephone, "0612345678")
        self.assertTrue(JournalAction.objects.filter(action="profil.telephone", objet_id=self.gestionnaire.pk).exists())
        self.assertFalse(JournalAction.objects.filter(action="agent.modifier").exists())

    def test_fonctions_individuelles_lot_confirmation_retraits_et_reprise(self):
        ancien = FonctionAgent.objects.create(nom="Ancienne", active=False)
        cachee = FonctionAgent.objects.create(nom="Autre archivée", active=False)
        nouvelles = [FonctionAgent.objects.create(nom=nom) for nom in ("Première", "Seconde")]
        self.ordinaire.fonctions.add(ancien)
        url = self.profil + "?edition=fonctions"
        self.autoriser("consulter_agents", "attribuer_fonction", "retirer_fonction")
        page = self.get(url)
        self.assertContains(page, ancien.nom)
        self.assertNotContains(page, cachee.nom)
        selection = {"attribuer": [f.pk for f in nouvelles], "retirer": [ancien.pk]}
        self.assertTrue(self.post(url, {"attribuer": [cachee.pk]}).context["formulaire"].errors)
        brouillon = self.post(url, selection).context["apercu"]
        self.assertEqual(list(self.ordinaire.fonctions.all()), [ancien])
        corrige = self.post(url, {"mode": "corriger", "confirmation_lot": brouillon["preuve"]})
        self.assertEqual(set(corrige.context["formulaire"]["attribuer"].value()), {str(f.pk) for f in nouvelles})
        brouillon = self.post(url, selection).context["apercu"]
        confirmation = {
            "mode": "confirmer", "confirmation": "oui", "confirmation_personnelle": "oui",
            "confirmation_lot": brouillon["preuve"], "confirmation_retraits": "oui",
        }
        self.assertEqual(self.post(self.fiche + "?edition=fonctions", confirmation).status_code, 403)
        self.post(url, {**confirmation, "confirmation_retraits": ""})
        self.assertEqual(list(self.ordinaire.fonctions.all()), [ancien])
        self.assertRedirects(self.post(url, confirmation), self.profil + "#fonctions", fetch_redirect_response=False)
        self.assertCountEqual(self.ordinaire.fonctions.all(), nouvelles)
        self.assertEqual(JournalAction.objects.filter(action__startswith="fonction.",
                         details__modification_personnelle=True).count(), 3)
        self.post(url, confirmation)
        self.assertEqual(JournalAction.objects.filter(action__startswith="fonction.").count(), 3)

    def test_matricule_modifie_en_fiche_revoque_les_sessions_et_conserve_les_zeros(self):
        collegue = Client()
        collegue.force_login(self.collegue.utilisateur)
        self.client.force_login(self.gestionnaire.utilisateur)
        url = self.fiche + "?edition=identite"
        initial = self.get(url).context["empreinte"]
        donnees = {
            "nom": "Léger", "prenom": "Camille", "matricule": "00021", "grade": self.grade.pk,
            "telephone": self.collegue.telephone, "empreinte": initial,
        }
        apercu = self.post(url, donnees)
        self.assertContains(apercu, "00021")
        self.assertEqual(self.post(url, {
            **donnees, "mode": "confirmer", "confirmation": "oui",
            "confirmation_lot": apercu.context["apercu"]["preuve"],
        }).status_code, 302)
        self.collegue.utilisateur.refresh_from_db()
        self.assertEqual(self.collegue.utilisateur.username, "00021")
        self.assertTrue(collegue.get(self.annuaire, secure=True).url.startswith(reverse("login")))


    def test_fragment_annuaire_filtre_et_liens_canoniques(self):
        fragment = {"HTTP_X_DISPO_RESULTATS": "1"}
        reponse = self.get(self.annuaire, {"recherche": "camille   LEGER"}, **fragment)
        self.assertEqual(reponse["X-Dispo-Resultats"], "1")
        self.assertIn("X-Dispo-Resultats", reponse["Vary"])
        self.assertIn("no-store", reponse["Cache-Control"])
        self.assertNotContains(reponse, "<!DOCTYPE")
        self.assertContains(reponse, f'href="{self.fiche}?retour=', count=2)
        self.assertContains(reponse, "00020@exemple.test")
        self.assertContains(reponse, "+33 6 01 02 03 04")
        self.assertContains(self.get(self.annuaire, {"recherche": "léger camille"}, **fragment), "1 résultat")
        for recherche in ("00030", "00040", "Désactivé"):
            reponse = self.get(self.annuaire, {"recherche": recherche, "desactives": "on"}, **fragment)
            self.assertContains(reponse, "0 résultat")
            self.assertNotContains(reponse, "exemple.test")
        reponse = self.get(self.annuaire, {"recherche": "Robin"})
        self.assertContains(reponse, f'href="{self.profil}?retour=recherche%3DRobin"', count=2)
        self.client.logout()
        reponse = self.get(self.annuaire, **fragment)
        self.assertEqual(reponse.status_code, 302)
        self.assertNotIn("X-Dispo-Resultats", reponse)

    def test_fiche_personnelle_canonique_anciennes_routes_et_confirmation(self):
        self.client.force_login(self.gestionnaire.utilisateur)
        pk = self.gestionnaire.pk
        ancienne = reverse("modifier_agent", args=[pk])
        contexte = "?retour=recherche%3DGestionnaire"
        self.assertRedirects(self.get(ancienne + contexte), self.profil + contexte, fetch_redirect_response=False)
        self.assertEqual(
            self.get(self.profil + contexte).context["rubriques"], self.get(self.profil).context["rubriques"],
        )
        self.assertNotContains(self.get(self.profil), "Retour à l’annuaire")
        self.assertContains(self.get(self.profil + contexte), f"/agents/?recherche=Gestionnaire#agent-{pk}")
        for route, rubrique in (("qualifications_agent", "qualifications"), ("droits_agent", "habilitations")):
            url = reverse(route, args=[pk]) + contexte
            destination = self.profil + contexte + f"&edition={rubrique}#{rubrique}"
            self.assertRedirects(self.get(url), destination, fetch_redirect_response=False)
            self.assertEqual(self.get(destination).status_code, 200)
        ancienne += contexte
        editer = self.profil + contexte + "&edition=identite"
        preuve_initiale = self.get(editer).context["empreinte"]
        donnees = {
            "nom": "Autre nom", "prenom": "Camille", "matricule": "00050",
            "grade": self.grade.pk, "telephone": "0600000000", "empreinte": preuve_initiale,
        }
        page = self.post(ancienne, donnees)
        self.assertContains(page, "Je confirme la modification de ma propre identité administrative")
        self.assertNotContains(page, 'name="telephone"')
        confirmation = {
            **donnees, "mode": "confirmer", "confirmation": "oui",
            "confirmation_lot": page.context["apercu"]["preuve"],
        }
        self.assertRedirects(self.post(ancienne, confirmation), self.profil + contexte + "#identite", fetch_redirect_response=False)
        self.gestionnaire.refresh_from_db()
        self.assertEqual(self.gestionnaire.telephone, "+33 6 01 02 03 04")
        donnees.update(nom="Gestionnaire", empreinte=self.get(editer).context["empreinte"])
        preuve_retour = self.post(editer, donnees).context["apercu"]["preuve"]
        self.assertEqual(self.post(editer, {
            **donnees, "mode": "confirmer", "confirmation": "oui", "confirmation_lot": preuve_retour,
        }).status_code, 302)
        rejeu = self.post(ancienne, confirmation)
        self.assertContains(rejeu, "Les données ont changé")
        self.assertEqual(JournalAction.objects.filter(action="agent.modifier").count(), 2)

    def test_navigation_des_outils_selon_les_droits(self):
        cas = (
            (("consulter_agents", "attribuer_fonction"), "fonctions_collectives"),
            (("consulter_qualifications_agents", "add_competenceagent"), "qualifications_collectives"),
            (("consulter_agents", "importer_agents"), "import_agents"),
            (("consulter_agents", "exporter_agents"), "export_agents"),
        )
        for droits, destination in cas:
            with self.subTest(destination=destination):
                self.ordinaire.utilisateur.user_permissions.clear()
                self.autoriser(*droits)
                self.assertContains(self.get(self.annuaire), f'href="{reverse(destination)}"')
                self.assertEqual(self.get(reverse(destination)).status_code, 200)
        self.autoriser("consulter_qualifications_agents", "add_competenceagent", "attribuer_fonction")
        matrice = self.get(reverse("qualifications_collectives"))
        self.assertContains(matrice, f'href="{reverse("fonctions_collectives")}"')
