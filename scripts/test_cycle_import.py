"""Essai d'intégration dans l'image Dispo, exclusivement sur une base fictive."""
import argparse
import io
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

import _sqlite_maintenance as maintenance
from test_http_fiches import verifier_fiches
from test_http_import import requete, verifier_http


def verifier_cycle(dossier, smtp, *, verifier_cadence):
    # L'entrypoint et le processus de vérification utilisent la même base jetable.
    base = dossier / "fictive.sqlite3"
    (dossier / "configuration_essai.py").write_text(
        "from config.settings import *\n"
        f"DATABASES['default']['NAME'] = {str(base)!r}\n"
        "PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']\n"
        "EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'\n"
        "EMAIL_HOST = '127.0.0.1'\n"
        f"EMAIL_PORT = {smtp.getsockname()[1]}\n"
        "EMAIL_HOST_USER = EMAIL_HOST_PASSWORD = ''\n"
        "EMAIL_USE_TLS = EMAIL_USE_SSL = False\n"
        f"DISPO_PHOTOS_DIR = {str(dossier / 'photos')!r}\n"
    )
    sys.path[:0] = [str(dossier), "/app"]
    os.environ["PYTHONPATH"] = os.pathsep.join([str(dossier), "/app"])
    os.environ["DJANGO_SETTINGS_MODULE"] = "configuration_essai"
    os.environ["DJANGO_HTTPS"] = "False"
    import django
    django.setup()
    from django.contrib.auth import get_user_model
    from django.core.exceptions import ValidationError
    from django.core.management import call_command
    from django.db import connections, transaction
    from django.test import RequestFactory
    from django.utils import timezone
    from planning.models import DemandeRecuperation, ImportAgentTemporaire, ProfilAgent
    from planning.recuperation_compte import enregistrer_demande_recuperation
    from planning.services.import_agents import preparer_confirmation_import, executer_import_agents
    from planning.services.imports_temporaires import preparer_import_temporaire

    call_command("migrate", verbosity=0)
    mot_de_passe = "Mot-fictif-essai-0123"
    auteur = get_user_model().objects.create_user(
        username="technique", email="cycle@example.test", is_superuser=True, password=mot_de_passe,
    )
    contenu = b"matricule;nom;prenom;grade;email\n001;Exemple;Jean;SAP1;j@example.test\n"
    arguments = {"contenu": contenu, "utilisateur_id": auteur.pk}
    jeton = preparer_confirmation_import(**arguments)["jeton"]
    preparer_import_temporaire(**arguments)
    connections.close_all()
    historique = base.read_bytes()
    with patch.object(maintenance, "BASE", base), patch.object(sys, "stdin") as entree:
        entree.buffer = io.BytesIO(historique)
        maintenance.restaurer()
    assert not ImportAgentTemporaire.objects.exists()
    try:
        executer_import_agents(**arguments, jeton=jeton)
    except ValidationError:
        pass
    else:
        raise AssertionError("Confirmation antérieure à la restauration acceptée")
    assert not ProfilAgent.objects.exists()

    def preparer_expire():
        preparer_import_temporaire(**arguments)
        ImportAgentTemporaire.objects.update(expire_le=timezone.now() - timedelta(minutes=1))

    chemin_socket = dossier / "essai.sock"
    preparer_expire()
    DemandeRecuperation.objects.create(
        domaine="localhost", https=False, expire_le=timezone.now() - timedelta(minutes=1),
    )
    chemin_journal = dossier / "conteneur.log"
    with chemin_journal.open("w") as journal, subprocess.Popen(
        ["/app/entrypoint.sh", "gunicorn", "config.wsgi:application",
         "--workers", "1", "--worker-class", "gthread", "--threads", "4", "--bind", f"unix:{chemin_socket}", "--access-logfile", "-"],
        start_new_session=True, stdout=journal, stderr=subprocess.STDOUT,
    ) as serveur:
        try:
            delais = (25, 310) if verifier_cadence else (25,)
            for delai in delais:
                fin = time.monotonic() + delai
                while ImportAgentTemporaire.objects.exists() or DemandeRecuperation.objects.exists():
                    if serveur.poll() is not None or time.monotonic() >= fin:
                        raise AssertionError("Purge attendue en l'absence de trafic HTTP")
                    time.sleep(1)
                if delai == 25 and verifier_cadence:
                    preparer_expire()
            print(f"{len(delais)} purge(s) sans requête HTTP et restauration validées.", flush=True)
            verifier_http(chemin_socket, auteur.username, mot_de_passe, contenu)
            verifier_fiches(chemin_socket, base)
            chemin_secret = "/%72einitialisation/compte-fictif/jeton-bidon-cycle/"
            assert requete(chemin_socket, chemin_secret, methode="GET")[0] == 200
            with transaction.atomic():
                enregistrer_demande_recuperation(RequestFactory().get("/", HTTP_HOST="localhost"), auteur.email)
            debut_attente = time.monotonic()
            smtp.settimeout(36)
            connexion, _ = smtp.accept()
            with connexion:
                debut_smtp = time.monotonic()
                assert debut_smtp - debut_attente < 36
                assert requete(chemin_socket, "/connexion/", methode="GET")[0] == 200
                with transaction.atomic():
                    enregistrer_demande_recuperation(
                        RequestFactory().get("/", HTTP_HOST="localhost"), "inconnue@example.test",
                    )
                subprocess.run(
                    [sys.executable, "/app/manage.py", "traiter_demandes_recuperation"],
                    check=True, timeout=7, capture_output=True,
                )
                assert DemandeRecuperation.objects.count() == 1
                preparer_expire()
                subprocess.run(
                    [sys.executable, "/app/manage.py", "purger_imports_temporaires"],
                    check=True, timeout=7, capture_output=True,
                )
                assert not ImportAgentTemporaire.objects.exists()
                connexion.settimeout(15)
                assert connexion.recv(1) == b""
                assert 8 < time.monotonic() - debut_smtp < 15
            fin = time.monotonic() + 3
            while time.monotonic() < fin:
                extrait = chemin_journal.read_text()
                if "Échec du traitement d’un courriel de récupération." in extrait:
                    break
                time.sleep(0.05)
            assert "Échec du traitement d’un courriel de récupération." in extrait
            assert "Requête de récupération du mot de passe." in extrait
            assert "jeton-bidon-cycle" not in extrait
            print("Cycle courriel de 30 s, délai SMTP de 10 s, verrou exclusif, HTTP et purge indépendants, "
                  "journaux épurés.", flush=True)
        finally:
            serveur.send_signal(signal.SIGTERM)
            assert serveur.wait(timeout=35) == 0
    connections.close_all()

    # Le verrou empêche la purge de terminer avant le signal. Le signal vise
    # uniquement le superviseur, comme le signal initial de docker stop.
    journal_arret = dossier / "arret.log"
    with transaction.atomic(), journal_arret.open("w") as journal, subprocess.Popen(
        [sys.executable, "/app/superviser_web.py", "gunicorn", "config.wsgi:application",
         "--workers", "1", "--worker-class", "gthread", "--threads", "4", "--bind", f"unix:{dossier}/arret.sock"],
        start_new_session=True, stdout=journal, stderr=subprocess.STDOUT,
    ) as superviseur:
        fin = time.monotonic() + 10
        enfants, purges, courriels, workers = [], [], [], []
        try:
            while time.monotonic() < fin:
                enfants = lire_enfants(superviseur.pid)
                commandes = {pid: Path(f"/proc/{pid}/cmdline").read_bytes() for pid in enfants}
                purges = [pid for pid, cmd in commandes.items()
                          if b"purger_imports_temporaires" in cmd]
                courriels = [pid for pid, cmd in commandes.items()
                             if b"traiter_demandes_recuperation" in cmd]
                serveurs = [pid for pid, cmd in commandes.items() if b"gunicorn" in cmd]
                if len(purges) == len(courriels) == len(serveurs) == 1:
                    workers = lire_enfants(serveurs[0])
                    if len(workers) == 1:
                        break
                time.sleep(0.05)
            assert len(enfants) == 3 and len(purges) == len(courriels) == 1 and len(workers) == 1
        finally:
            superviseur.send_signal(signal.SIGTERM)
            assert superviseur.wait(timeout=35) == 0
        assert all(not Path(f"/proc/{pid}").exists() for pid in enfants + workers)
        assert "CommandError" not in journal_arret.read_text()
    print("Arrêt coordonné vérifié avec un worker gthread à quatre threads, une purge et le traitement des courriels.", flush=True)
    connections.close_all()


def lire_enfants(pid):
    return Path(f"/proc/{pid}/task/{pid}/children").read_text().split()


if __name__ == "__main__":
    analyseur = argparse.ArgumentParser()
    analyseur.add_argument("--sans-attente-cycle", action="store_true")
    options = analyseur.parse_args()
    with tempfile.TemporaryDirectory() as dossier, socket.socket() as smtp:
        smtp.bind(("127.0.0.1", 0))
        smtp.listen()
        verifier_cycle(Path(dossier), smtp, verifier_cadence=not options.sans_attente_cycle)
