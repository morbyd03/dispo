import uuid

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

from . import _declencheurs_disponibilites_0035 as protection


def preparer_reprise(apps, schema_editor):
    connexion = schema_editor.connection
    table = protection.TABLE
    with connexion.cursor() as c:
        c.execute(f"""
            SELECT 1 FROM {table} a WHERE a.fin <= a.debut OR EXISTS (
                SELECT 1 FROM {table} b WHERE a.profil_id = b.profil_id AND a.id < b.id
                AND a.debut < b.fin AND a.fin > b.debut
            ) LIMIT 1
        """)
        if c.fetchone():
            raise RuntimeError("Disponibilités invalides ou superposées. Inspectez la copie avant la reprise.")
        # Une absence de référence actuelle ne prouve pas l'absence d'usage ancien.
        c.execute(f"""
            UPDATE planning_statutdisponibilite SET deja_utilise = CASE WHEN EXISTS (
                SELECT 1 FROM {table} WHERE statut_id = planning_statutdisponibilite.id
            ) THEN 1 ELSE NULL END
        """)
    apps.get_model("planning", "EpoqueDisponibilites").objects.using(connexion.alias).create(pk=1)
    type_contenu, _ = apps.get_model("contenttypes", "ContentType").objects.using(connexion.alias).get_or_create(
        app_label="planning", model="profilhabilitation",
    )
    for code, nom in DROITS:
        apps.get_model("auth", "Permission").objects.using(connexion.alias).get_or_create(
            content_type=type_contenu, codename=code, defaults={"name": nom},
        )
    protection.creer(schema_editor.execute)


DROITS = (
    ("gerer_disponibilites_autrui", "Gérer les disponibilités d’autrui"),
    ("consulter_historique_disponibilites", "Consulter l’historique des disponibilités d’autrui"),
)


def revenir(apps, schema_editor):
    protection.retirer(schema_editor.execute)
    apps.get_model("auth", "Permission").objects.using(schema_editor.connection.alias).filter(
        content_type__app_label="planning", content_type__model="profilhabilitation",
        codename__in=[code for code, _ in DROITS],
    ).delete()


class Migration(migrations.Migration):
    dependencies = [("planning", "0034_preference_ordre_matrice")]
    operations = [
        migrations.AddField(
            model_name="statutdisponibilite", name="deja_utilise",
            field=models.BooleanField(default=False, editable=False, null=True),
        ),
        migrations.AddIndex(
            model_name="disponibilite",
            index=models.Index(fields=["profil", "debut"], name="dispo_profil_debut_idx"),
        ),
        migrations.CreateModel(
            name="EpoqueDisponibilites",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("version", models.UUIDField(default=uuid.uuid4, editable=False)),
            ],
        ),
        migrations.CreateModel(
            name="RecuDisponibilite",
            fields=[
                ("identifiant", models.UUIDField(editable=False, primary_key=True, serialize=False)),
                ("empreinte", models.CharField(max_length=64)),
                ("resultat", models.JSONField()),
                ("auteur", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to=settings.AUTH_USER_MODEL)),
                ("profil", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to="planning.profilagent")),
            ],
        ),
        migrations.RunPython(preparer_reprise, revenir),
    ]
