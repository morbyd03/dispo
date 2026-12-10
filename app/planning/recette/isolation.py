"""Isolation explicite des deux commandes de recette B4."""

import os
from contextlib import contextmanager
from hashlib import file_digest
from pathlib import Path

from django.core.management.base import CommandError
from django.db import connection


BASE = "db.sqlite3"
MANIFESTE = "jeu-b4.json"


def exiger_recette_isolee():
    if os.environ.get("DISPO_B4_ISOLE") != "1":
        raise CommandError("Réservé à la recette isolée. Définissez DISPO_B4_ISOLE=1 dans cet environnement.")
    if connection.vendor != "sqlite" or connection.connection is not None:
        raise CommandError("Une connexion SQLite de recette non ouverte est nécessaire.")


@contextmanager
def utiliser_base_isolee(chemin):
    exiger_recette_isolee()
    ancienne_base = connection.settings_dict["NAME"]
    connection.settings_dict["NAME"] = str(chemin)
    try:
        yield
    finally:
        connection.close()
        connection.settings_dict["NAME"] = ancienne_base


def dossier_neuf(nom):
    chemin = Path(nom).expanduser().absolute()
    try:
        chemin.mkdir(mode=0o700)
    except OSError as erreur:
        raise CommandError(f"Le dossier doit être neuf et son parent accessible : {chemin}") from erreur
    return chemin


def sha256_fichier(chemin):
    with chemin.open("rb") as fichier:
        return file_digest(fichier, "sha256").hexdigest()
