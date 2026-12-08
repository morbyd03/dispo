from django import forms
from django.db.models import Q

from .models import Competence, DemandeProfil, FonctionAgent, Grade
from .services.profil import TAILLE_MAX_PHOTO


Nature = DemandeProfil.Nature
Operation = DemandeProfil.Operation


class TelephonePersonnelForm(forms.Form):
    telephone = forms.CharField(label="Téléphone", max_length=30, required=False, widget=forms.TextInput(
        attrs={"type": "tel", "autocomplete": "tel", "id": "id_telephone_personnel"},
    ))


class PhotoPersonnelleForm(forms.Form):
    photo = forms.FileField(label="Photo", widget=forms.ClearableFileInput(attrs={
        "accept": "image/jpeg,image/png,image/webp",
    }))

    def clean_photo(self):
        photo = self.cleaned_data["photo"]
        if photo.size > TAILLE_MAX_PHOTO:
            raise forms.ValidationError("La photo doit peser au plus 10 Mo.")
        return photo


class ChoixReferentiels(forms.ModelMultipleChoiceField):
    def label_from_instance(self, objet):
        libelle = f"{objet.nom} (archivée)" if not objet.active else objet.nom
        if isinstance(objet, Competence):
            return f"{libelle} · {objet.libelle_categorie}"
        return libelle


class DemandeProfilForm(forms.Form):
    commentaire = forms.CharField(
        label="Commentaire (facultatif)", max_length=1000, required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, nature, profil, **kwargs):
        super().__init__(*args, **kwargs)
        self.nature = nature
        if nature == Nature.GRADE:
            self.fields["valeur"] = forms.ModelChoiceField(
                label="Grade proposé", queryset=Grade.objects.filter(active=True),
            )
        elif nature == Nature.FONCTION:
            self.fields["valeur"] = ChoixReferentiels(
                label="Fonctions", queryset=FonctionAgent.objects.filter(
                    Q(active=True) | Q(agents=profil),
                ).distinct(), widget=forms.CheckboxSelectMultiple,
            )
        elif nature == Nature.QUALIFICATION:
            self.fields["valeur"] = ChoixReferentiels(
                label="Qualifications", queryset=Competence.objects.filter(
                    Q(active=True) | Q(attributions__profil=profil),
                ).select_related("categorie").distinct(), widget=forms.CheckboxSelectMultiple,
            )
        else:
            self.fields["valeur"] = forms.CharField(
                label=f"{Nature(nature).label} proposé", max_length=150,
            )

        if nature in {Nature.FONCTION, Nature.QUALIFICATION}:
            self.fields["operation"] = forms.ChoiceField(label="Opération", choices=[
                (operation, libelle) for operation, libelle in Operation.choices
                if nature == Nature.QUALIFICATION or operation in {Operation.ATTRIBUER, Operation.RETIRER}
            ])
        if nature == Nature.QUALIFICATION:
            for champ, libelle in (("debut", "Date de validation"), ("fin", "Date d’expiration")):
                self.fields[champ] = forms.DateField(
                    label=libelle, required=False, widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
                )
        self.order_fields(["operation", "valeur", "debut", "fin", "commentaire"])

    def valeurs(self):
        valeur = self.cleaned_data["valeur"]
        if self.nature in {Nature.FONCTION, Nature.QUALIFICATION}:
            return [element.pk for element in valeur]
        return [valeur.pk if self.nature == Nature.GRADE else valeur]


class ChangementEmailForm(forms.Form):
    valeur = forms.EmailField(label="Nouvelle adresse e-mail", max_length=254)
    mot_de_passe = forms.CharField(
        label="Mot de passe actuel", strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )


class VerificationEmailForm(forms.Form):
    code = forms.RegexField(
        r"\A[A-Za-z0-9_-]{43}\Z", label="Code reçu par e-mail",
        min_length=43, max_length=43, widget=forms.PasswordInput(attrs={"autocomplete": "one-time-code"}),
    )


class DecisionProfilForm(forms.Form):
    decision = forms.ChoiceField()
    commentaire = forms.CharField(
        label="Commentaire de décision", max_length=1000, required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    confirmer_personnel = forms.BooleanField(
        label="Je confirme la décision sur ma propre demande", required=False,
    )

    def __init__(self, *args, situation, personnel, **kwargs):
        super().__init__(*args, **kwargs)
        etats = DemandeProfil.Etat
        self.fields["decision"].choices = (
            (situation or etats.ACCEPTEE, "Valider"), (etats.REFUSEE, "Refuser"),
        )
        self.fields["confirmer_personnel"].required = personnel

    def clean(self):
        donnees = super().clean()
        if donnees.get("decision") == DemandeProfil.Etat.REFUSEE and not donnees.get("commentaire"):
            self.add_error("commentaire", "Indiquez le motif du refus.")
        return donnees
