from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.core.validators import MinValueValidator, RegexValidator
from django.db.models.functions import Lower


class Grade(models.Model):
    code = models.CharField(
        max_length=12,
        unique=True,
        validators=[
            RegexValidator(
                regex=r"^[A-Z0-9]+\Z",
                message="Utilisez uniquement des lettres majuscules et des chiffres.",
            ),
        ],
        verbose_name="Code du grade",
    )
    nom = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Appellation",
    )
    ordre = models.PositiveSmallIntegerField(
        default=0,
        verbose_name="Ordre hiérarchique",
    )
    galon = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Fichier du galon",
    )
    active = models.BooleanField(
        default=True,
        verbose_name="Actif",
    )

    version = models.UUIDField(default=uuid4, editable=False)

    class Meta:
        ordering = ["-ordre", "nom"]
        verbose_name = "Grade"
        verbose_name_plural = "Grades"

    def __str__(self):
        return f"{self.code} - {self.nom}"


class FonctionAgent(models.Model):
    nom = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Fonction",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description",
    )
    active = models.BooleanField(
        default=True,
        verbose_name="Active",
    )
    profil_habilitation = models.ForeignKey(
        "ProfilHabilitation", on_delete=models.PROTECT, null=True, blank=True,
        related_name="fonctions_associees", verbose_name="Profil d’habilitations proposé",
    )

    version = models.UUIDField(default=uuid4, editable=False)

    class Meta:
        ordering = ["nom"]
        verbose_name = "Fonction"
        verbose_name_plural = "Fonctions"

    def __str__(self):
        return self.nom


class ProfilAgent(models.Model):
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profil_agent",
        verbose_name="Utilisateur",
    )

    grade = models.ForeignKey(
        Grade,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="agents",
        verbose_name="Grade",
    )
    telephone = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="Téléphone",
    )
    photo = models.CharField(max_length=36, blank=True, editable=False)
    fonctions = models.ManyToManyField(
        FonctionAgent,
        blank=True,
        related_name="agents",
        verbose_name="Fonctions dans le centre",
    )

    def __str__(self):
        return self.utilisateur.get_full_name() or self.utilisateur.username

    class Meta:
        verbose_name = "Profil agent"
        verbose_name_plural = "Profils agents"


valider_couleur_statut = RegexValidator(
    r"\A#[0-9A-Fa-f]{6}\Z",
    "Saisissez une couleur RGB au format #RRGGBB.",
)


class StatutDisponibilite(models.Model):
    CODE_IND = "IND"
    LONGUEUR_CODE = 6

    code = models.CharField(
        max_length=LONGUEUR_CODE,
        validators=[RegexValidator(
            r"\A[A-Za-z0-9][A-Za-z0-9_-]*\Z",
            "Le code doit commencer par une lettre ou un chiffre et peut contenir des tirets.",
        )],
    )
    libelle = models.CharField("Libellé", max_length=100)
    description = models.TextField(blank=True)
    couleur = models.CharField(max_length=7, validators=[valider_couleur_statut])
    priorite = models.PositiveIntegerField(
        "Priorité", null=True, blank=True, validators=[MinValueValidator(1)],
    )
    mobilisable = models.BooleanField(default=True)
    actif = models.BooleanField(default=True)
    # None désigne un historique incomplet sur une installation existante.
    deja_utilise = models.BooleanField(null=True, default=False, editable=False)
    version = models.UUIDField(default=uuid4, editable=False)

    class Meta:
        verbose_name = "Statut de disponibilité"
        verbose_name_plural = "Statuts de disponibilité"
        ordering = [models.F("priorite").asc(nulls_last=True), "code", "pk"]
        constraints = [
            models.UniqueConstraint(
                Lower("code"), name="statut_disponibilite_code_unique",
                violation_error_message="Ce code est déjà utilisé, quelle que soit sa casse.",
            ),
            models.CheckConstraint(
                condition=models.Q(priorite__isnull=True) | models.Q(priorite__gte=1),
                name="statut_disponibilite_priorite_positive",
            ),
        ]

    def clean(self):
        super().clean()
        from django.core.exceptions import ValidationError

        if not (self.libelle or "").strip():
            raise ValidationError({"libelle": "Le libellé est obligatoire."})

    @property
    def est_systeme(self):
        return self.code == self.CODE_IND

    @property
    def couleur_affichage(self):
        # Les imports SQL et le shell peuvent contourner les validateurs Django.
        from django.core.exceptions import ValidationError

        try:
            valider_couleur_statut(self.couleur)
        except ValidationError:
            return "#808080"
        return self.couleur

    def __str__(self):
        nom = self.code if self.code == self.libelle else f"{self.code} — {self.libelle}"
        return nom if self.actif else f"{nom} (archivé)"


class Disponibilite(models.Model):
    profil = models.ForeignKey(
        ProfilAgent,
        on_delete=models.PROTECT,
        related_name="disponibilites_operationnelles",
        verbose_name="Profil agent",
    )
    statut = models.ForeignKey(
        StatutDisponibilite,
        on_delete=models.PROTECT,
        related_name="declarations",
        verbose_name="Statut",
    )

    debut = models.DateTimeField(
        verbose_name="Début de disponibilité",
    )

    fin = models.DateTimeField(
        verbose_name="Fin de disponibilité",
    )

    cree_le = models.DateTimeField(
        auto_now_add=True,
    )

    modifie_le = models.DateTimeField(
        auto_now=True,
    )

    def clean(self):
        from django.core.exceptions import ValidationError

        super().clean()

        if self.debut and self.fin and self.fin <= self.debut:
            raise ValidationError({
                "fin": "La fin doit être postérieure au début."
            })

    def __str__(self):
        return (
            f"{self.profil} : "
            f"{self.debut:%d/%m/%Y %H:%M} - "
            f"{self.fin:%d/%m/%Y %H:%M}"
        )

    class Meta:
        verbose_name = "Disponibilité"
        verbose_name_plural = "Disponibilités"
        ordering = ["debut"]
        indexes = [models.Index(fields=["profil", "debut"], name="dispo_profil_debut_idx")]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(fin__gt=models.F("debut")),
                name="disponibilite_fin_apres_debut",
            ),
        ]


class RecuDisponibilite(models.Model):
    identifiant = models.UUIDField(primary_key=True, editable=False)
    auteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    profil = models.ForeignKey(ProfilAgent, on_delete=models.PROTECT)
    empreinte = models.CharField(max_length=64)
    resultat = models.JSONField()


class EpoqueDisponibilites(models.Model):
    version = models.UUIDField(default=uuid4, editable=False)


def normaliser_nom_categorie(nom):
    return " ".join((nom or "").split())


class CategorieQualification(models.Model):
    nom = models.CharField(max_length=100)
    nom_normalise = models.TextField(unique=True, editable=False)
    description = models.TextField(blank=True)
    ordre = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    version = models.UUIDField(default=uuid4, editable=False)

    class Meta:
        ordering = ["ordre", "nom", "pk"]
        verbose_name = "Catégorie de qualifications"
        verbose_name_plural = "Catégories de qualifications"
        constraints = [
            models.CheckConstraint(
                condition=~models.Q(nom_normalise=""), name="categorie_qualification_nom_non_vide",
            ),
        ]

    def preparer_nom(self):
        self.nom = normaliser_nom_categorie(self.nom)
        self.nom_normalise = self.nom.casefold()

    def clean_fields(self, exclude=None):
        self.preparer_nom()
        super().clean_fields(exclude=exclude)

    def clean(self):
        if self.nom_normalise and type(self).objects.exclude(pk=self.pk).filter(
            nom_normalise=self.nom_normalise,
        ).exists():
            raise ValidationError({"nom": "Ce nom de catégorie est déjà utilisé."})

    def save(self, *args, update_fields=None, **kwargs):
        if update_fields is None or "nom" in update_fields:
            self.preparer_nom()
            if update_fields is not None:
                update_fields = {*update_fields, "nom_normalise"}
        super().save(*args, update_fields=update_fields, **kwargs)

    @property
    def libelle(self):
        return self.nom if self.active else f"{self.nom} (archivée)"

    def __str__(self):
        return self.nom


def ordre_categories_qualifications(prefixe=""):
    return (
        models.F(prefixe + "categorie__ordre").asc(nulls_last=True),
        prefixe + "categorie__nom",
        prefixe + "categorie_id",
    )


ORDRE_CATEGORIES_QUALIFICATIONS = ordre_categories_qualifications()


class Competence(models.Model):
    code = models.SlugField(max_length=100, unique=True)
    nom = models.CharField(max_length=150, unique=True)
    categorie = models.ForeignKey(
        CategorieQualification, on_delete=models.PROTECT, related_name="qualifications",
        null=True, blank=True,
    )
    description = models.TextField(blank=True)
    active = models.BooleanField(default=True)

    version = models.UUIDField(default=uuid4, editable=False)

    class Meta:
        ordering = [*ORDRE_CATEGORIES_QUALIFICATIONS, "nom", "pk"]
        verbose_name = "Compétence"
        verbose_name_plural = "Compétences"

    def clean(self):
        if self.categorie_id and CategorieQualification.objects.filter(pk=self.categorie_id, active=False).exists():
            if not self.pk or not type(self).objects.filter(pk=self.pk, categorie_id=self.categorie_id).exists():
                raise ValidationError({"categorie": "Sélectionnez une catégorie active ou Sans catégorie."})

    @property
    def libelle_categorie(self):
        return self.categorie.libelle if self.categorie_id else "Sans catégorie"

    @property
    def etat_categorie(self):
        return (self.categorie_id, str(self.categorie.version)) if self.categorie_id else None

    def __str__(self):
        return self.nom


class CompetenceAgent(models.Model):
    profil = models.ForeignKey(
        ProfilAgent,
        on_delete=models.PROTECT,
        related_name="attributions_competences",
        verbose_name="Profil agent",
    )

    competence = models.ForeignKey(
        Competence,
        on_delete=models.PROTECT,
        related_name="attributions",
    )
    date_validation = models.DateField(
        null=True,
        blank=True,
    )
    date_expiration = models.DateField(
        null=True,
        blank=True,
    )
    valide_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="competences_validees",
    )

    class Meta:
        ordering = ["competence__nom"]
        verbose_name = "Compétence d'un agent"
        verbose_name_plural = "Compétences des agents"
        constraints = [
            models.UniqueConstraint(
                fields=["profil", "competence"],
                name="unique_competence_par_profil",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(date_validation__isnull=True)
                    | models.Q(date_expiration__isnull=True)
                    | models.Q(
                        date_expiration__gte=models.F("date_validation")
                    )
                ),
                name="competence_dates_coherentes",
            ),
        ]

    def __str__(self):
        return f"{self.profil} - {self.competence}"


class JournalAction(models.Model):

    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="actions_journalisees",
    )

    action = models.CharField(max_length=100)

    type_objet = models.CharField(max_length=100)

    objet_id = models.PositiveBigIntegerField()

    details = models.JSONField(default=dict, blank=True)

    date_action = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_action", "-pk"]
        verbose_name = "Action journalisée"
        verbose_name_plural = "Actions journalisées"

        indexes = [
            models.Index(
                fields=["type_objet", "objet_id"],
                name="journal_objet_idx",
            ),
            models.Index(fields=["-date_action", "-id"], name="journal_date_idx"),
        ]

    def __str__(self):
        return f"{self.action} - {self.type_objet} #{self.objet_id}"


class ConfirmationImport(models.Model):

    empreinte = models.CharField(
        max_length=64,
        unique=True,
        editable=False,
    )

    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="imports_confirmes",
    )

    date_confirmation = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-date_confirmation"]
        verbose_name = "Confirmation d'import"
        verbose_name_plural = "Confirmations d'import"

    def __str__(self):
        return f"Import #{self.pk}"


class SecuriteCompte(models.Model):
    generation_import = models.UUIDField(default=uuid4, editable=False)
    changement_mot_de_passe_requis = models.BooleanField(default=False, editable=False)
    mot_de_passe_administre = models.BooleanField(default=False, editable=False)
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="securite_compte",
        verbose_name="Utilisateur",
    )

    version = models.PositiveBigIntegerField(
        default=0,
        editable=False,
        verbose_name="Version de sécurité",
    )

    modifie_le = models.DateTimeField(
        auto_now=True,
        verbose_name="Dernière modification",
    )

    def __str__(self):
        return f"Sécurité du compte {self.utilisateur_id}"

    class Meta:
        verbose_name = "Sécurité du compte"
        verbose_name_plural = "Sécurité des comptes"


class CompteurSecurite(models.Model):
    cle = models.CharField(max_length=64, primary_key=True)
    nombre = models.PositiveIntegerField()
    expire_le = models.DateTimeField(db_index=True)


class DemandeRecuperation(models.Model):
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True,
    )
    empreinte = models.CharField(max_length=64, blank=True)
    domaine = models.CharField(max_length=255)
    https = models.BooleanField()
    expire_le = models.DateTimeField(db_index=True)


class ImportAgentTemporaire(models.Model):
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="import_agent_temporaire",
    )

    identifiant = models.CharField(
        max_length=32,
        unique=True,
        editable=False,
    )

    contenu = models.BinaryField(
        editable=False,
    )

    jeton = models.TextField(
        editable=False,
    )

    version_securite = models.PositiveBigIntegerField(
        editable=False,
    )

    cree_le = models.DateTimeField(
        auto_now_add=True,
    )

    expire_le = models.DateTimeField(
        db_index=True,
    )

    def __str__(self):
        return f"Import temporaire {self.identifiant}"

    class Meta:
        verbose_name = "Import temporaire des agents"
        verbose_name_plural = "Imports temporaires des agents"


class PrevisualisationQualifications(models.Model):
    auteur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    identifiant = models.UUIDField(default=uuid4, unique=True, editable=False)
    selection = models.JSONField(editable=False)
    empreinte = models.CharField(max_length=64, editable=False)
    expire_le = models.DateTimeField()


class DemandeProfil(models.Model):
    class Nature(models.TextChoices):
        NOM = "nom", "Nom"
        PRENOM = "prenom", "Prénom"
        MATRICULE = "matricule", "Matricule"
        EMAIL = "email", "Adresse e-mail"
        GRADE = "grade", "Grade"
        FONCTION = "fonction", "Fonction"
        QUALIFICATION = "qualification", "Qualification"

    class Etat(models.TextChoices):
        VERIFICATION = "verification", "Nouvelle adresse à vérifier"
        ATTENTE = "attente", "En attente"
        ACCEPTEE = "acceptee", "Acceptée"
        PARTIELLE = "partielle", "Partiellement acceptée"
        REFUSEE = "refusee", "Refusée"
        ANNULEE = "annulee", "Annulée"
        OBSOLETE = "obsolete", "Obsolète"
        SATISFAITE = "satisfaite", "Déjà satisfaite"
        # C6-O06 (C6.6) : clôtures des dossiers décidés élément par élément.
        CLASSEE = "classee", "Classée sans suite"
        CLOTUREE = "cloturee", "Clôturée"

    class Operation(models.TextChoices):
        MODIFIER = "modifier", "Correction"
        ATTRIBUER = "attribuer", "Attribution"
        RENOUVELER = "renouveler", "Renouvellement"
        RETIRER = "retirer", "Retrait"

    EN_COURS = (Etat.VERIFICATION, Etat.ATTENTE)
    demandeur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    validateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="decisions_profil",
    )
    nature = models.CharField(max_length=16, choices=Nature.choices)
    # Valeurs scalaires des dossiers C4 et de la vérification d’adresse.
    operation = models.CharField(max_length=16, choices=Operation.choices, blank=True)
    reference = models.PositiveBigIntegerField(default=0)
    libelle_reference = models.CharField(max_length=200, blank=True)
    libelle_officielle_origine = models.CharField(max_length=200, blank=True)
    profil_origine = models.PositiveBigIntegerField()
    officielle = models.JSONField(null=True)
    proposee = models.JSONField(null=True)
    commentaire = models.CharField(max_length=1000, blank=True)
    etat = models.CharField(max_length=16, choices=Etat.choices, db_index=True)
    cree_le = models.DateTimeField(auto_now_add=True)
    traite_le = models.DateTimeField(null=True)
    commentaire_decision = models.CharField(max_length=1000, blank=True)
    preuve_email = models.CharField(max_length=64, blank=True, editable=False)
    preuve_expire_le = models.DateTimeField(null=True, editable=False)
    contexte_email = models.CharField(max_length=64, blank=True, editable=False)

    @property
    def annulable(self):
        return self.etat in self.EN_COURS

    class Meta:
        ordering = ["-cree_le", "-pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["demandeur", "nature", "reference"],
                condition=models.Q(etat="verification") | models.Q(etat="attente", nature="grade"),
                name="dispo_demande_profil_ouverte_unique",
            ),
        ]


class ElementDemandeProfil(models.Model):
    class Decision(models.TextChoices):
        ACCEPTE = "accepte", "Accepté"
        REFUSE = "refuse", "Refusé"
        # Sans objet ou situation changée depuis le dépôt : aucune écriture métier (C6-O06).
        CLASSE = "classe", "Classé sans suite"

    demande = models.ForeignKey(DemandeProfil, on_delete=models.CASCADE, related_name="elements")
    nature = models.CharField(max_length=16, choices=DemandeProfil.Nature.choices)
    reference = models.PositiveBigIntegerField(default=0)
    operation = models.CharField(max_length=16, choices=DemandeProfil.Operation.choices)
    libelle_reference = models.CharField(max_length=200)
    libelle_categorie = models.CharField(max_length=150, blank=True)
    libelle_officielle_origine = models.CharField(max_length=200, blank=True)
    officielle = models.JSONField(null=True)
    proposee = models.JSONField(null=True)
    # La clé de réservation est le demandeur. Elle est libérée à la clôture.
    reserve_pour = models.PositiveBigIntegerField(null=True)
    decision = models.CharField(max_length=8, choices=Decision.choices, blank=True)
    motif = models.CharField(max_length=1000, blank=True)
    bilan = models.JSONField(null=True)
    # C6-O06 (C6.6) : justification facultative de l'agent, décision datée et signée par élément.
    # Vides pour les dossiers antérieurs, dont le commentaire global reste lisible sur la demande.
    justification = models.CharField(max_length=1000, blank=True, default="")
    traite_le = models.DateTimeField(null=True, blank=True)
    validateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="decisions_elements_profil",
    )

    class Meta:
        ordering = ["pk"]
        constraints = [
            models.UniqueConstraint(fields=["demande", "reference"], name="element_demande_cible_unique"),
            models.UniqueConstraint(
                fields=["reserve_pour", "nature", "reference"],
                condition=models.Q(reserve_pour__isnull=False), name="element_demande_reserve_unique",
            ),
        ]


class RevisionSituationDemande(models.Model):
    # Clé durable, même lorsque l’attribution a été supprimée.
    nature = models.CharField(max_length=16)
    profil = models.PositiveBigIntegerField()
    reference = models.PositiveBigIntegerField()
    revision = models.PositiveBigIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["nature", "profil", "reference"], name="revision_situation_demande_unique"),
        ]


class PrevisualisationFonctions(models.Model):
    auteur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    identifiant = models.UUIDField(default=uuid4, unique=True, editable=False)
    selection = models.JSONField(editable=False)
    empreinte = models.CharField(max_length=64, editable=False)
    expire_le = models.DateTimeField()


class ProfilHabilitation(models.Model):
    groupe = models.OneToOneField(
        "auth.Group", on_delete=models.PROTECT, related_name="profil_habilitation",
    )
    nom = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True, max_length=1000)
    archive = models.BooleanField(default=False)
    revision = models.UUIDField(default=uuid4, editable=False)

    class Meta:
        ordering = ["nom"]
        default_permissions = ()

    def __str__(self):
        return self.nom


class ConfirmationHabilitations(models.Model):
    identifiant = models.UUIDField(default=uuid4, unique=True, editable=False)
    auteur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    operation = models.JSONField()
    empreinte = models.CharField(max_length=64)
    expire_le = models.DateTimeField(db_index=True)


class PreferenceOrdreMatrice(models.Model):
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    matrice = models.CharField(max_length=20)
    ordre = models.JSONField(default=list, blank=True)
    # Valeur par défaut portée aussi par la base : une image antérieure peut encore créer une préférence.
    affichage = models.JSONField(default=dict, db_default=models.Value({}, models.JSONField()), blank=True)
    revision = models.UUIDField(default=uuid4, editable=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["utilisateur", "matrice"], name="ordre_matrice_utilisateur_unique"),
        ]


class PreferenceCalendrierMobile(models.Model):
    """Préférences C6-O03 du calendrier personnel sur mobile, rattachées au compte.

    Seules les clés et valeurs connues de ``preferences_calendrier`` sont enregistrées ;
    la densité d'affichage reste mémorisée par l'appareil.
    """
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="preference_calendrier_mobile",
    )
    reglages = models.JSONField(default=dict, db_default=models.Value({}, models.JSONField()), blank=True)
    revision = models.UUIDField(default=uuid4, editable=False)
