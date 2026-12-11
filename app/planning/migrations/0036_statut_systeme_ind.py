from django.db import migrations

from . import _protection_ind_0036 as protection


def installer_ind(apps, schema_editor):
    statuts = apps.get_model("planning", "StatutDisponibilite").objects.using(schema_editor.connection.alias)
    collision = statuts.filter(code__iexact="IND").values("pk", "code").first()
    if collision:
        raise RuntimeError(
            f"Migration 0036 refusée : le code {collision['code']!r} (PK {collision['pk']}) "
            "occupe le code réservé IND, quelle que soit sa casse. "
            "Faites valider et libérer manuellement ce code avant de relancer."
        )
    statuts.create(code="IND", libelle="Indisponible", couleur="#808080", actif=True, mobilisable=False)
    protection.creer(schema_editor.execute)


def retirer_ind(apps, schema_editor):
    alias = schema_editor.connection.alias
    statut = apps.get_model("planning", "StatutDisponibilite").objects.using(alias).get(code="IND")
    if statut.deja_utilise is not False or statut.declarations.exists() or statut.couleur != "#808080":
        raise RuntimeError("Retour avant 0036 refusé : le statut système IND a été utilisé ou personnalisé.")
    protection.retirer(schema_editor.execute)
    statut.delete(using=alias)


class Migration(migrations.Migration):
    dependencies = [("planning", "0035_ecritures_disponibilites")]

    operations = [migrations.RunPython(installer_ind, retirer_ind)]
