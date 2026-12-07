from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("planning", "0029_categories_qualifications")]
    operations = [
        migrations.AddField(
            model_name="fonctionagent", name="profil_habilitation",
            field=models.ForeignKey(
                "planning.profilhabilitation", on_delete=models.PROTECT, null=True, blank=True,
                related_name="fonctions_associees", verbose_name="Profil d’habilitations proposé",
            ),
        ),
    ]
