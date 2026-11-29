"""Supervise les trois processus du conteneur web."""
import os
import signal
import subprocess
import sys
import time


DELAI_ARRET = 34


class TachePeriodique:
    def __init__(self, commande, frequence):
        self.commande = commande
        self.frequence = frequence
        self.prochaine_execution = 0
        self.processus = None

    def actualiser(self, maintenant):
        if self.processus is not None:
            resultat = self.processus.poll()
            if resultat is None:
                return
            if resultat:
                self.signaler_echec()
            self.processus = None

        if maintenant >= self.prochaine_execution:
            self.prochaine_execution = maintenant + self.frequence
            try:
                self.processus = subprocess.Popen([sys.executable, "manage.py", self.commande])
            except OSError:
                self.signaler_echec()

    def signaler_echec(self):
        print(f"ERREUR : {self.commande} en échec. Nouvel essai au prochain cycle.",
              file=sys.stderr, flush=True)


def arreter(serveur, taches, signal_serveur):
    processus = [tache.processus for tache in taches if tache.processus is not None]
    for enfant in processus:
        if enfant.poll() is None:
            enfant.terminate()

    if serveur is not None:
        processus.append(serveur)
        if serveur.poll() is None:
            serveur.send_signal(signal_serveur)

    echeance = time.monotonic() + DELAI_ARRET
    while any(enfant.poll() is None for enfant in processus) and time.monotonic() < echeance:
        time.sleep(0.1)

    for enfant in processus:
        if enfant.poll() is None:
            if enfant is serveur:
                try:
                    os.killpg(serveur.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            else:
                enfant.kill()
        enfant.wait()


def executer(commande):
    arret = None
    serveur = None
    taches = (
        TachePeriodique("purger_imports_temporaires", 300),
        TachePeriodique("traiter_demandes_recuperation", 30),
    )

    def demander_arret(numero, cadre):
        nonlocal arret
        arret = arret or numero

    def relayer(numero, cadre):
        if serveur is not None and serveur.poll() is None:
            serveur.send_signal(numero)

    for numero in (signal.SIGTERM, signal.SIGINT, signal.SIGQUIT):
        signal.signal(numero, demander_arret)
    for numero in (signal.SIGHUP, signal.SIGUSR1):
        signal.signal(numero, relayer)

    try:
        serveur = subprocess.Popen(commande, start_new_session=True)
        while arret is None and serveur.poll() is None:
            maintenant = time.monotonic()
            for tache in taches:
                if arret is None:
                    tache.actualiser(maintenant)
            time.sleep(0.1)
    finally:
        arreter(serveur, taches, arret or signal.SIGTERM)

    return max(0, serveur.returncode) if arret is not None else serveur.returncode


if __name__ == "__main__":
    sys.exit(executer(sys.argv[1:]))
