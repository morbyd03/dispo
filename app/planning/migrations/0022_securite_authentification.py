import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("planning", "0021_previsualisation_qualifications"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="securitecompte",
            name="changement_mot_de_passe_requis",
            field=models.BooleanField(default=False, editable=False),
        ),
        migrations.CreateModel(
            name="CompteurSecurite",
            fields=[
                ("cle", models.CharField(max_length=64, primary_key=True, serialize=False)),
                ("nombre", models.PositiveIntegerField()),
                ("expire_le", models.DateTimeField(db_index=True)),
            ],
        ),
        migrations.CreateModel(
            name="DemandeRecuperation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("empreinte", models.CharField(blank=True, max_length=64)),
                ("domaine", models.CharField(max_length=255)),
                ("https", models.BooleanField()),
                ("expire_le", models.DateTimeField(db_index=True)),
                ("utilisateur", models.ForeignKey(
                    null=True, on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL,
                )),
            ],
        ),
    ]
