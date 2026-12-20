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
    charger_situations_demandes, contexte_element, creer_demande_groupee, decider_element,
    demandes_avec_elements, droits_demandes, etat_cloture,
)


def decision_unitaire(demande, auteur, *, decision="accepte", motif="", confirmer_personnel=False):
    """Décide chaque élément encore en attente, un par un, par le service (C6-O06)."""
    resultat = None
    elements = list(demande.elements.filter(decision="")) or list(demande.elements.all()[:1])
    if not elements:
        # Dossier sans élément (identité, adresse e-mail) : le service doit le refuser.
        return decider_element(auteur_id=auteur.pk, identifiant=demande.pk, element_id=None, decision=decision,
                               motif=motif, revision="", confirmer_personnel=confirmer_personnel)
    for element in elements:
        demande = demandes_avec_elements(DemandeProfil.objects).get(pk=demande.pk)
        element = next(e for e in demande.elements.all() if e.pk == element.pk)
        revision = (contexte_element(demande, element, droits_demandes(auteur),
                                     charger_situations_demandes([demande])[element.pk])
                    if demande.etat == DemandeProfil.Etat.ATTENTE else "")
        resultat, _ = decider_element(
            auteur_id=auteur.pk, identifiant=demande.pk, element_id=element.pk, decision=decision,
            motif=motif, revision=revision, confirmer_personnel=confirmer_personnel,
        )
    return resultat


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

    def creer(self, nature="fonction", propositions=None, commentaire=""):
        return creer_demande_groupee(
            auteur_id=self.agent.pk, nature=nature,
            propositions=propositions if propositions is not None else [
                {"operation": "attribuer", "valeur": self.fonction_a.pk},
                {"operation": "attribuer", "valeur": self.fonction_b.pk},
            ],
            commentaire=commentaire,
        )

    def get(self, url, data=None, client=None):
        return (client or self.client).get(url, data, secure=True)

    def post(self, url, data=None, client=None):
        return (client or self.client).post(url, data, secure=True)

    def route(self, demande):
        return reverse("traiter_demande_profil", args=[demande.pk])

    @staticmethod
    def ligne(reponse, element):
        for carte in reponse.context["cartes_agents"]:
            for candidat in (e for demande in carte["dossiers"] for e in demande.elements_presentes):
                if candidat.pk == element.pk:
                    return candidat
        raise AssertionError("Élément absent de la page.")

    def preparer(self, demande, element, decision="accepte", *, preuve=None, client=None):
        if preuve is None:
            preuve = self.ligne(self.get(self.route(demande), client=client), element).preuve
        return self.post(self.route(demande), {
            "action": "preparer", "element": element.pk, "decision": decision, "preuve": preuve,
        }, client=client)

    def confirmer(self, demande, element, preparation, client=None, **champs):
        return self.post(self.route(demande), {
            "action": "confirmer", "element": element.pk, "confirmation": "oui",
            "preuve": self.ligne(preparation, element).confirmation["preuve"], **champs,
        }, client=client)

    def decider(self, demande, element, decision="accepte", motif=""):
        return self.confirmer(demande, element, self.preparer(demande, element, decision), motif=motif)

    def test_creation_limitee_et_parcours_email_separe(self):
        self.client.force_login(self.agent)
        for nature in ("nom", "prenom", "matricule", "email"):
            with self.subTest(nature=nature):
                route = reverse("demander_profil", args=[nature])
                self.assertEqual(self.get(route).status_code, 404)
                self.assertEqual(self.post(route, {"valeur": "Fictif"}).status_code, 404)
        self.assertContains(self.get(reverse("changer_email_profil")), "Mot de passe actuel")
        self.assertFalse(DemandeProfil.objects.exists())

    def test_depot_mixte_justification_par_element_et_annulation_entiere(self):
        self.client.force_login(self.agent)
        self.profil.fonctions.add(self.fonction_b)
        route = reverse("demander_profil", args=["fonction"])
        formulaire = self.get(route)
        self.assertNotContains(formulaire, 'name="commentaire"')
        self.assertContains(formulaire, f'name="justification_{self.fonction_a.pk}"')
        donnees = {
            f"operation_{self.fonction_a.pk}": "attribuer", f"operation_{self.fonction_b.pk}": "retirer",
            f"justification_{self.fonction_a.pk}": "Justification fictive",
        }
        self.assertEqual(self.post(route, donnees).status_code, 302)
        demande = DemandeProfil.objects.get()
        self.assertEqual(demande.commentaire, "")
        self.assertEqual(dict(demande.elements.values_list("reference", "justification")),
                         {self.fonction_a.pk: "Justification fictive", self.fonction_b.pk: ""})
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

    def test_traitement_partiel_puis_cloture_et_rejeu(self):
        demande = self.creer()
        premier, second = list(demande.elements.all())
        self.client.force_login(self.admin)
        liste = self.get(reverse("demandes_a_traiter"))
        self.assertEqual(liste.context["dispo_compteur_demandes"], 2)
        self.assertContains(liste, "2 éléments à traiter")
        self.assertNotContains(liste, "Tout accepter")
        # Premier élément accepté : la demande reste en attente et le second reste réservé.
        preparation = self.preparer(demande, premier)
        self.assertContains(preparation, "Confirmer l’acceptation")
        self.assertFalse(self.profil.fonctions.exists())
        self.assertEqual(self.confirmer(demande, premier, preparation).status_code, 302)
        demande.refresh_from_db()
        premier.refresh_from_db()
        self.assertEqual(demande.etat, "attente")
        self.assertEqual((premier.decision, premier.validateur, premier.reserve_pour), ("accepte", self.admin, None))
        self.assertIsNotNone(premier.traite_le)
        self.assertTrue(premier.bilan["applique"])
        self.assertTrue(demande.elements.filter(pk=second.pk, reserve_pour=self.agent.pk).exists())
        liste = self.get(reverse("demandes_a_traiter"))
        self.assertEqual(liste.context["dispo_compteur_demandes"], 1)
        self.assertContains(liste, "1 élément à traiter")
        # Élément décidé dans un dossier encore ouvert : situation au dépôt, pas la situation déjà modifiée.
        self.assertNotRegex(liste.content.decode(), r"Attribuée\s*<span aria-hidden=\"true\">→")
        journal = JournalAction.objects.get(action="demande_profil.element.accepte")
        self.assertEqual((int(journal.objet_id), journal.details["element_demande_id"]), (demande.pk, premier.pk))
        # Rejeu de la confirmation : refusé, aucune seconde écriture.
        self.assertEqual(self.confirmer(demande, premier, preparation).status_code, 409)
        self.assertEqual(JournalAction.objects.filter(action="fonction.attribuer").count(), 1)
        # Refus : motif obligatoire, puis clôture de la demande.
        preparation = self.preparer(demande, second, "refuse")
        self.assertContains(self.confirmer(demande, second, preparation), "Indiquez le motif du refus.", status_code=409)
        self.assertEqual(self.confirmer(demande, second, preparation, motif="Motif fictif").status_code, 302)
        demande.refresh_from_db()
        second.refresh_from_db()
        self.assertEqual((demande.etat, second.decision, second.motif), ("partielle", "refuse", "Motif fictif"))
        self.assertFalse(second.bilan["applique"])
        self.assertEqual(list(self.profil.fonctions.all()), [self.fonction_a])
        self.assertEqual(JournalAction.objects.get(action="fonction.attribuer").details["element_demande_id"], premier.pk)
        cloture = JournalAction.objects.get(action="demande_profil.partielle")
        self.assertEqual([ligne["id"] for ligne in cloture.details["elements"]], [premier.pk, second.pk])
        self.assertEqual(JournalAction.objects.filter(action__startswith="demande_profil.element.").count(), 2)
        self.assertEqual(self.get(reverse("demandes_a_traiter")).context["dispo_compteur_demandes"], 0)
        historique = self.get(reverse("demandes_a_traiter"), {"etat": "partielle", "agent": self.fonction_a.nom})
        self.assertContains(historique, "Accepté")
        self.assertContains(historique, "Motif fictif")

    def test_classement_sans_suite_sans_ecriture_metier(self):
        demande = self.creer()
        premier, second = list(demande.elements.all())
        self.client.force_login(self.admin)
        # Toujours d'actualité : pas de classement possible, même forgé.
        self.assertNotContains(self.get(self.route(demande)), "Classer sans suite")
        self.assertContains(self.preparer(demande, premier, "classe"), "réservé aux demandes devenues sans objet",
                            status_code=409)
        # Devenu sans objet : classement proposé, motif prérempli et modifiable.
        self.profil.fonctions.add(self.fonction_a)
        revision_avant = list(self.profil.fonctions.values_list("pk", flat=True))
        self.assertContains(self.get(self.route(demande)), "Classer sans suite")
        preparation = self.preparer(demande, premier, "classe")
        self.assertEqual(self.ligne(preparation, premier).confirmation["motif"], "La situation demandée est déjà officielle.")
        self.assertContains(preparation, "Aucune donnée de l’agent ne sera modifiée.")
        self.assertContains(self.confirmer(demande, premier, preparation, motif=" "),
                            "Indiquez le motif du classement sans suite.", status_code=409)
        self.assertEqual(self.confirmer(demande, premier, preparation, motif="Déjà attribuée en séance").status_code, 302)
        premier.refresh_from_db()
        self.assertEqual((premier.decision, premier.motif, premier.validateur), ("classe", "Déjà attribuée en séance", self.admin))
        self.assertFalse(premier.bilan["applique"])
        self.assertEqual(list(self.profil.fonctions.values_list("pk", flat=True)), revision_avant)
        self.assertFalse(JournalAction.objects.filter(action="fonction.attribuer").exists())
        self.assertTrue(JournalAction.objects.filter(action="demande_profil.element.classe").exists())
        self.assertEqual(self.get(reverse("demandes_a_traiter")).context["dispo_compteur_demandes"], 1)
        # Refus et classement : ni acceptée ni refusée.
        self.assertEqual(self.decider(demande, second, "refuse", "Motif fictif").status_code, 302)
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "cloturee")
        self.client.force_login(self.agent)
        mes_demandes = self.get(reverse("mon_profil"), {"rubrique": "mes-demandes"})
        self.assertContains(mes_demandes, "Classé sans suite")
        self.assertContains(mes_demandes, "Déjà attribuée en séance")
        self.assertContains(mes_demandes, "Aucune modification de vos données.")

    def test_etat_de_cloture_ne_confond_pas_classement_refus_et_acceptation(self):
        cas = {
            ("accepte", "accepte"): "acceptee",
            ("accepte", "refuse"): "partielle",
            ("accepte", "classe"): "partielle",
            ("refuse", "refuse"): "refusee",
            ("classe", "classe"): "classee",
            ("refuse", "classe"): "cloturee",
            ("accepte", "refuse", "classe"): "partielle",
        }
        for decisions, etat in cas.items():
            with self.subTest(decisions=decisions):
                self.assertEqual(etat_cloture(list(decisions)), etat)

    def test_tous_classes_donne_une_demande_classee(self):
        demande = self.creer("fonction", [{"operation": "attribuer", "valeur": self.fonction_a.pk}])
        FonctionAgent.objects.filter(pk=self.fonction_a.pk).update(active=False)
        decision_unitaire(demande, self.admin, decision="classe", motif="Référence archivée")
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "classee")
        self.assertTrue(JournalAction.objects.filter(action="demande_profil.classee").exists())

    def test_element_deja_satisfait_et_aucune_attribution_de_profil(self):
        groupe = Group.objects.create(name="Profil fictif proposé")
        self.fonction_b.profil_habilitation = ProfilHabilitation.objects.create(groupe=groupe, nom=groupe.name)
        self.fonction_b.save(update_fields=["profil_habilitation"])
        demande = self.creer()
        premier, second = list(demande.elements.all())
        self.profil.fonctions.add(self.fonction_a)
        self.client.force_login(self.admin)
        self.assertContains(self.get(self.route(demande)), "déjà officielle")
        for element in (premier, second):
            self.assertEqual(self.decider(demande, element).status_code, 302)
        premier.refresh_from_db()
        self.assertTrue(premier.bilan["deja_satisfait"])
        self.assertFalse(premier.bilan["applique"])
        self.assertEqual(JournalAction.objects.filter(action="fonction.attribuer").count(), 1)
        self.assertFalse(self.agent.groups.exists())

    def test_aba_grade_avant_et_apres_apercu(self):
        demande = self.creer("grade", [{"operation": "modifier", "valeur": self.grade_b.pk}])
        element = demande.elements.get()
        self.client.force_login(self.admin)
        initial = self.ligne(self.get(self.route(demande)), element).preuve

        def modifier_et_retablir():
            ProfilAgent.objects.filter(pk=self.profil.pk).update(grade=self.grade_a)
            ProfilAgent.objects.filter(pk=self.profil.pk).update(grade=None)

        modifier_et_retablir()
        self.assertContains(self.preparer(demande, element, preuve=initial), "nouvel aperçu", status_code=409)
        preparation = self.preparer(demande, element)
        modifier_et_retablir()
        self.assertContains(self.confirmer(demande, element, preparation), "nouvel aperçu", status_code=409)
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "attente")
        self.assertEqual(self.decider(demande, element).status_code, 302)

    def test_aba_qualification_recree_et_fonction_retiree(self):
        attribution = CompetenceAgent.objects.create(profil=self.profil, competence=self.qual_a)
        cle_attribution = attribution.pk
        qual = self.creer("qualification", [{"operation": "retirer", "valeur": self.qual_a.pk}])
        fonction = self.creer()
        self.client.force_login(self.admin)
        cibles = [(qual, qual.elements.get()), (fonction, fonction.elements.first())]
        preparations = [self.preparer(demande, element) for demande, element in cibles]
        attribution.delete()
        CompetenceAgent.objects.create(pk=cle_attribution, profil=self.profil, competence=self.qual_a)
        self.profil.fonctions.add(self.fonction_a)
        self.profil.fonctions.remove(self.fonction_a)
        for (demande, element), preparation in zip(cibles, preparations):
            self.assertContains(self.confirmer(demande, element, preparation), "nouvel aperçu", status_code=409)
            demande.refresh_from_db()
            self.assertEqual(demande.etat, "attente")

    def test_echec_d_application_annule_decision_et_journal(self):
        demande = self.creer()
        premier = demande.elements.first()
        self.client.force_login(self.admin)
        preparation = self.preparer(demande, premier)
        with patch("planning.services.demandes_profil.appliquer_proposition", side_effect=RuntimeError("Échec fictif")):
            with self.assertRaisesMessage(RuntimeError, "Échec fictif"):
                self.confirmer(demande, premier, preparation)
        self.assertFalse(self.profil.fonctions.exists())
        self.assertFalse(JournalAction.objects.filter(action__startswith="demande_profil.element.").exists())
        self.assertFalse(demande.elements.exclude(decision="").exists())
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "attente")

    def test_perte_droit_et_csrf(self):
        demande = self.creer()
        element = demande.elements.first()
        delegue = get_user_model().objects.create_user("00072")
        self.permission(delegue, cat.CONSULTER, cat.DEMANDE_FONCTION, cat.FONCTION_AJOUT)
        self.client.force_login(delegue)
        preparation = self.preparer(demande, element)
        self.assertContains(preparation, "Confirmer l’acceptation")
        permission = Permission.objects.get(content_type__app_label="planning", codename="attribuer_fonction")
        delegue.user_permissions.remove(permission)
        self.assertEqual(self.confirmer(demande, element, preparation).status_code, 403)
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
        self.assertEqual(self.post(self.route(demande), {"action": "preparer"}).status_code, 404)
        liste = self.get(reverse("demandes_a_traiter"))
        self.assertEqual(liste.context["dispo_compteur_demandes"], 0)
        self.assertEqual(liste.context["nombre_elements_attente"], 0)
        self.permission(delegue, cat.FONCTION_RETRAIT)
        self.assertEqual(self.get(self.route(demande)).context["dispo_compteur_demandes"], 2)

    def test_archivage_apres_preparation_exige_une_nouvelle_decision(self):
        demande = self.creer()
        premier, second = list(demande.elements.all())
        self.client.force_login(self.admin)
        preparation = self.preparer(demande, premier)
        FonctionAgent.objects.filter(pk=self.fonction_a.pk).update(active=False)
        self.assertContains(self.confirmer(demande, premier, preparation), "nouvel aperçu", status_code=409)
        page = self.get(self.route(demande))
        self.assertContains(page, "La référence est archivée.")
        self.assertFalse(self.ligne(page, premier).acceptable)
        self.assertContains(self.preparer(demande, premier), "Acceptation impossible", status_code=409)
        self.assertEqual(self.decider(demande, premier, "refuse", "Référence archivée").status_code, 302)
        self.assertEqual(self.decider(demande, second).status_code, 302)
        premier.refresh_from_db()
        second.refresh_from_db()
        self.assertFalse(premier.bilan["applique"])
        self.assertTrue(second.bilan["applique"])

    def test_decisions_forgees_et_preuves_expirees_ou_transferees(self):
        demande = self.creer()
        premier, second = list(demande.elements.all())
        autre = self.creer(propositions=[{"operation": "attribuer", "valeur": FonctionAgent.objects.create(nom="Autre").pk}])
        self.client.force_login(self.admin)
        page = self.get(self.route(demande))
        preuve_premier = self.ligne(page, premier).preuve
        base = {"action": "preparer", "element": premier.pk, "preuve": preuve_premier}
        self.assertContains(self.post(self.route(demande), {**base, "decision": "valider"}), "décision explicite",
                            status_code=409)
        # Preuve d'un élément utilisée pour un autre, élément d'une autre demande.
        self.assertContains(self.post(self.route(demande), {**base, "element": second.pk, "decision": "accepte"}),
                            "nouvel aperçu", status_code=409)
        self.assertContains(self.post(self.route(demande), {**base, "element": autre.elements.get().pk,
                                                            "decision": "accepte"}),
                            "Élément introuvable", status_code=409)
        preparation = self.preparer(demande, premier)
        autre_session = Client()
        autre_session.force_login(self.admin)
        self.assertEqual(self.confirmer(demande, premier, preparation, client=autre_session).status_code, 409)
        self.assertEqual(self.confirmer(demande, premier, preparation, confirmation="").status_code, 409)
        with patch("django.core.signing.time.time", return_value=(timezone.now() + timedelta(hours=1)).timestamp()):
            self.assertEqual(self.confirmer(demande, premier, preparation).status_code, 409)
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
        for element in demande.elements.all():
            self.assertEqual(self.decider(demande, element).status_code, 302)
        affectation.refresh_from_db()
        self.assertEqual(affectation.date_expiration.isoformat(), "2027-01-19")
        self.assertEqual(self.profil.attributions_competences.get(competence=self.qual_b).date_validation.isoformat(),
                         "2026-05-01")

    def test_commentaires_historiques_conserves_en_lecture(self):
        demande = self.creer(commentaire="Commentaire fictif d’un ancien dossier")
        DemandeProfil.objects.filter(pk=demande.pk).update(commentaire_decision="Décision fictive ancienne")
        self.client.force_login(self.admin)
        page = self.get(reverse("demandes_a_traiter"))
        self.assertContains(page, "Commentaire fictif d’un ancien dossier")
        decision_unitaire(demande, self.admin)
        historique = self.get(reverse("demandes_a_traiter"))
        self.assertContains(historique, "Commentaire fictif d’un ancien dossier", count=1)
        self.assertContains(historique, "Décision fictive ancienne", count=1)

    def liste_post(self, donnees, *, filtres="", partielle=False):
        url = reverse("demandes_a_traiter") + (f"?{filtres}" if filtres else "")
        entetes = {"HTTP_X_DISPO_RESULTATS": "1"} if partielle else {}
        return self.client.post(url, donnees, secure=True, **entetes)

    def test_decisions_depuis_la_liste_sans_page_de_detail(self):
        """C6.6-O02 : préparer, annuler et confirmer depuis la liste, filtres conservés, sans détour par le détail."""
        demande = self.creer()
        premier, second = list(demande.elements.all())
        self.client.force_login(self.admin)
        filtres = "agent=00051&nature=fonction"
        liste = reverse("demandes_a_traiter")
        page = self.get(liste, {"agent": "00051", "nature": "fonction"})
        filtres_html = filtres.replace("&", "&amp;")
        self.assertContains(page, f'action="{liste}?{filtres_html}#element-{premier.pk}"')
        self.assertContains(page, f'name="demande" value="{demande.pk}"')
        preuve = self.ligne(page, premier).preuve
        preparation = self.liste_post({"action": "preparer", "demande": demande.pk, "element": premier.pk,
                                       "decision": "accepte", "preuve": preuve}, filtres=filtres)
        self.assertEqual(preparation.status_code, 200)
        self.assertTemplateUsed(preparation, "planning/demandes_a_traiter.html")
        self.assertIsNone(preparation.context["demande_selectionnee"])
        self.assertEqual(preparation.context["agent_filtre"], "00051")
        self.assertContains(preparation, "Confirmer l’acceptation")
        self.assertContains(preparation, f'data-annuler-decision href="{liste}?{filtres_html}#element-{premier.pk}"')
        # Sans script : redirection vers la liste filtrée, à la carte de l'agent.
        confirmation = self.liste_post({"action": "confirmer", "demande": demande.pk, "element": premier.pk,
                                        "confirmation": "oui",
                                        "preuve": self.ligne(preparation, premier).confirmation["preuve"]},
                                       filtres=filtres)
        self.assertRedirects(confirmation, f"{liste}?{filtres}#agent-{self.agent.pk}", fetch_redirect_response=False)
        # Avec script : zone des résultats seule, compteurs et historique actualisés, sans redirection.
        preparation = self.liste_post({"action": "preparer", "demande": demande.pk, "element": second.pk,
                                       "decision": "refuse", "preuve": self.ligne(self.get(liste), second).preuve},
                                      partielle=True)
        self.assertEqual(preparation["X-Dispo-Resultats"], "1")
        self.assertNotContains(preparation, "<html")
        self.assertContains(preparation, "Motif du refus")
        confirmation = self.liste_post({"action": "confirmer", "demande": demande.pk, "element": second.pk,
                                        "confirmation": "oui", "motif": "Motif fictif",
                                        "preuve": self.ligne(preparation, second).confirmation["preuve"]},
                                       partielle=True)
        self.assertEqual(confirmation.status_code, 200)
        self.assertEqual(confirmation["X-Dispo-Resultats"], "1")
        self.assertContains(confirmation, "Appui fictif · Refusé.")
        self.assertContains(confirmation, "0 éléments à traiter")
        self.assertContains(confirmation, 'data-total-demandes="0"')
        self.assertContains(confirmation, "Motif fictif")
        demande.refresh_from_db()
        self.assertEqual(demande.etat, "partielle")
        # Rejeu de la même confirmation par la liste : refusé, aucune seconde écriture.
        rejeu = self.liste_post({"action": "confirmer", "demande": demande.pk, "element": second.pk,
                                 "confirmation": "oui", "motif": "Rejeu",
                                 "preuve": self.ligne(preparation, second).confirmation["preuve"]}, partielle=True)
        self.assertEqual(rejeu.status_code, 409)
        self.assertContains(rejeu, "Cette demande a déjà été traitée.", status_code=409)
        self.assertEqual(JournalAction.objects.filter(action__startswith="demande_profil.element.").count(), 2)

    def test_liste_refuse_demande_invalide_ou_hors_perimetre(self):
        demande = self.creer()
        self.client.force_login(self.admin)
        self.assertEqual(self.liste_post({"action": "preparer", "demande": "x"}).status_code, 409)
        self.assertEqual(self.liste_post({"action": "preparer", "demande": 99999}).status_code, 404)
        delegue = get_user_model().objects.create_user("00072")
        self.permission(delegue, cat.CONSULTER_QUALIFICATIONS, cat.DEMANDE_QUALIFICATION, cat.QUALIFICATION_AJOUT)
        self.client.force_login(delegue)
        self.assertEqual(self.liste_post({"action": "preparer", "demande": demande.pk}).status_code, 404)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.admin)
        self.assertEqual(client.post(reverse("demandes_a_traiter"), {"demande": demande.pk}, secure=True).status_code,
                         403)

    def test_une_carte_par_agent_et_dossiers_distincts(self):
        fonction = self.creer()
        qualification = self.creer("qualification", [{"operation": "attribuer", "valeur": self.qual_a.pk}])
        self.client.force_login(self.admin)
        page = self.get(reverse("demandes_a_traiter"))
        self.assertEqual(len(page.context["cartes_agents"]), 1)
        self.assertEqual([d.pk for d in page.context["cartes_agents"][0]["dossiers"]], [fonction.pk, qualification.pk])
        self.assertContains(page, f'id="agent-{self.agent.pk}"', count=1)
        for demande in (fonction, qualification):
            self.assertContains(page, f'id="demande-{demande.pk}"', count=1)
            self.assertContains(page, f'name="demande" value="{demande.pk}"')
        self.assertContains(page, "Fonction · déposé le")
        self.assertContains(page, "Qualification · déposé le")
        self.assertContains(page, "3 éléments à traiter</strong> · 1 agent")
        # Chaque décision reste rattachée à son dossier, dans les données et dans le journal.
        element = qualification.elements.get()
        preparation = self.liste_post({"action": "preparer", "demande": qualification.pk, "element": element.pk,
                                       "decision": "accepte", "preuve": self.ligne(page, element).preuve})
        self.liste_post({"action": "confirmer", "demande": qualification.pk, "element": element.pk,
                         "confirmation": "oui", "preuve": self.ligne(preparation, element).confirmation["preuve"]})
        qualification.refresh_from_db()
        fonction.refresh_from_db()
        self.assertEqual((qualification.etat, fonction.etat), ("acceptee", "attente"))
        self.assertEqual(int(JournalAction.objects.get(action="demande_profil.element.accepte").objet_id), qualification.pk)
        # Un élément ne se traite que par son propre dossier.
        self.assertContains(self.liste_post({"action": "preparer", "demande": fonction.pk, "element": element.pk,
                                             "decision": "accepte", "preuve": "x"}),
                            "Élément introuvable dans cette demande.", status_code=409)

    def test_page_de_detail_conservee_pour_les_acces_directs(self):
        demande = self.creer()
        premier = demande.elements.first()
        self.client.force_login(self.admin)
        detail = self.get(self.route(demande))
        self.assertEqual(detail.context["demande_selectionnee"], demande.pk)
        self.assertContains(detail, f'action="{self.route(demande)}#element-{premier.pk}"')
        self.assertNotContains(detail, 'name="demande"')
        preparation = self.preparer(demande, premier)
        self.assertEqual(preparation.context["demande_selectionnee"], demande.pk)
        confirmation = self.confirmer(demande, premier, preparation)
        self.assertRedirects(confirmation, self.route(demande), fetch_redirect_response=False)

    def test_requetes_stables_cartes_elements_et_recherche(self):
        self.creer()
        self.client.force_login(self.admin)
        url = reverse("demandes_a_traiter")
        with CaptureQueriesContext(connection) as petit:
            page = self.get(url, {"agent": "fictif"})
        self.assertContains(page, "2 éléments à traiter</strong> · 1 agent")
        fonctions = [FonctionAgent.objects.create(nom=f"Appui fictif {i}") for i in range(12)]
        for fonction in fonctions[:8]:
            self.creer(propositions=[
                {"operation": "attribuer", "valeur": fonction.pk},
            ])
        self.creer(propositions=[{"operation": "attribuer", "valeur": f.pk} for f in fonctions[8:]])
        with CaptureQueriesContext(connection) as grand:
            page = self.get(url, {"agent": "fictif"})
        self.assertContains(page, "14 éléments à traiter</strong> · 1 agent")
        self.assertEqual(len(petit), len(grand))
