import uuid

import django.core.validators
import django.db.models.deletion
from django.db import migrations, models
from django.db.models.functions import Lower


def initialiser_statuts(apps, schema_editor):
    statuts = apps.get_model("planning", "StatutDisponibilite").objects.using(schema_editor.connection.alias)
    disponibilites = apps.get_model("planning", "Disponibilite").objects.using(schema_editor.connection.alias)
    for code, libelle, couleur, priorite, mobilisable in (
        ("A1", "A1", "#008000", 1, True),
        ("A2", "A2", "#90EE90", 2, True),
        ("D1", "D1", "#007BFF", 3, True),
        ("D2", "D2", "#87CEFA", 4, True),
        ("CONV", "CONV", "#FFA500", 5, True),
        ("INDISPO", "Indisponible", "#808080", None, False),
    ):
        statut = statuts.create(
            code=code, libelle=libelle, couleur=couleur, priorite=priorite, mobilisable=mobilisable,
        )
        if code == "A1":
            disponibilites.update(statut_id=statut.pk)


class Migration(migrations.Migration):
    dependencies = [("planning", "0023_unicite_matricule_numerique")]

    operations = [
        migrations.CreateModel(
            name="StatutDisponibilite",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=32, validators=[django.core.validators.RegexValidator(
                    r"\A[A-Za-z0-9][A-Za-z0-9_-]*\Z",
                    "Le code doit commencer par une lettre ou un chiffre et peut contenir des tirets.",
                )])),
                ("libelle", models.CharField(max_length=100, verbose_name="Libellé")),
                ("description", models.TextField(blank=True)),
                ("couleur", models.CharField(max_length=7, validators=[django.core.validators.RegexValidator(
                    r"\A#[0-9A-Fa-f]{6}\Z", "Saisissez une couleur RGB au format #RRGGBB.",
                )])),
                ("priorite", models.PositiveIntegerField(
                    blank=True, null=True, validators=[django.core.validators.MinValueValidator(1)],
                    verbose_name="Priorité",
                )),
                ("mobilisable", models.BooleanField(default=True)),
                ("actif", models.BooleanField(default=True)),
                ("version", models.UUIDField(default=uuid.uuid4, editable=False)),
            ],
            options={
                "verbose_name": "Statut de disponibilité",
                "verbose_name_plural": "Statuts de disponibilité",
                "ordering": [models.F("priorite").asc(nulls_last=True), "code", "pk"],
                "constraints": [
                    models.UniqueConstraint(
                        Lower("code"), name="statut_disponibilite_code_unique",
                        violation_error_message="Ce code est déjà utilisé, quelle que soit sa casse.",
                    ),
                    models.CheckConstraint(
                        condition=models.Q(priorite__isnull=True) | models.Q(priorite__gte=1),
                        name="statut_disponibilite_priorite_positive",
                    ),
                ],
            },
        ),
        migrations.AddField(
            model_name="disponibilite", name="statut",
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT, related_name="declarations",
                to="planning.statutdisponibilite", verbose_name="Statut",
            ),
        ),
        migrations.RunPython(initialiser_statuts, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="disponibilite", name="statut",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT, related_name="declarations",
                to="planning.statutdisponibilite", verbose_name="Statut",
            ),
        ),
    ]
