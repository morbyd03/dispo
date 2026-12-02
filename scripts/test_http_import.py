"""Recette HTTP sur le socket Unix d'un vrai Gunicorn isolé."""
from http.client import HTTPResponse
from http.cookies import SimpleCookie
import re
import socket
from urllib.parse import urlencode


def requete(chemin_socket, chemin, *, corps=b"", entetes=None, methode="POST"):
    entetes = {"Host": "localhost", "Connection": "close", **(entetes or {})}
    lignes = [f"{methode} {chemin} HTTP/1.1", *(f"{k}: {v}" for k, v in entetes.items()), "", ""]
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connexion:
        connexion.settimeout(10)
        connexion.connect(str(chemin_socket))
        connexion.sendall("\r\n".join(lignes).encode("ascii"))
        for fragment in corps if not isinstance(corps, bytes) else (corps,):
            try:
                connexion.sendall(fragment)
            except (BrokenPipeError, ConnectionResetError):
                # Un rejet précoce peut fermer la connexion en cours d'envoi.
                break
        with HTTPResponse(connexion) as reponse:
            reponse.begin()
            cookies = SimpleCookie()
            for cle, valeur in reponse.getheaders():
                if cle.lower() == "set-cookie":
                    cookies.load(valeur)
            return reponse.status, cookies, reponse.read()


def fragmenter(corps):
    for debut in range(0, len(corps), 8192):
        bloc = corps[debut:debut + 8192]
        yield f"{len(bloc):x}\r\n".encode() + bloc + b"\r\n"
    yield b"0\r\n\r\n"


def verifier_http(chemin_socket, nom, mot_de_passe, contenu):
    from django.test.client import BOUNDARY, MULTIPART_CONTENT, encode_multipart
    from django.core.files.uploadedfile import SimpleUploadedFile
    from planning.models import JournalAction, ProfilAgent
    from planning.reception_import import TAILLE_REQUETE
    from planning.services.import_agents import TAILLE_MAXIMALE

    statut, cookies, _ = requete(chemin_socket, "/connexion/", methode="GET")
    assert statut == 200, statut
    csrf = cookies["csrftoken"].value
    champs = urlencode({"username": nom, "password": mot_de_passe, "csrfmiddlewaretoken": csrf}).encode()
    statut, cookies, _ = requete(chemin_socket, "/connexion/", corps=champs, entetes={
        "Cookie": f"csrftoken={csrf}", "Content-Type": "application/x-www-form-urlencoded",
        "Content-Length": str(len(champs)),
    })
    assert statut == 302 and "sessionid" in cookies, statut
    csrf = cookies["csrftoken"].value
    session = f"sessionid={cookies['sessionid'].value}; csrftoken={csrf}"

    def envoyer(donnees, *, avec_csrf=True, champs=None):
        donnees = {"fichier": SimpleUploadedFile("fictif.csv", donnees), **(champs or {})}
        if avec_csrf:
            donnees["csrfmiddlewaretoken"] = csrf
        corps = encode_multipart(BOUNDARY, donnees)
        return requete(chemin_socket, "/agents/importer/", corps=fragmenter(corps), entetes={
            "Cookie": session, "Content-Type": MULTIPART_CONTENT, "Transfer-Encoding": "chunked",
        })

    statut, _, page = envoyer(contenu)
    assert statut == 200 and b"Confirmer l" in page, statut
    assert envoyer(contenu, avec_csrf=False)[0] == 403
    assert envoyer(b"x" * (TAILLE_MAXIMALE + 1))[0] == 413
    assert envoyer(contenu, champs={"enveloppe": "x" * TAILLE_REQUETE})[0] == 413
    statut, _, _ = requete(chemin_socket, "/agents/importer/", entetes={
        "Cookie": session, "Content-Type": MULTIPART_CONTENT,
    })
    assert statut == 400, statut
    # La nouvelle prévisualisation est le seul brouillon à confirmer.
    statut, _, page = envoyer(contenu)
    assert statut == 200
    identifiant = re.search(rb'name="identifiant" value="([^"]+)"', page)
    assert identifiant and not ProfilAgent.objects.exists()
    champs = urlencode({
        "identifiant": identifiant[1].decode(),
        "confirmer_import": "on",
        "csrfmiddlewaretoken": csrf,
    }).encode()
    for _ in range(2):
        statut, _, _ = requete(chemin_socket, "/agents/importer/confirmer/", corps=champs, entetes={
            "Cookie": session, "Content-Type": "application/x-www-form-urlencoded",
            "Content-Length": str(len(champs)),
        })
        assert statut == 302
        assert ProfilAgent.objects.filter(utilisateur__username="001").count() == 1
        assert JournalAction.objects.filter(action="agent.importer").count() == 1
    print("8 contrôles HTTP Gunicorn réussis, dont chunked, CSRF, confirmation CSV et rejeu.", flush=True)
