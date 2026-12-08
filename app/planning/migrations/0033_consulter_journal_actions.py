from django.db import migrations


CODE = "consulter_journal_actions"


def ajouter_permission(apps, schema_editor):
    alias = schema_editor.connection.alias
    type_contenu, _ = apps.get_model("contenttypes", "ContentType").objects.using(alias).get_or_create(
        app_label="planning", model="profilhabilitation",
    )
    apps.get_model("auth", "Permission").objects.using(alias).get_or_create(
        content_type=type_contenu, codename=CODE,
        defaults={"name": "Consulter le journal des actions"},
    )


def retirer_permission(apps, schema_editor):
    apps.get_model("auth", "Permission").objects.using(schema_editor.connection.alias).filter(
        content_type__app_label="planning", content_type__model="profilhabilitation", codename=CODE,
    ).delete()


class Migration(migrations.Migration):
    dependencies = [("planning", "0032_demandes_groupees")]
    operations = [migrations.RunPython(ajouter_permission, retirer_permission)]
