"""Contrôle du retour à une sauvegarde 0032 et de la reprise du correctif."""

import io
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import _sqlite_maintenance as maintenance


def verifier():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.conf import settings

    with tempfile.TemporaryDirectory(prefix="dispo-c4bis-correctif-") as dossier:
        source = Path(dossier) / "origine.sqlite3"
        restauree = Path(dossier) / "restauree.sqlite3"
        settings.DATABASES["default"]["NAME"] = source
        django.setup()

        from django.contrib.auth.models import Permission, User
        from django.core.management import call_command
        from django.db import connection
        from planning.migrations import _declencheurs_demandes_0032
        from planning.models import FonctionAgent, JournalAction, ProfilAgent
        from planning.services.demandes_profil import creer_demande_groupee

        call_command("migrate", "planning", "0032", verbosity=0, interactive=False)
        compte = User.objects.create_user("00932", email="agent-correctif@example.test")
        ProfilAgent.objects.create(utilisateur=compte)
        fonctions = [FonctionAgent.objects.create(nom=f"Fonction fictive {index}") for index in range(2)]
        demande = creer_demande_groupee(
            auteur_id=compte.pk, nature="fonction",
            propositions=[{"operation": "attribuer", "valeur": f.pk} for f in fonctions],
        )
        donnees = list(demande.elements.values())
        trace = JournalAction.objects.get(action="demande_profil.creer")
        connection.close()
        flux = io.BytesIO()
        with patch.object(maintenance, "BASE", source), patch.object(maintenance.sys, "stdout") as stdout:
            stdout.buffer = flux
            maintenance.sauvegarder()

        call_command("migrate", verbosity=0, interactive=False)
        permission = Permission.objects.get(content_type__model="profilhabilitation",
                                            codename="consulter_journal_actions")
        compte.user_permissions.add(permission)
        connection.close()

        with patch.object(maintenance, "BASE", restauree), patch.object(maintenance.sys, "stdin") as stdin:
            stdin.buffer = io.BytesIO(flux.getvalue())
            maintenance.restaurer()

        connection.settings_dict["NAME"] = restauree
        try:
            assert not Permission.objects.filter(codename="consulter_journal_actions").exists()
            assert list(demande.elements.values()) == donnees
            assert JournalAction.objects.get(pk=trace.pk).details == trace.details
            call_command("migrate", verbosity=0, interactive=False)
            permission = Permission.objects.get(content_type__model="profilhabilitation",
                                                codename="consulter_journal_actions")
            assert not permission.user_set.exists() and not permission.group_set.exists()
            assert not _declencheurs_demandes_0032.anomalies(connection)
        finally:
            connection.close()
        print("Sauvegarde 0032 restaurée, lot et journal conservés, migration 0033 réappliquée sans attribution.")


if __name__ == "__main__":
    verifier()
