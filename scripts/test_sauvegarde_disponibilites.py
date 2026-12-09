"""Contrôle d'un reçu et d'une preuve pendant une restauration isolée."""

import io
import os
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import _sqlite_maintenance as maintenance


def verifier():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django
    from django.conf import settings

    with TemporaryDirectory(prefix="dispo-sauvegarde-b2-") as dossier:
        source = Path(dossier) / "origine.sqlite3"
        destination = Path(dossier) / "restauree.sqlite3"
        settings.DATABASES["default"]["NAME"] = source
        django.setup()

        from django.contrib.auth import get_user_model
        from django.contrib.auth.models import Permission
        from django.core.management import call_command
        from django.db import connection
        from django.utils import timezone
        from planning.migrations import _declencheurs_disponibilites_0035 as protection
        from planning.models import Disponibilite, EpoqueDisponibilites, ProfilAgent, RecuDisponibilite, StatutDisponibilite
        from planning.services import ecritures_disponibilites as service

        call_command("migrate", verbosity=0, interactive=False)
        auteur = get_user_model().objects.create_user("test-restauration-b2", email="fictif-b2@example.test")
        droit = Permission.objects.get(content_type__model="profilhabilitation",
                                       codename="consulter_historique_disponibilites")
        auteur.user_permissions.add(droit)
        profil = ProfilAgent.objects.create(utilisateur=auteur)
        statut = StatutDisponibilite.objects.get(code="A1")
        jour = (timezone.localdate() + timedelta(days=2)).isoformat()

        def preparer(debut, fin):
            return service.preparer_disponibilites(
                auteur_id=auteur.pk, profil_id=profil.pk, commande={
                    "type": "declarer", "debut": [jour, debut], "fin": [jour, fin], "statut": statut.pk,
                },
            )

        applique = preparer("08:00", "09:00")
        resultat = service.confirmer_disponibilites(auteur_id=auteur.pk, preuve=applique.preuve)
        ouvert = preparer("11:00", "12:00")
        epoque = EpoqueDisponibilites.objects.get(pk=1).version
        connection.close()
        flux = io.BytesIO()
        with patch.object(maintenance, "BASE", source), patch.object(maintenance.sys, "stdout") as stdout:
            stdout.buffer = flux
            maintenance.sauvegarder()
        with patch.object(maintenance, "BASE", destination), patch.object(maintenance.sys, "stdin") as stdin:
            stdin.buffer = io.BytesIO(flux.getvalue())
            maintenance.restaurer()

        connection.settings_dict["NAME"] = destination
        try:
            assert EpoqueDisponibilites.objects.get(pk=1).version != epoque
            assert RecuDisponibilite.objects.count() == 1
            assert auteur.user_permissions.filter(pk=droit.pk).exists()
            assert protection.lire_declencheurs(connection) == set(protection.NOMS)
            assert service.confirmer_disponibilites(auteur_id=auteur.pk, preuve=applique.preuve) == resultat
            assert service.confirmer_disponibilites(auteur_id=auteur.pk, preuve=ouvert.preuve).apercu is None
            assert Disponibilite.objects.count() == 1
        finally:
            connection.close()
        print("Reçu, droit et déclencheurs restaurés, ancienne preuve ouverte invalidée.")


if __name__ == "__main__":
    verifier()
