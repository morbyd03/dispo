"""Recette isolée du générateur de disponibilités B4."""

import json
import os
import sqlite3
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import SimpleTestCase

from .recette.isolation import BASE, MANIFESTE, sha256_fichier


class GenerateurDisponibilitesTests(SimpleTestCase):
    def commande(self, nom, *arguments, autorisee=True):
        environnement = {**os.environ, "DISPO_B4_ISOLE": "1" if autorisee else "0"}
        return subprocess.run(
            [sys.executable, str(Path(__file__).resolve().parents[1] / "manage.py"), nom, *arguments],
            env=environnement, capture_output=True, text=True, timeout=60, check=False,
        )

    def generer(self, *arguments, **options):
        return self.commande("generer_disponibilites_fictives", *arguments, **options)

    def test_refus_sans_activation_et_dossier_existant_intact(self):
        with TemporaryDirectory() as dossier:
            racine = Path(dossier)
            sentinelle = racine / "existant"
            sentinelle.write_text("recette")
            nouveau = racine / "nouveau"
            refus = self.generer("--dossier", str(nouveau), autorisee=False)
            self.assertNotEqual(refus.returncode, 0)
            self.assertIn("DISPO_B4_ISOLE=1", refus.stderr)
            self.assertFalse(nouveau.exists())
            refus = self.generer("--dossier", str(racine))
            self.assertNotEqual(refus.returncode, 0)
            self.assertIn("Le dossier doit être neuf", refus.stderr)
            self.assertEqual(list(racine.iterdir()), [sentinelle])
            self.assertEqual(sentinelle.read_text(), "recette")

    def test_apercu_examine_fuseau_et_bornes(self):
        arguments = ("--agents", "3", "--debut", "2011-12-29", "--reference", "2011-12-29", "--fin", "2011-12-31")
        refus = self.generer("--apercu", *arguments, "--fuseau", "Pacific/Apia")
        self.assertNotEqual(refus.returncode, 0)
        self.assertIn("Période civile non prise en charge", refus.stderr)
        utc = self.generer("--apercu", *arguments, "--fuseau", "UTC")
        self.assertEqual(utc.returncode, 0, utc.stderr)
        self.assertEqual(json.loads(utc.stdout)["jours_civils"], 2)

    def test_jeu_reproductible_integre_et_borne(self):
        options = ("--agents", "15", "--graine", "42", "--debut", "2025-03-30",
                   "--reference", "2025-05-01", "--fin", "2025-10-28")
        with TemporaryDirectory() as espace:
            racine = Path(espace)
            jeux = []
            for nom in ("premier", "second"):
                dossier = racine / nom
                resultat = self.generer("--dossier", str(dossier), *options)
                self.assertEqual(resultat.returncode, 0, resultat.stderr)
                jeux.append(json.loads((dossier / MANIFESTE).read_text()))
            premier, second = jeux
            self.assertEqual(premier["empreinte_logique"], second["empreinte_logique"])
            self.assertEqual(premier["jours_atypiques"], {"2025-03-30": 23, "2025-10-26": 25})
            self.assertGreater(premier["volumes"]["avant_reference"], 0)
            self.assertGreater(premier["volumes"]["avec_futur"], 0)

            apercu = self.generer("--apercu", *options)
            self.assertEqual(apercu.returncode, 0, apercu.stderr)
            self.assertEqual(json.loads(apercu.stdout)["volumes"], premier["volumes"])

            base = racine / "premier" / BASE
            self.assertEqual(sha256_fichier(base), premier["sha256_base"])
            with sqlite3.connect(f"{base.as_uri()}?mode=ro", uri=True) as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
                self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
                self.assertEqual(db.execute(
                    "SELECT actif, deja_utilise FROM planning_statutdisponibilite WHERE code = ?", ("B4-ARCHIVE",),
                ).fetchone(), (0, 1))
                self.assertEqual(db.execute(
                    "SELECT COUNT(*) FROM auth_user WHERE email LIKE '%@example.test' AND password LIKE '!%'",
                ).fetchone(), (15,))
                self.assertEqual(db.execute("SELECT COUNT(*) FROM planning_disponibilite").fetchone(),
                                 (premier["volumes"]["creneaux"],))
                d, f = db.execute("SELECT MIN(debut), MAX(fin) FROM planning_disponibilite").fetchone()
                self.assertGreaterEqual(datetime.fromisoformat(d).replace(tzinfo=UTC),
                                        datetime(2025, 3, 29, 23, tzinfo=UTC))
                self.assertLessEqual(datetime.fromisoformat(f).replace(tzinfo=UTC),
                                     datetime(2025, 10, 27, 23, tzinfo=UTC))
                bornes = db.execute("""
                    SELECT d.debut, d.fin FROM planning_disponibilite d
                    JOIN planning_profilagent p ON p.id = d.profil_id
                    JOIN auth_user u ON u.id = p.utilisateur_id
                    WHERE u.username = 'b4-agent-0001' AND d.debut IN (?, ?)
                """, ("2025-03-29 23:00:00", "2025-10-25 22:00:00")).fetchall()
                self.assertEqual(sorted(datetime.fromisoformat(f) - datetime.fromisoformat(d) for d, f in bornes),
                                 [timedelta(hours=23), timedelta(hours=25)])
            with base.open("ab") as fichier:
                fichier.write(b"Modification de recette")
            refuse = self.commande("mesurer_disponibilites", "--jeu", str(base.parent))
            self.assertNotEqual(refuse.returncode, 0)
            self.assertIn("empreinte", refuse.stderr)
