from uuid import uuid4

from django.db import migrations, models


from . import _declencheurs_import_0020 as protection


def ajouter_declencheurs(apps, schema_editor):
    protection.creer(schema_editor.execute)


def retirer_declencheurs(apps, schema_editor):
    protection.retirer(schema_editor.execute)


class Migration(migrations.Migration):
    dependencies = [("planning", "0019_imports_temporaires")]
    operations = [
        migrations.AddField(
            model_name="securitecompte", name="generation_import",
            field=models.UUIDField(default=uuid4, editable=False),
        ),
        migrations.RunPython(ajouter_declencheurs, retirer_declencheurs),
    ]
