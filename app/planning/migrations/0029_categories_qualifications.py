import uuid

import django.db.models.deletion
from django.db import migrations, models


CODE_HABILITATION = "administrer_categories_qualifications"


def migrer_categories(apps, schema_editor):
    alias = schema_editor.connection.alias
    competences = apps.get_model("planning", "Competence").objects.using(alias)
    categories = apps.get_model("planning", "CategorieQualification").objects.using(alias)
    groupes = {}
    for pk, texte in competences.order_by("pk").values_list("pk", "categorie_texte").iterator():
        nom = " ".join(texte.split())
        if nom:
            _, qualifications = groupes.setdefault(nom.casefold(), (nom, []))
            qualifications.append(pk)

    for cle, (nom, qualifications) in groupes.items():
        categorie = categories.create(nom=nom, nom_normalise=cle)
        competences.filter(pk__in=qualifications).update(categorie_id=categorie.pk)


def restaurer_categories_texte(apps, schema_editor):
    competences = apps.get_model("planning", "Competence").objects.using(schema_editor.connection.alias)
    for competence in competences.exclude(categorie=None).select_related("categorie").order_by("pk").iterator():
        competences.filter(pk=competence.pk).update(categorie_texte=competence.categorie.nom)


def ajouter_habilitation(apps, schema_editor):
    alias = schema_editor.connection.alias
    types = apps.get_model("contenttypes", "ContentType").objects.using(alias)
    permissions = apps.get_model("auth", "Permission").objects.using(alias)
    contenu, _ = types.get_or_create(app_label="planning", model="profilhabilitation")
    permissions.get_or_create(
        content_type=contenu, codename=CODE_HABILITATION,
        defaults={"name": "Administrer les catégories de qualifications"},
    )


def retirer_habilitation(apps, schema_editor):
    permissions = apps.get_model("auth", "Permission").objects.using(schema_editor.connection.alias)
    permissions.filter(
        content_type__app_label="planning", content_type__model="profilhabilitation", codename=CODE_HABILITATION,
    ).delete()


class Migration(migrations.Migration):
    dependencies = [("planning", "0028_habilitations_dispo")]

    operations = [
        migrations.CreateModel(
            name="CategorieQualification",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nom", models.CharField(max_length=100)),
                ("nom_normalise", models.TextField(editable=False, unique=True)),
                ("description", models.TextField(blank=True)),
                ("ordre", models.PositiveIntegerField(default=0)),
                ("active", models.BooleanField(default=True)),
                ("version", models.UUIDField(default=uuid.uuid4, editable=False)),
            ],
            options={
                "ordering": ["ordre", "nom", "pk"],
                "verbose_name": "Catégorie de qualifications",
                "verbose_name_plural": "Catégories de qualifications",
                "constraints": [
                    models.CheckConstraint(
                        condition=~models.Q(nom_normalise=""), name="categorie_qualification_nom_non_vide",
                    ),
                ],
            },
        ),
        migrations.RenameField(model_name="competence", old_name="categorie", new_name="categorie_texte"),
        migrations.AddField(
            model_name="competence", name="categorie",
            field=models.ForeignKey(
                blank=True, null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name="qualifications", to="planning.categoriequalification",
            ),
        ),
        migrations.RunPython(migrer_categories, restaurer_categories_texte),
        migrations.RemoveField(model_name="competence", name="categorie_texte"),
        migrations.AlterModelOptions(
            name="competence",
            options={
                "ordering": [
                    models.F("categorie__ordre").asc(nulls_last=True), "categorie__nom", "categorie_id", "nom", "pk",
                ],
                "verbose_name": "Compétence", "verbose_name_plural": "Compétences",
            },
        ),
        migrations.RunPython(ajouter_habilitation, retirer_habilitation),
    ]
