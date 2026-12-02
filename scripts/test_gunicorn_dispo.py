"""Comparaison HTTP sur loopback dans un conteneur Dispo à stockage jetable."""
import argparse
import concurrent.futures
import contextlib
import http.client
import re
import signal
import socket
import sqlite3
import subprocess
import tempfile
import time
from pathlib import Path


def verifier(classe, threads):
    with contextlib.ExitStack() as ressources, tempfile.TemporaryDirectory() as temporaire:
        fichier = Path(temporaire) / "gunicorn.log"
        with socket.socket() as reservation:
            reservation.bind(("127.0.0.1", 0))
            port = reservation.getsockname()[1]
        journal = ressources.enter_context(fichier.open("w"))
        commande = [
            "/app/entrypoint.sh", "gunicorn", "config.wsgi:application",
            "--bind", f"127.0.0.1:{port}", "--workers", "1",
            "--worker-class", classe, "--threads", str(threads),
        ]
        serveur = ressources.enter_context(subprocess.Popen(
            commande, stdout=journal, stderr=subprocess.STDOUT,
        ))

        def connexion():
            return socket.create_connection(("127.0.0.1", port), timeout=3)

        def lire(delai=3):
            debut = time.monotonic()
            client = http.client.HTTPConnection("127.0.0.1", port, timeout=delai)
            try:
                client.request("GET", "/connexion/", headers={"Host": "localhost"})
                reponse = client.getresponse()
                reponse.read()
                return reponse.status, round((time.monotonic() - debut) * 1000)
            except TimeoutError:
                return "expiration", round((time.monotonic() - debut) * 1000)
            finally:
                client.close()

        def attendre(texte, secondes):
            fin = time.monotonic() + secondes
            while time.monotonic() < fin and serveur.poll() is None:
                if texte in fichier.read_text():
                    return
                time.sleep(0.05)
            raise AssertionError(f"Journal attendu absent ({texte})")

        def mesurer_charge(message, transmission):
            with connexion() as lente:
                if transmission:
                    lente.sendall(transmission)
                time.sleep(0.25)
                resultat = lire(1.5)
                print(classe, message, resultat, flush=True)
                assert resultat[0] == ("expiration" if classe == "sync" else 200)
                if classe == "sync" and not transmission:
                    attendre("WORKER TIMEOUT", 38)
                    attendre("no URI read", 3)
                    attendre("SystemExit", 3)

        try:
            attendre("Booting worker with pid:", 25)
            print(classe, "réponse initiale", lire(), flush=True)
            mesurer_charge("TCP sans transmission", b"")
            mesurer_charge("en-têtes incomplets", b"GET /connexion/ HTTP/1.1\r\nHost: localhost\r\n")
            with connexion() as abandon:
                abandon.sendall(b"GET /conn")
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as clients:
                resultats = list(clients.map(lambda _: lire(), range(16)))
            print(classe, "après abandon, rafale de 16 GET", resultats, flush=True)
            assert all(statut == 200 for statut, _ in resultats)
            if classe == "gthread":
                with contextlib.ExitStack() as lentes:
                    for _ in range(threads):
                        lente = lentes.enter_context(connexion())
                        lente.sendall(b"GET /connexion/ HTTP/1.1\r\nHost: localhost\r\n")
                    time.sleep(0.25)
                    resultat = lire(1)
                    print(classe, "pool saturé", resultat, flush=True)
                    assert resultat[0] == "expiration"
                assert lire()[0] == 200
                with contextlib.closing(http.client.HTTPConnection(
                    "127.0.0.1", port, timeout=3,
                )) as persistante:
                    port_client = None
                    for _ in range(2):
                        persistante.request("GET", "/connexion/", headers={"Host": "localhost"})
                        reponse = persistante.getresponse()
                        assert reponse.status == 200
                        reponse.read()
                        courant = persistante.sock.getsockname()[1]
                        assert port_client is None or courant == port_client
                        port_client = courant
            contenu = fichier.read_text()
            delais = contenu.count("WORKER TIMEOUT")
            assert delais == (1 if classe == "sync" else 0)
            pids = re.findall(r"Booting worker with pid: (\d+)", contenu)
            statut = Path(f"/proc/{pids[-1]}/status").read_text()
            print(classe, *(ligne for ligne in statut.splitlines()
                             if ligne.startswith(("VmRSS:", "Threads:"))), flush=True)
        finally:
            debut = time.monotonic()
            if serveur.poll() is None:
                serveur.send_signal(signal.SIGTERM)
                try:
                    serveur.wait(timeout=35)
                except subprocess.TimeoutExpired:
                    serveur.kill()
                    raise
            assert serveur.returncode == 0, fichier.read_text()
            print(classe, "arrêt du superviseur en ms", round((time.monotonic() - debut)*1000), flush=True)
        with contextlib.closing(sqlite3.connect("file:/data/db.sqlite3?mode=ro", uri=True)) as base:
            assert base.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
            assert base.execute("PRAGMA foreign_key_check").fetchall() == []
            assert base.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='trigger'").fetchone() == (9,)
        print(classe, "intégrité SQLite et neuf déclencheurs vérifiés", flush=True)


if __name__ == "__main__":
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument("classe", choices=("sync", "gthread"))
    options = analyseur.parse_args()
    verifier(options.classe, 1 if options.classe == "sync" else 4)
