import uuid

from django.db import migrations, models


GALONS_INITIAUX = {
    "SAP1": "sapeur-premiere-classe.svg", "CPL": "caporal.svg", "CCH": "caporal-chef.svg",
    "SGT": "sergent.svg", "SCH": "sergent-chef.svg", "ADJ": "adjudant.svg",
    "ADC": "adjudant-chef.svg", "LTN": "lieutenant.svg", "CNE": "capitaine.svg",
    "CDT": "commandant.svg", "LCL": "lieutenant-colonel.svg", "COL": "colonel.svg",
}


def initialiser_referentiels(apps, schema_editor):
    alias = schema_editor.connection.alias
    for nom in ("Grade", "FonctionAgent", "Competence"):
        objets = apps.get_model("planning", nom).objects.using(alias)
        for pk in objets.order_by().values_list("pk", flat=True).iterator():
            objets.filter(pk=pk).update(version=uuid.uuid4())

    grades = apps.get_model("planning", "Grade").objects.using(alias)
    for code, galon in GALONS_INITIAUX.items():
        grades.filter(code=code, galon="").update(galon=galon)


class Migration(migrations.Migration):
    dependencies = [("planning", "0024_statuts_disponibilite")]

    operations = [
        migrations.AddField(
            model_name=modele,
            name="version",
            field=models.UUIDField(default=uuid.uuid4, editable=False),
        )
        for modele in ("grade", "fonctionagent", "competence")
    ] + [migrations.RunPython(initialiser_referentiels, migrations.RunPython.noop)]
