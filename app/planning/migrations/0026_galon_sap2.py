from django.db import migrations


def associer_galon_sap2(apps, schema_editor):
    grades = apps.get_model("planning", "Grade").objects.using(schema_editor.connection.alias)
    grades.filter(code="SAP2", galon="").update(galon="sapeur-deuxieme-classe.svg")


class Migration(migrations.Migration):
    dependencies = [("planning", "0025_referentiels_agents")]

    operations = [
        migrations.RunPython(associer_galon_sap2, migrations.RunPython.noop),
    ]
