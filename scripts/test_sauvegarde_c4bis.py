"""Contrôle d’une restauration C4-bis réelle sur des fichiers temporaires."""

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

    with tempfile.TemporaryDirectory(prefix="dispo-c4bis-") as dossier:
        source = Path(dossier) / "origine.sqlite3"
        destination = Path(dossier) / "restauree.sqlite3"
        settings.DATABASES["default"]["NAME"] = source
        django.setup()

        from django.contrib.auth import get_user_model
        from django.core.management import call_command
        from django.db import connection
        from planning.migrations import _declencheurs_demandes_0032
        from planning.models import DemandeProfil, FonctionAgent, JournalAction, ProfilAgent
        from planning.services.demandes_profil import (
            charger_situations_demandes, contexte_decision, creer_demande_groupee, decider_demande,
            demandes_avec_elements, droits_demandes,
        )

        call_command("migrate", verbosity=0, interactive=False)
        comptes = get_user_model().objects
        auteur = comptes.create_user("00901", email="agent-c4bis@example.test")
        validateur = comptes.create_superuser("gestion-fictive", email="gestion-c4bis@example.test")
        profil = ProfilAgent.objects.create(utilisateur=auteur)
        fonctions = [FonctionAgent.objects.create(nom=f"Fonction fictive {index}") for index in range(2)]
        demande = creer_demande_groupee(
            auteur_id=auteur.pk, nature="fonction", commentaire="Dépôt fictif",
            propositions=[{"operation": "attribuer", "valeur": f.pk} for f in fonctions],
        )
        demande = demandes_avec_elements(DemandeProfil.objects).get(pk=demande.pk)
        premier, second = demande.elements.all()
        decider_demande(
            auteur_id=validateur.pk, identifiant=demande.pk,
            revision=contexte_decision(demande, droits_demandes(validateur), charger_situations_demandes([demande])),
            decisions={premier.pk: ("accepte", ""), second.pk: ("refuse", "Motif fictif")},
            commentaire="Commentaire fictif",
        )
        original = list(demande.elements.values())
        trace = JournalAction.objects.get(action="demande_profil.partielle")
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
            restauree = DemandeProfil.objects.get(pk=demande.pk)
            assert restauree.etat == "partielle"
            assert restauree.commentaire_decision == "Commentaire fictif"
            assert restauree.validateur_id == validateur.pk
            assert list(restauree.elements.values()) == original
            assert list(ProfilAgent.objects.get(pk=profil.pk).fonctions.all()) == [fonctions[0]]
            assert JournalAction.objects.get(pk=trace.pk).details == trace.details
            assert not _declencheurs_demandes_0032.anomalies(connection)
        finally:
            connection.close()
        print("Demande partielle, éléments, décisions, attribution, journal et déclencheurs restaurés.")


if __name__ == "__main__":
    verifier()
