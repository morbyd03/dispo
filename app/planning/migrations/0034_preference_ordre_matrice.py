import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("planning", "0033_consulter_journal_actions"),
    ]

    operations = [
        migrations.CreateModel(
            name="PreferenceOrdreMatrice",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("matrice", models.CharField(max_length=20)),
                ("ordre", models.JSONField(blank=True, default=list)),
                ("revision", models.UUIDField(default=uuid.uuid4, editable=False)),
                ("utilisateur", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(fields=("utilisateur", "matrice"), name="ordre_matrice_utilisateur_unique"),
                ],
            },
        ),
    ]
