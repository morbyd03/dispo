"""Recette des écritures et des habilitations sur un Gunicorn gthread local."""
import re
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from io import BytesIO
from threading import Barrier, Event
from urllib.parse import urlencode

from test_http_import import requete


class Session:
    def __init__(self, socket, nom, mot_de_passe):
        self.socket = socket
        statut, cookies, _ = requete(socket, "/connexion/", methode="GET")
        assert statut == 200
        self.csrf = cookies["csrftoken"].value
        self.cookie = f"csrftoken={self.csrf}"
        statut, cookies, _ = self.post("/connexion/", {"username": nom, "password": mot_de_passe})
        assert statut == 302 and "sessionid" in cookies
        self.csrf = cookies["csrftoken"].value
        self.cookie = f"sessionid={cookies['sessionid'].value}; csrftoken={self.csrf}"

    def get(self, url, **entetes):
        return requete(self.socket, url, methode="GET", entetes={"Cookie": self.cookie, **entetes})

    def post(self, url, donnees, *, csrf=True):
        if csrf:
            donnees = {**donnees, "csrfmiddlewaretoken": self.csrf}
        corps = urlencode(donnees, doseq=True).encode()
        return requete(self.socket, url, corps=corps, entetes={
            "Cookie": self.cookie, "Content-Type": "application/x-www-form-urlencoded",
            "Content-Length": str(len(corps)),
        })

    def fichier(self, url, champ, fichier):
        from django.test.client import BOUNDARY, MULTIPART_CONTENT, encode_multipart

        corps = encode_multipart(BOUNDARY, {champ: fichier, "csrfmiddlewaretoken": self.csrf})
        return requete(self.socket, url, corps=corps, entetes={
            "Cookie": self.cookie, "Content-Type": MULTIPART_CONTENT, "Content-Length": str(len(corps)),
        })


def paralleles(*actions):
    depart = Barrier(len(actions))

    def mesurer(action):
        depart.wait(timeout=5)
        debut = time.monotonic()
        return action(), round((time.monotonic() - debut) * 1000)

    with ThreadPoolExecutor(max_workers=len(actions)) as pool:
        resultats = list(pool.map(mesurer, actions))
    print("HTTP concurrent (statut, ms)", [(reponse[0], delai) for reponse, delai in resultats], flush=True)
    return [reponse for reponse, _ in resultats]


def champ(reponse, nom):
    assert reponse[0] == 200, reponse[0]
    trouve = re.search(rb'name="' + nom.encode() + rb'" value="([^"]+)"', reponse[2])
    assert trouve, f"Champ attendu absent : {nom}"
    return trouve[1].decode()


def action_confirmation(reponse):
    assert reponse[0] == 200, reponse[0]
    trouve = re.search(rb'action="([^"]+/confirmer/[^"]+/)"', reponse[2])
    assert trouve, "Action de confirmation absente"
    return trouve[1].decode()


def verifier_fiches(chemin_socket, base):
    from django.contrib.auth.models import Group, Permission, User
    from django.core.files.uploadedfile import SimpleUploadedFile
    from django.db import connections
    from django.urls import reverse
    from PIL import Image

    from planning.autorisations import GROUPE_ADMINISTRATEURS
    from planning.models import Competence, DemandeProfil, FonctionAgent, Grade, JournalAction, ProfilAgent

    grade = Grade.objects.get(code="SAP1")
    secret = "Passe-fictif-HTTP-Concurrence-083"
    groupe = Group.objects.get(name=GROUPE_ADMINISTRATEURS)

    def creer(numero, nom, *, admin=False, actif=True):
        utilisateur = User.objects.create_user(
            username=numero, first_name="Fictif", last_name=nom,
            email=f"{numero}@exemple.test", password=secret, is_active=actif,
        )
        if admin:
            utilisateur.groups.add(groupe)
        return ProfilAgent.objects.create(utilisateur=utilisateur, grade=grade)

    admin1 = creer("781", "Premier", admin=True)
    admin2 = creer("782", "Second", admin=True)
    profil1 = creer("783", "Agent")
    profil2 = creer("784", "Collègue")
    desactive = creer("785", "Cible invisible", actif=False)
    fonction = FonctionAgent.objects.create(nom="Responsabilité fictive")
    qualification = Competence.objects.create(nom="Qualification fictive", code="http-fictif")
    profil2.utilisateur.user_permissions.add(Permission.objects.get(codename="consulter_agents"))
    connections.close_all()

    def connecter(profil):
        return Session(chemin_socket, profil.utilisateur.username, secret)

    premier, second, agent, collegue = map(connecter, (admin1, admin2, profil1, profil2))
    autre_session_agent = connecter(profil1)
    fragment = {"X-Dispo-Resultats": "1"}
    url_annuaire = "/agents/?desactives=on&recherche=785"
    for _ in range(3):
        visible, cachee = paralleles(
            lambda: premier.get(url_annuaire, **fragment), lambda: agent.get(url_annuaire, **fragment),
        )
        assert visible[0] == cachee[0] == 200
        assert b"785@exemple.test" in visible[2] and b"785@exemple.test" not in cachee[2]
    assert agent.get(reverse("modifier_agent", args=[desactive.pk]))[0] == 404

    telephone = reverse("telephone_personnel")
    assert agent.post(telephone, {"telephone": "0600000100"}, csrf=False)[0] == 403
    with closing(sqlite3.connect(base)) as verrou, ThreadPoolExecutor(max_workers=1) as pool:
        verrou.execute("BEGIN IMMEDIATE")
        verrou.execute("UPDATE planning_profilagent SET telephone=? WHERE id=?", ("0600000101", profil1.pk))
        partie = Event()

        def modifier():
            partie.set()
            return agent.post(telephone, {"telephone": "0600000102"})

        ecriture = pool.submit(modifier)
        assert partie.wait(2)
        try:
            assert agent.get("/profil/")[0] == 200
            assert not ecriture.done()
        finally:
            verrou.rollback()
        assert ecriture.result(timeout=5)[0] == 302

    resultats = paralleles(
        lambda: agent.post(telephone, {"telephone": "0600000103"}),
        lambda: collegue.post(telephone, {"telephone": "0600000104"}),
    )
    assert [r[0] for r in resultats] == [302, 302]
    profil1.refresh_from_db()
    profil2.refresh_from_db()
    assert (profil1.telephone, profil2.telephone) == ("0600000103", "0600000104")

    identite = reverse("modifier_agent", args=[profil1.pk]) + "?edition=identite"
    def preparer(client, nom):
        donnees = {
            "nom": nom, "prenom": "Fictif", "matricule": "783", "grade": grade.pk,
            "telephone": "0600000103", "empreinte": champ(client.get(identite), "empreinte"),
        }
        preuve = champ(client.post(identite, donnees), "confirmation_lot")
        return {**donnees, "mode": "confirmer", "confirmation": "oui", "confirmation_lot": preuve}

    changements = preparer(premier, "Nouvelle identité"), preparer(second, "Autre identité")
    resultats = paralleles(
        lambda: premier.post(identite, changements[0]), lambda: second.post(identite, changements[1]),
    )
    assert sorted(r[0] for r in resultats) == [200, 302]
    assert b"Les donn" in next(r[2] for r in resultats if r[0] == 200)
    assert JournalAction.objects.filter(action="agent.modifier", objet_id=profil1.pk).count() == 1

    url_fonctions = reverse("modifier_agent", args=[profil1.pk]) + "?edition=fonctions"
    url_qualifications = reverse("qualifications_agent", args=[profil1.pk])
    donnees = (
        {"attribuer": fonction.pk},
        {f"competence_{qualification.pk}": "on", "empreinte": champ(second.get(url_qualifications), "empreinte")},
    )
    preuves = [
        champ(client.post(url, champs), "confirmation_lot")
        for client, url, champs in zip((premier, second), (url_fonctions, url_qualifications), donnees)
    ]
    resultats = paralleles(*(
        lambda client=client, url=url, preuve=preuve: client.post(
            url, {"mode": "confirmer", "confirmation": "oui", "confirmation_lot": preuve},
        ) for client, url, preuve in zip((premier, second), (url_fonctions, url_qualifications), preuves)
    ))
    assert [r[0] for r in resultats] == [302, 302]
    assert profil1.fonctions.filter(pk=fonction.pk).exists()
    assert profil1.attributions_competences.filter(competence=qualification).exists()

    octets = BytesIO()
    Image.new("RGB", (20, 20), "#b91c1c").save(octets, format="PNG")
    def photo():
        return agent.fichier(reverse("photo_personnelle"), "photo",
                             SimpleUploadedFile("fictive.png", octets.getvalue(), "image/png"))
    assert photo()[0] == 302
    lecture = reverse("consulter_photo_agent", args=[profil1.pk])
    ecriture, lecture_concurrente = paralleles(photo, lambda: collegue.get(lecture))
    assert ecriture[0] == 302 and lecture_concurrente[0] in {200, 302}
    assert collegue.get(lecture)[2].startswith(b"\xff\xd8")
    assert len(list((base.parent / "photos").glob("*.jpg"))) == 1
    autre_grade = Grade.objects.filter(active=True).exclude(pk=grade.pk).first()
    demandes = {
        "nom": {"valeur": "Nouveau nom fictif"},
        "prenom": {"valeur": "Nouveau prénom fictif"},
        "matricule": {"valeur": "00890"},
        "grade": {"valeur": autre_grade.pk},
        "fonction": {"valeur": fonction.pk, "operation": "retirer"},
        "qualification": {"valeur": qualification.pk, "operation": "modifier", "debut": "2026-01-01"},
    }
    assert agent.get(reverse("nouvelle_demande_profil") + "?nature=email")[0] == 404
    for nature, saisie in demandes.items():
        assert agent.get(reverse("nouvelle_demande_profil") + "?" + urlencode({"nature": nature}))[0] == 302
        url = reverse("demander_profil", args=[nature])
        assert agent.get(url)[0] == 200
        assert agent.post(url, {**saisie, "commentaire": "Demande fictive de recette"})[0] == 302
    assert set(DemandeProfil.objects.filter(demandeur_id=profil1.utilisateur_id).values_list(
        "nature", flat=True,
    )) == demandes.keys()
    print("Six types de demandes déposés et retrouvés en base.", flush=True)

    assert agent.post(reverse("deconnecter_toutes_sessions"), {})[0] == 302
    assert autre_session_agent.get("/profil/")[0] == 302

    url_droits = reverse("droits_agent", args=[profil2.pk])
    confirmations = [action_confirmation(client.post(url_droits, {})) for client in (premier, second)]
    resultats = paralleles(
        lambda: premier.post(confirmations[0], {}), lambda: second.post(confirmations[1], {}),
    )
    assert [r[0] for r in resultats] == [302, 302]
    assert not profil2.utilisateur.user_permissions.exists()
    assert collegue.get("/profil/")[0] == 302

    confirmations = [
        action_confirmation(client.post(reverse("securite_agent", args=[profil.pk, "statut"]), {}))
        for client, profil in ((premier, admin1), (second, admin2))
    ]
    resultats = paralleles(
        lambda: premier.post(confirmations[0], {}), lambda: second.post(confirmations[1], {}),
    )
    assert [r[0] for r in resultats] == [302, 302]
    assert groupe.user_set.filter(is_active=True).count() == 1
    assert JournalAction.objects.filter(action="agent.desactiver").count() == 1
    assert JournalAction.objects.filter(action="profil.telephone").count() == 3
    with closing(sqlite3.connect(base)) as controle:
        assert controle.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert controle.execute("PRAGMA foreign_key_check").fetchall() == []
        assert controle.execute(
            "SELECT name FROM sqlite_master WHERE type='index' AND name='dispo_unique_email'"
        ).fetchone()
    print("Écritures, droits isolés, confirmations, photos, révocations et intégrité vérifiés.", flush=True)
    connections.close_all()
