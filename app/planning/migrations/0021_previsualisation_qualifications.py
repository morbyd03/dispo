import uuid

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("planning", "0020_generation_import"),
    ]

    operations = [
        migrations.CreateModel(
            name="PrevisualisationQualifications",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("identifiant", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("selection", models.JSONField(editable=False)),
                ("empreinte", models.CharField(editable=False, max_length=64)),
                ("expire_le", models.DateTimeField()),
                ("auteur", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,
                                               to=settings.AUTH_USER_MODEL)),
            ],
        ),
    ]
