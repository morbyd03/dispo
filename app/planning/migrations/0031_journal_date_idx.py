from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("planning", "0030_fonction_profil_propose")]

    operations = [
        migrations.AddIndex(
            model_name="journalaction",
            index=models.Index(fields=["-date_action", "-id"], name="journal_date_idx"),
        ),
    ]
