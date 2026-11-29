import signal
from unittest import TestCase
from unittest.mock import Mock, call, patch

from superviser_web import TachePeriodique, arreter


class SuperviseurWebTests(TestCase):
    @patch("superviser_web.subprocess.Popen")
    def test_cadences_independantes_et_absence_de_chevauchement(self, lancer):
        purge, envoi = Mock(), Mock()
        purge.poll.return_value = 0
        envoi.poll.return_value = None
        lancer.side_effect = [purge, envoi, Mock(), Mock()]
        taches = (TachePeriodique("purger_imports_temporaires", 300),
                  TachePeriodique("traiter_demandes_recuperation", 30))

        for temps in (10, 39.9, 40, 309.9, 310):
            for tache in taches:
                tache.actualiser(temps)

        self.assertEqual([appel.args[0][-1] for appel in lancer.call_args_list], [
            "purger_imports_temporaires", "traiter_demandes_recuperation", "purger_imports_temporaires",
        ])
        envoi.poll.return_value = 0
        taches[1].actualiser(311)
        self.assertEqual(lancer.call_args.args[0][-1], "traiter_demandes_recuperation")

    @patch("superviser_web.subprocess.Popen")
    def test_redemarrage_au_cycle_suivant_apres_echecs(self, lancer):
        en_echec = Mock()
        en_echec.poll.return_value = 1
        lancer.side_effect = [OSError("commande indisponible"), en_echec, Mock()]
        tache = TachePeriodique("traiter_demandes_recuperation", 30)
        with patch.object(tache, "signaler_echec") as journal:
            for temps in (0, 29, 30, 31, 59, 60):
                tache.actualiser(temps)
        self.assertEqual(lancer.call_count, 3)
        self.assertEqual(journal.call_count, 2)

    def test_arret_signale_les_trois_enfants_avant_attente(self):
        processus = Mock()
        for nom in ("serveur", "purge", "envoi"):
            getattr(processus, nom).poll.side_effect = [None, 0, 0, 0]
        taches = (Mock(processus=processus.purge), Mock(processus=processus.envoi))

        arreter(processus.serveur, taches, signal.SIGTERM)
        actions = [appel for appel in processus.mock_calls if not appel[0].endswith(".poll")]
        self.assertEqual(actions, [
            call.purge.terminate(), call.envoi.terminate(), call.serveur.send_signal(signal.SIGTERM),
            call.purge.wait(), call.envoi.wait(), call.serveur.wait(),
        ])

    @patch("superviser_web.os.killpg")
    @patch("superviser_web.time.monotonic", side_effect=[0, 34])
    def test_arret_borne_si_un_enfant_ne_repond_pas(self, horloge, tuer_groupe):
        serveur, envoi = Mock(pid=42), Mock()
        serveur.poll.return_value = envoi.poll.return_value = None
        arreter(serveur, (Mock(processus=envoi),), signal.SIGTERM)
        envoi.kill.assert_called_once()
        tuer_groupe.assert_called_once_with(42, signal.SIGKILL)
        serveur.wait.assert_called_once()
        envoi.wait.assert_called_once()
