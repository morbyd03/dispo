from django.core.checks import Error, Tags, register
from django.db import connections
from django.db.migrations.recorder import MigrationRecorder

from .migrations import _declencheurs_import_0020 as protection
from .migrations import _declencheurs_matricules_0023 as protection_matricules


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


@register(Tags.database)
def verifier_declencheurs_matricules(app_configs, databases=None, **kwargs):
    erreurs = []
    for alias in databases or ():
        connexion = connections[alias]
        appliquees = MigrationRecorder(connexion).applied_migrations()
        if ("planning", "0023_unicite_matricule_numerique") not in appliquees:
            continue
        anomalies = protection_matricules.anomalies(protection_matricules.lire_declencheurs(connexion))
        if anomalies:
            erreurs.append(Error(
                f"Déclencheurs d’unicité des matricules absents ou modifiés sur {alias} : {', '.join(anomalies)}.",
                id="planning.E002",
            ))
    return erreurs
