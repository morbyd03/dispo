import django.db.models.deletion
from django.db import migrations, models

from ._declencheurs_demandes_0032 import definitions


NATURES = ("grade", "fonction", "qualification")
OPERATIONS = [
    ("modifier", "Correction"), ("attribuer", "Attribution"),
    ("renouveler", "Renouvellement"), ("retirer", "Retrait"),
]
CHOIX_NATURES = [
    ("nom", "Nom"), ("prenom", "Prénom"), ("matricule", "Matricule"),
    ("email", "Adresse e-mail"), ("grade", "Grade"), ("fonction", "Fonction"),
    ("qualification", "Qualification"),
]
ETATS = [
    ("verification", "Nouvelle adresse à vérifier"), ("attente", "En attente"),
    ("acceptee", "Acceptée"), ("partielle", "Partiellement acceptée"), ("refusee", "Refusée"),
    ("annulee", "Annulée"), ("obsolete", "Obsolète"), ("satisfaite", "Déjà satisfaite"),
]


def verifier_transition(apps, schema_editor):
    Demande = apps.get_model("planning", "DemandeProfil")
    nombre = Demande.objects.using(schema_editor.connection.alias).filter(etat="attente").count()
    if nombre:
        raise RuntimeError(
            f"Migration C4-bis bloquée : {nombre} demande(s) administrative(s) en attente. "
            "Traitez-les ou faites-les annuler dans C4 avant de migrer."
        )


def conserver_historique(apps, schema_editor):
    alias = schema_editor.connection.alias
    Demande = apps.get_model("planning", "DemandeProfil")
    Element = apps.get_model("planning", "ElementDemandeProfil")
    elements = []
    for demande in Demande.objects.using(alias).filter(nature__in=NATURES).order_by("pk").iterator():
        decision = {"acceptee": "accepte", "refusee": "refuse"}.get(demande.etat, "")
        elements.append(Element(
            demande_id=demande.pk, nature=demande.nature, reference=demande.reference,
            operation=demande.operation, libelle_reference=demande.libelle_reference,
            libelle_officielle_origine=demande.libelle_officielle_origine,
            officielle=demande.officielle, proposee=demande.proposee, decision=decision,
            motif=demande.commentaire_decision if decision == "refuse" else "",
        ))
        if len(elements) == 500:
            Element.objects.using(alias).bulk_create(elements)
            elements.clear()
    Element.objects.using(alias).bulk_create(elements)

    Permission = apps.get_model("auth", "Permission")
    Permission.objects.using(alias).filter(
        content_type__app_label="planning", content_type__model="profilhabilitation",
        codename="traiter_demande_identite",
    ).delete()


def verifier_retour(apps, schema_editor):
    Demande = apps.get_model("planning", "DemandeProfil")
    if Demande.objects.using(schema_editor.connection.alias).filter(nature__in=NATURES, operation="").exists():
        raise RuntimeError("Retour à C4 bloqué : restaurez une sauvegarde antérieure à C4-bis.")


class Migration(migrations.Migration):
    dependencies = [("planning", "0031_journal_date_idx")]

    operations = [
        migrations.RunPython(verifier_transition, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="demandeprofil", name="etat",
            field=models.CharField(max_length=16, db_index=True, choices=ETATS),
        ),
        migrations.AlterField(
            model_name="demandeprofil", name="operation",
            field=models.CharField(max_length=16, choices=OPERATIONS, blank=True),
        ),
        migrations.RemoveConstraint(
            model_name="demandeprofil", name="dispo_demande_profil_ouverte_unique",
        ),
        migrations.AddConstraint(
            model_name="demandeprofil",
            constraint=models.UniqueConstraint(
                fields=("demandeur", "nature", "reference"),
                condition=models.Q(etat="verification") | models.Q(etat="attente", nature="grade"),
                name="dispo_demande_profil_ouverte_unique",
            ),
        ),
        migrations.CreateModel(
            name="ElementDemandeProfil",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nature", models.CharField(max_length=16, choices=CHOIX_NATURES)),
                ("reference", models.PositiveBigIntegerField(default=0)),
                ("operation", models.CharField(max_length=16, choices=OPERATIONS)),
                ("libelle_reference", models.CharField(max_length=200)),
                ("libelle_categorie", models.CharField(max_length=150, blank=True)),
                ("libelle_officielle_origine", models.CharField(max_length=200, blank=True)),
                ("officielle", models.JSONField(null=True)),
                ("proposee", models.JSONField(null=True)),
                ("reserve_pour", models.PositiveBigIntegerField(null=True)),
                ("decision", models.CharField(max_length=8, choices=[("accepte", "Accepté"), ("refuse", "Refusé")],
                                              blank=True)),
                ("motif", models.CharField(max_length=1000, blank=True)),
                ("bilan", models.JSONField(null=True)),
                ("demande", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                              related_name="elements", to="planning.demandeprofil")),
            ],
            options={
                "ordering": ["pk"],
                "constraints": [
                    models.UniqueConstraint(fields=("demande", "reference"), name="element_demande_cible_unique"),
                    models.UniqueConstraint(
                        fields=("reserve_pour", "nature", "reference"),
                        condition=models.Q(reserve_pour__isnull=False), name="element_demande_reserve_unique",
                    ),
                ],
            },
        ),
        migrations.CreateModel(
            name="RevisionSituationDemande",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nature", models.CharField(max_length=16)),
                ("profil", models.PositiveBigIntegerField()),
                ("reference", models.PositiveBigIntegerField()),
                ("revision", models.PositiveBigIntegerField()),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(fields=("nature", "profil", "reference"),
                                            name="revision_situation_demande_unique"),
                ],
            },
        ),
        migrations.RunPython(conserver_historique, verifier_retour),
        migrations.RunSQL(
            list(definitions().values()),
            [f"DROP TRIGGER {nom}" for nom in definitions()],
        ),
    ]
