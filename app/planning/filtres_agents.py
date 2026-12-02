from django import forms
from django.db.models import Case, CharField, F, Func, Q, Value, When
from django.db.models.functions import Concat
from django.utils.http import urlencode

from .models import Competence, FonctionAgent, Grade


CRITERES_TRI = (
    ("nom", "Nom"),
    ("prenom", "Prénom"),
    ("matricule", "Matricule"),
    ("grade", "Grade"),
    ("statut", "Statut"),
)


class CleAlphabetique(Func):
    function = "dispo_cle_alphabetique"
    output_field = CharField()


TRIS_AGENTS = {
    "nom": CleAlphabetique("utilisateur__last_name"),
    "prenom": CleAlphabetique("utilisateur__first_name"),
    "matricule": F("utilisateur__username"),
    "grade": F("grade__ordre"),
    "statut": Case(
        When(utilisateur__is_active=False, then=Value(2)),
        When(utilisateur__password__startswith="!", then=Value(0)),
        default=Value(1),
    ),
}


class FiltresAgentsForm(forms.Form):
    recherche = forms.CharField(label="Nom, prénom ou matricule", required=False, max_length=150)
    grade = forms.ModelChoiceField(label="Grade", queryset=Grade.objects.all(), required=False)
    fonction = forms.ModelChoiceField(
        label="Fonction", queryset=FonctionAgent.objects.all(), required=False,
    )
    tri = forms.ChoiceField(label="Trier par", choices=CRITERES_TRI, required=False)
    ordre = forms.ChoiceField(
        label="Ordre",
        choices=(("asc", "Croissant"), ("desc", "Décroissant")),
        required=False,
    )

    @property
    def critere_tri(self):
        return self.cleaned_data.get("tri") or "nom"

    @property
    def ordre_tri(self):
        return self.cleaned_data.get("ordre") or "asc"

    def filtrer(self, profils):
        self.is_valid()
        donnees = getattr(self, "cleaned_data", {})
        recherche = donnees.get("recherche")
        if recherche:
            recherche_normalisee = CleAlphabetique(Value(recherche))
            profils = self.rechercher(profils, recherche, recherche_normalisee)
        if donnees.get("grade"):
            profils = profils.filter(grade=donnees["grade"])
        if donnees.get("fonction"):
            profils = profils.filter(fonctions=donnees["fonction"])

        expression = TRIS_AGENTS[self.critere_tri]
        tri = (
            expression.desc(nulls_last=True)
            if self.ordre_tri == "desc"
            else expression.asc(nulls_last=True)
        )
        return profils.order_by(
            tri, TRIS_AGENTS["nom"], TRIS_AGENTS["prenom"], "utilisateur__username",
        )

    def rechercher(self, profils, recherche, recherche_normalisee):
        return profils.alias(
            nom_recherche=TRIS_AGENTS["nom"], prenom_recherche=TRIS_AGENTS["prenom"],
        ).filter(self.criteres_recherche(recherche, recherche_normalisee))

    def criteres_recherche(self, recherche, recherche_normalisee):
        return (
            Q(nom_recherche__contains=recherche_normalisee)
            | Q(prenom_recherche__contains=recherche_normalisee)
            | Q(utilisateur__username__icontains=recherche)
        )

class FiltresNomsComposesForm(FiltresAgentsForm):
    def rechercher(self, profils, recherche, recherche_normalisee):
        recherche = " ".join(recherche.split())
        profils = profils.alias(
            nom_complet=Concat(TRIS_AGENTS["nom"], Value(" "), TRIS_AGENTS["prenom"]),
            prenom_nom=Concat(TRIS_AGENTS["prenom"], Value(" "), TRIS_AGENTS["nom"]),
        )
        return super().rechercher(profils, recherche, CleAlphabetique(Value(recherche)))

    def criteres_recherche(self, recherche, recherche_normalisee):
        return (
            super().criteres_recherche(recherche, recherche_normalisee)
            | Q(nom_complet__contains=recherche_normalisee) | Q(prenom_nom__contains=recherche_normalisee)
        )


class FiltresAnnuaireForm(FiltresNomsComposesForm):
    recherche = forms.CharField(
        label="Rechercher dans l’annuaire", required=False, max_length=150,
        widget=forms.TextInput(attrs={"type": "search", "placeholder": "Nom, prénom, matricule, e-mail…"}),
    )
    desactives = forms.BooleanField(label="Inclure les agents désactivés", required=False)

    def __init__(self, *args, avec_statut, avec_desactives, **kwargs):
        super().__init__(*args, **kwargs)
        self.avec_statut = avec_statut
        self.fields["grade"].empty_label = "Tous les grades"
        self.fields["fonction"].empty_label = "Toutes les fonctions"
        if not avec_statut:
            self.fields["tri"].choices = [choix for choix in CRITERES_TRI if choix[0] != "statut"]
        if not avec_desactives:
            del self.fields["desactives"]

    def criteres_recherche(self, recherche, recherche_normalisee):
        coordonnees = Q(utilisateur__email__icontains=recherche) | Q(telephone__icontains=recherche)
        if not self.avec_statut:
            coordonnees &= Q(utilisateur__is_active=True)
        return super().criteres_recherche(recherche, recherche_normalisee) | coordonnees

    def filtrer(self, profils):
        profils = super().filtrer(profils)
        if not self.cleaned_data.get("desactives"):
            profils = profils.filter(utilisateur__is_active=True)
        return profils

    def retour(self):
        """Conserve les paramètres reconnus et validés, pour le lien de retour."""
        return urlencode({
            cle: self.data[cle] for cle, valeur in self.cleaned_data.items() if valeur and cle in self.data
        })


SANS_CATEGORIE = "sans-categorie"


class FiltresMatriceForm(FiltresNomsComposesForm):
    recherche = forms.CharField(
        label="Rechercher un agent", required=False, max_length=150,
        widget=forms.TextInput(attrs={"type": "search", "placeholder": "Nom, prénom, matricule…"}),
    )
    categorie = forms.TypedChoiceField(
        label="Catégorie de qualifications", required=False,
        coerce=lambda valeur: None if valeur == SANS_CATEGORIE else int(valeur),
    )
    qualification = forms.ModelChoiceField(label="Qualification", queryset=Competence.objects.filter(active=True), required=False)
    desactives = forms.BooleanField(label="Inclure les agents désactivés", required=False)

    def __init__(self, *args, categories, mode_fonctions=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["grade"].empty_label = "Tous les grades"
        self.fields["fonction"].empty_label = "Toutes les fonctions"
        if mode_fonctions:
            del self.fields["categorie"], self.fields["qualification"]
            return
        self.fields["qualification"].empty_label = "Toutes les qualifications"
        self.fields["categorie"].choices = [("", "Toutes les catégories")] + [
            (identifiant, libelle) for identifiant, libelle in categories.items()
        ]
        categorie = self.data.get("categorie")
        if categorie in categories:
            self.fields["qualification"].queryset = self.fields["qualification"].queryset.filter(
                categorie_id=self.fields["categorie"].coerce(categorie),
            )

    def filtrer(self, profils):
        profils = super().filtrer(profils)
        if not self.cleaned_data.get("desactives"):
            profils = profils.filter(utilisateur__is_active=True)
        return profils
