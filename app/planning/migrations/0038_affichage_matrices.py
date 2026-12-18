from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('planning', '0037_longueur_code_statut_disponibilite'),
    ]

    operations = [
        migrations.AddField(
            model_name='preferenceordrematrice',
            name='affichage',
            field=models.JSONField(blank=True, db_default=models.Value({}, models.JSONField()), default=dict),
        ),
    ]
