from django.core.checks import Error, Tags, register
from django.db import connections
from django.db.migrations.recorder import MigrationRecorder

from .migrations import _declencheurs_import_0020 as protection


@register(Tags.database)
def verifier_declencheurs_import(app_configs, databases=None, **kwargs):
    erreurs = []
    for alias in databases or ():
        connexion = connections[alias]
        if ("planning", "0020_generation_import") not in MigrationRecorder(connexion).applied_migrations():
            continue
        anomalies = protection.controles(protection.lire_declencheurs(connexion))
        if anomalies:
            erreurs.append(Error(
                f"Déclencheurs de révocation absents ou modifiés sur {alias} : {', '.join(anomalies)}.",
                id="planning.E001",
            ))
    return erreurs
