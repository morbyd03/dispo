from django import forms
from django.db.models import Case, CharField, F, Func, Q, Value, When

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
            profils = profils.alias(
                nom_recherche=TRIS_AGENTS["nom"], prenom_recherche=TRIS_AGENTS["prenom"],
            ).filter(
                Q(nom_recherche__contains=recherche_normalisee)
                | Q(prenom_recherche__contains=recherche_normalisee)
                | Q(utilisateur__username__icontains=recherche)
            )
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


SANS_CATEGORIE = "sans-categorie"


class FiltresMatriceForm(FiltresAgentsForm):
    categorie = forms.TypedChoiceField(
        label="Catégorie de qualifications", required=False,
        coerce=lambda valeur: None if valeur == SANS_CATEGORIE else int(valeur),
    )
    qualification = forms.ModelChoiceField(label="Qualification", queryset=Competence.objects.filter(active=True), required=False)
    desactives = forms.BooleanField(label="Inclure les agents désactivés", required=False)

    def __init__(self, *args, categories, mode_fonctions=False, **kwargs):
        super().__init__(*args, **kwargs)
        if mode_fonctions:
            del self.fields["categorie"], self.fields["qualification"]
            return
        self.fields["categorie"].choices = [("", "Toutes")] + [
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
