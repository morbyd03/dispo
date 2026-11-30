from django.db import migrations

from . import _declencheurs_matricules_0023 as protection


def installer(apps, schema_editor):
    protection.creer(schema_editor.execute)


def retirer(apps, schema_editor):
    protection.retirer(schema_editor.execute)


class Migration(migrations.Migration):
    dependencies = [("planning", "0022_securite_authentification")]

    operations = [migrations.RunPython(installer, retirer)]
