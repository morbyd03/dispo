import uuid

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('planning', '0038_affichage_matrices'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='PreferenceCalendrierMobile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('reglages', models.JSONField(blank=True, db_default=models.Value({}, models.JSONField()), default=dict)),
                ('revision', models.UUIDField(default=uuid.uuid4, editable=False)),
                ('utilisateur', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='preference_calendrier_mobile', to=settings.AUTH_USER_MODEL)),
            ],
        ),
    ]
