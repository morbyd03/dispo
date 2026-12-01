import contextlib
import io
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import _sqlite_maintenance as maintenance


class SauvegardeImportTests(unittest.TestCase):
    def test_copie_anterieure_a_la_migration_0020(self):
        with tempfile.TemporaryDirectory() as dossier:
            copie = Path(dossier) / "ancienne.sqlite3"
            with contextlib.closing(sqlite3.connect(copie)) as connexion:
                connexion.executescript("""
                    CREATE TABLE auth_user (id INTEGER PRIMARY KEY);
                    CREATE TABLE django_migrations (id INTEGER PRIMARY KEY);
                    CREATE TABLE planning_disponibilite (id INTEGER PRIMARY KEY);
                    CREATE TABLE planning_securitecompte (version INTEGER);
                    INSERT INTO planning_securitecompte VALUES (7);
                    CREATE TABLE planning_importagenttemporaire (contenu BLOB);
                    INSERT INTO planning_importagenttemporaire VALUES ('MARQUEUR-0019');
                """)
            maintenance.assainir_copie(copie, restauration=True)
            self.assertNotIn(b"MARQUEUR-0019", copie.read_bytes())
            with contextlib.closing(sqlite3.connect(copie)) as connexion:
                self.assertEqual(connexion.execute("SELECT version FROM planning_securitecompte").fetchone(),
                                 (7,))

    def test_sauvegarde_et_restauration_historique(self):
        with tempfile.TemporaryDirectory() as dossier:
            base = Path(dossier) / "fictive.sqlite3"
            marqueur = b"CSV-FICTIF-CONFIDENTIEL" * 500
            with contextlib.closing(sqlite3.connect(base)) as connexion:
                connexion.executescript("""
                    PRAGMA secure_delete=OFF;
                    CREATE TABLE auth_user (id INTEGER PRIMARY KEY);
                    CREATE TABLE django_migrations (id INTEGER PRIMARY KEY);
                    CREATE TABLE planning_disponibilite (id INTEGER PRIMARY KEY);
                    INSERT INTO planning_disponibilite VALUES (42);
                    CREATE TABLE planning_importagenttemporaire (contenu BLOB);
                    CREATE TABLE planning_demanderecuperation (empreinte TEXT);
                    INSERT INTO planning_demanderecuperation VALUES ('DEMANDE-RECUPERATION-TEST');
                    CREATE TABLE planning_confirmationhabilitations (operation TEXT);
                    INSERT INTO planning_confirmationhabilitations VALUES ('EMPREINTE-BROUILLON-FICTIVE');
                    CREATE TABLE planning_securitecompte (generation_import TEXT, mot_de_passe_administre INTEGER);
                    INSERT INTO planning_securitecompte VALUES ('generation-historique', 1);
                """)
                connexion.executemany("INSERT INTO planning_importagenttemporaire VALUES (?)",
                                      [(marqueur,), (marqueur,)])
                connexion.execute("DELETE FROM planning_importagenttemporaire WHERE rowid=2")
                connexion.commit()
            historique = base.read_bytes()
            self.assertIn(marqueur[:30], historique)
            sortie = io.BytesIO()
            with patch.object(maintenance, "BASE", base), patch.object(maintenance.sys, "stdout") as stdout:
                stdout.buffer = sortie
                maintenance.sauvegarder()
            archive = Path(dossier) / "nouvelle.sqlite3"
            archive.write_bytes(sortie.getvalue())
            self.assertEqual(base.read_bytes(), historique)
            self.assertNotIn(marqueur[:30], archive.read_bytes())
            self.assertNotIn(b"DEMANDE-RECUPERATION-TEST", archive.read_bytes())
            self.assertNotIn(b"EMPREINTE-BROUILLON-FICTIVE", archive.read_bytes())
            with contextlib.closing(sqlite3.connect(archive)) as connexion:
                self.assertEqual(connexion.execute("PRAGMA freelist_count").fetchone(), (0,))
            with patch.object(maintenance, "BASE", base), patch.object(maintenance.sys, "stdin") as stdin:
                stdin.buffer = io.BytesIO(historique)
                maintenance.restaurer()
            with contextlib.closing(sqlite3.connect(base)) as connexion:
                self.assertEqual(connexion.execute("SELECT * FROM planning_disponibilite").fetchone(), (42,))
                self.assertIsNone(connexion.execute("SELECT * FROM planning_importagenttemporaire").fetchone())
                self.assertIsNone(connexion.execute("SELECT * FROM planning_demanderecuperation").fetchone())
                self.assertIsNone(connexion.execute("SELECT * FROM planning_confirmationhabilitations").fetchone())
                self.assertEqual(connexion.execute("SELECT mot_de_passe_administre FROM planning_securitecompte").fetchone(), (1,))
                self.assertNotEqual(connexion.execute("SELECT generation_import FROM planning_securitecompte").fetchone(),
                                    ("generation-historique",))
            self.assertNotIn(marqueur[:30], base.read_bytes())
            self.assertNotIn(b"EMPREINTE-BROUILLON-FICTIVE", base.read_bytes())


if __name__ == "__main__":
    unittest.main()
