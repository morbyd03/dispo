"""Vérification de la migration d'affichage dans une base C2 fictive isolée."""
from hashlib import sha256
import sqlite3

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection

from planning.models import PreferenceOrdreMatrice


def empreinte_base_metier(presence_preference):
    with sqlite3.connect(connection.settings_dict["NAME"]) as base:
        assert base.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not base.execute("PRAGMA foreign_key_check").fetchall()
        tables = {nom for nom, in base.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        assert ("planning_preferenceordrematrice" in tables) == presence_preference
        lignes = [
            ligne for ligne in base.iterdump()
            if "planning_preferenceordrematrice" not in ligne
            and "django_migrations" not in ligne
            and "sqlite_sequence" not in ligne
        ]
        return sha256("\n".join(lignes).encode()).hexdigest()


avant = empreinte_base_metier(False)
call_command("migrate", "planning", "0034", verbosity=0)
assert empreinte_base_metier(True) == avant
utilisateur = get_user_model().objects.filter(username="00701").get()
PreferenceOrdreMatrice.objects.create(utilisateur=utilisateur, matrice="fonctions", ordre=[])
call_command("migrate", "planning", "0033", verbosity=0)
assert empreinte_base_metier(False) == avant
call_command("migrate", "planning", "0034", verbosity=0)
assert empreinte_base_metier(True) == avant
assert not PreferenceOrdreMatrice.objects.exists()
print("0033 → 0034 → 0033 → 0034 : intégrité, clés étrangères et empreinte métier conformes.")
