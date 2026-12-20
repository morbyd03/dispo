# C6-O06 (C6.6) : justification et décision par élément, classement sans suite.
# Migration additive : aucune donnée existante n'est recopiée ni modifiée.
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('planning', '0039_preference_calendrier_mobile'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='elementdemandeprofil',
            name='justification',
            field=models.CharField(blank=True, default='', max_length=1000),
        ),
        migrations.AddField(
            model_name='elementdemandeprofil',
            name='traite_le',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='elementdemandeprofil',
            name='validateur',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                                    related_name='decisions_elements_profil', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='elementdemandeprofil',
            name='decision',
            field=models.CharField(blank=True, choices=[('accepte', 'Accepté'), ('refuse', 'Refusé'),
                                                        ('classe', 'Classé sans suite')], max_length=8),
        ),
        migrations.AlterField(
            model_name='demandeprofil',
            name='etat',
            field=models.CharField(choices=[
                ('verification', 'Nouvelle adresse à vérifier'), ('attente', 'En attente'), ('acceptee', 'Acceptée'),
                ('partielle', 'Partiellement acceptée'), ('refusee', 'Refusée'), ('annulee', 'Annulée'),
                ('obsolete', 'Obsolète'), ('satisfaite', 'Déjà satisfaite'), ('classee', 'Classée sans suite'),
                ('cloturee', 'Clôturée')], db_index=True, max_length=16),
        ),
    ]
