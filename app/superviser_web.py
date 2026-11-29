"""Supervise Gunicorn et la commande de purge dans le conteneur web."""
import signal
import subprocess
import sys
import time


def executer(commande):
    arret = None
    serveur = None
    purge = None

    def demander_arret(numero, cadre):
        nonlocal arret
        arret = arret or numero

    def relayer(numero, cadre):
        if serveur is not None:
            serveur.send_signal(numero)

    for numero in (signal.SIGTERM, signal.SIGINT, signal.SIGQUIT):
        signal.signal(numero, demander_arret)
    for numero in (signal.SIGHUP, signal.SIGUSR1):
        signal.signal(numero, relayer)

    try:
        serveur = subprocess.Popen(commande)
        prochaine_purge = time.monotonic()
        while arret is None and serveur.poll() is None:
            if purge is not None and purge.poll() is not None:
                if purge.returncode:
                    print("ERREUR : purge des imports en échec. Nouvel essai au prochain cycle.",
                          file=sys.stderr, flush=True)
                purge = None
            maintenant = time.monotonic()
            if purge is None and maintenant >= prochaine_purge:
                purge = subprocess.Popen([sys.executable, "manage.py", "purger_imports_temporaires"])
                prochaine_purge = maintenant + (300 - time.time() % 300)
            time.sleep(0.1)
    finally:
        if serveur is not None and serveur.poll() is None:
            serveur.send_signal(arret or signal.SIGTERM)
        if purge is not None and purge.poll() is None:
            purge.terminate()
        if purge is not None:
            purge.wait()
        if serveur is not None:
            serveur.wait()

    return max(0, serveur.returncode) if arret is not None else serveur.returncode


if __name__ == "__main__":
    sys.exit(executer(sys.argv[1:]))
