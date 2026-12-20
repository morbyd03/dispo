"""Recette isolée du générateur de disponibilités B4."""

import json
import os
import sqlite3
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management.base import CommandError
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
                    "SELECT actif, deja_utilise FROM planning_statutdisponibilite WHERE code = ?", ("B4-ARC",),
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

    def test_versions_de_sauvegarde_acceptees_par_la_regeneration(self):
        from .management.commands.regenerer_disponibilites_fictives import inventaire

        def verifier(migration):
            db = sqlite3.connect(":memory:")
            db.execute("CREATE TABLE django_migrations (app TEXT, name TEXT)")
            db.execute("CREATE TABLE planning_statutdisponibilite (code, libelle, actif, mobilisable)")
            db.execute("INSERT INTO django_migrations VALUES ('planning', ?)", (migration,))
            with self.assertRaises(CommandError) as erreur:
                inventaire(db)
            return str(erreur.exception)

        # 0036 à 0040 franchissent le contrôle de version et vérifient ensuite le statut IND protégé.
        for migration in ("0036_statut_systeme_ind", "0037_longueur_code_statut_disponibilite",
                          "0038_affichage_matrices", "0039_preference_calendrier_mobile",
                          "0040_demandes_par_element"):
            with self.subTest(migration=migration):
                self.assertIn("statut système IND", verifier(migration))
        for migration in ("0034_journal_index", "0041_inconnue"):
            with self.subTest(migration=migration):
                self.assertEqual(verifier(migration),
                                 "La sauvegarde doit être à la migration planning 0035, 0036, 0037, 0038, 0039 ou 0040.")

    def test_c0_preserve_la_source_et_invalide_les_anciennes_confirmations(self):
        with TemporaryDirectory() as espace:
            racine = Path(espace)
            origine = racine / "origine"
            genere = self.generer("--dossier", str(origine), "--agents", "3",
                                  "--debut", "2024-12-27", "--fin", "2025-01-10")
            self.assertEqual(genere.returncode, 0, genere.stderr)
            source = origine / BASE
            preuves = racine / "preuves.json"
            texte = f"""
import json
from pathlib import Path
from datetime import timedelta
from django.contrib.auth.models import Permission
from django.utils import timezone
from planning.recette.isolation import utiliser_base_isolee
from planning.models import ProfilAgent, ProfilHabilitation, ConfirmationHabilitations, StatutDisponibilite
from planning.services import ecritures_disponibilites as service
with utiliser_base_isolee(Path({str(source)!r})):
    premier, second = list(ProfilAgent.objects.order_by('pk')[:2])
    u = premier.utilisateur
    u.set_password('Secret-fictif-uniquement!42')
    u.save(update_fields=['password'])
    droit = Permission.objects.get(codename='gerer_disponibilites_autrui')
    u.user_permissions.add(droit)
    from django.contrib.auth.models import Group
    g = Group.objects.create(name='Groupe fictif C0')
    ProfilHabilitation.objects.create(groupe=g, nom='Profil fictif C0')
    g.permissions.add(Permission.objects.get(codename='consulter_historique_disponibilites'))
    u.groups.add(g)
    jour = '2099-01-03'
    commande = {{
        'type': 'declarer', 'debut': [jour, '08:00'], 'fin': [jour, '09:00'],
        'statut': StatutDisponibilite.objects.filter(actif=True).first().pk,
    }}
    def preparer():
        return service.preparer_disponibilites(auteur_id=u.pk, profil_id=premier.pk, commande=commande)
    applique = preparer()
    service.confirmer_disponibilites(auteur_id=u.pk, preuve=applique.preuve)
    ouverte = preparer()
    for profil, type_operation in ((premier, 'statut'), (second, 'agent')):
        ConfirmationHabilitations.objects.create(
            auteur=profil.utilisateur, operation={{'type': type_operation}}, empreinte='fictive',
            expire_le=timezone.now() + timedelta(days=1),
        )
    Path({str(preuves)!r}).write_text(json.dumps([u.pk, premier.pk, applique.preuve, ouverte.preuve, commande]))
"""
            preparation = self.commande("shell", "-c", texte)
            self.assertEqual(preparation.returncode, 0)
            avant = sha256_fichier(source)
            args = ("--source", str(source), "--reference", "2025-05-01",
                    "--debut", "2025-03-30", "--fin", "2025-10-28")
            dossier = racine / "recette"
            for extra, options in [
                (("--dossier", str(dossier)), {}),
                (("--apercu",), {"autorisee": False}),
                (("--remplacer-disponibilites", "--dossier", str(origine)), {}),
            ]:
                refus = self.commande("regenerer_disponibilites_fictives", *args, *extra, **options)
                self.assertNotEqual(refus.returncode, 0)
            annexe = Path(f"{source}-wal")
            annexe.touch()
            refus = self.commande("regenerer_disponibilites_fictives", *args, "--apercu")
            self.assertIn("journal annexe", refus.stderr)
            annexe.unlink()
            self.assertFalse(dossier.exists())
            apercu = self.commande("regenerer_disponibilites_fictives", *args, "--apercu")
            self.assertEqual(apercu.returncode, 0, apercu.stderr)
            for chemin in (dossier, racine / "bis"):
                sortie = self.commande("regenerer_disponibilites_fictives", *args,
                                        "--remplacer-disponibilites", "--dossier", str(chemin))
                self.assertEqual(sortie.returncode, 0, sortie.stderr)
                attendu, effectif = json.loads(apercu.stdout), json.loads(sortie.stdout)
                self.assertEqual(effectif["empreinte_disponibilites"], attendu["empreinte_disponibilites"])
                self.assertEqual(effectif["volumes"], attendu["volumes"])
                self.assertEqual(effectif["recus_invalides"], 1)
                self.assertEqual(effectif["confirmations_statut_invalidees"], 1)
            cible = dossier / BASE
            self.assertEqual(sha256_fichier(source), avant)
            with sqlite3.connect(cible, uri=True) as db:
                db.execute("ATTACH DATABASE ? AS ancien", (f"{source.as_uri()}?mode=ro",))
                exceptions = {
                    "planning_disponibilite", "planning_recudisponibilite", "planning_epoquedisponibilites",
                    "planning_confirmationhabilitations", "planning_statutdisponibilite",
                }
                noms = db.execute("SELECT name FROM sqlite_schema WHERE type='table' AND name NOT LIKE 'sqlite_%'")
                for (table,) in noms.fetchall():
                    if table not in exceptions:
                        for a, b in (("main", "ancien"), ("ancien", "main")):
                            identifiant = '"' + table.replace('"', '""') + '"'
                            sql = f"SELECT * FROM {a}.{identifiant} EXCEPT SELECT * FROM {b}.{identifiant}"
                            self.assertIsNone(db.execute(sql).fetchone(), table)
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
                self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
                for a, b in (("main", "ancien"), ("ancien", "main")):
                    champs = "id, code, libelle, description, couleur, priorite, mobilisable, actif, version"
                    self.assertIsNone(db.execute(
                        f"SELECT {champs} FROM {a}.planning_statutdisponibilite "
                        f"EXCEPT SELECT {champs} FROM {b}.planning_statutdisponibilite"
                    ).fetchone())
                self.assertEqual(db.execute(
                    "SELECT deja_utilise FROM planning_statutdisponibilite WHERE code = 'B4-ARC'",
                ).fetchone(), (1,))
                self.assertEqual(db.execute("""
                    SELECT COUNT(*) FROM planning_disponibilite d
                    JOIN planning_statutdisponibilite s ON s.id = d.statut_id WHERE NOT s.actif
                """).fetchone()[0], 0)
                self.assertNotEqual(db.execute("SELECT COUNT(*) FROM planning_disponibilite").fetchone()[0], 0)
                self.assertEqual(db.execute(
                    "SELECT json_extract(operation, '$.type') FROM planning_confirmationhabilitations",
                ).fetchall(), [("agent",)])

            controle = f"""
import json
from pathlib import Path
from planning.recette.isolation import utiliser_base_isolee
from planning.models import RecuDisponibilite
from planning.services import ecritures_disponibilites as service
with utiliser_base_isolee(Path({str(cible)!r})):
    auteur, profil, applique, ouverte, commande = json.loads(Path({str(preuves)!r}).read_text())
    for preuve in (applique, ouverte):
        conflit = service.confirmer_disponibilites(auteur_id=auteur, preuve=preuve)
        assert isinstance(conflit, service.ConflitDisponibilites) and conflit.apercu is None
    assert not RecuDisponibilite.objects.exists()
    nouveau = service.preparer_disponibilites(auteur_id=auteur, profil_id=profil, commande=commande)
    resultat = service.confirmer_disponibilites(auteur_id=auteur, preuve=nouveau.preuve)
    assert resultat['creations'] == 1
    assert service.confirmer_disponibilites(auteur_id=auteur, preuve=nouveau.preuve) == resultat
"""
            verification = self.commande("shell", "-c", controle)
            self.assertEqual(verification.returncode, 0)
