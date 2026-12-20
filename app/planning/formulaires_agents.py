from itertools import groupby

from django import forms
from django.db.models import Q
from django.utils import timezone

from .models import Grade, FonctionAgent
from . import catalogue_habilitations as cat
from .autorisations import provenance_habilitations
from .identites import (
    normaliser_matricule,
    normaliser_email,
    normaliser_nom,
    normaliser_prenom,
    verifier_matricule_unique,
)
from .qualifications import LIBELLES_ETATS_QUALIFICATION, SYMBOLES_QUALIFICATIONS, etat_affiche_qualification


class ProfilAgentForm(forms.Form):

    nom = forms.CharField(
        label="Nom",
        max_length=150,
    )

    prenom = forms.CharField(
        label="Prénom",
        max_length=150,
    )

    grade = forms.ModelChoiceField(
        label="Grade",
        queryset=Grade.objects.none(),
        empty_label="Sélectionner un grade",
    )

    telephone = forms.CharField(
        label="Téléphone",
        max_length=30,
        required=False,
        widget=forms.TextInput(
            attrs={"type": "tel"}
        ),
    )

    fonctions = forms.ModelMultipleChoiceField(
        label="Fonctions",
        queryset=FonctionAgent.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    actif = forms.BooleanField(
        label="Compte autorisé",
        required=False,
        initial=True,
    )

    def __init__(self, *args, profil=None, auteur=None, droits=None, identite_seule=False, **kwargs):
        self.profil = profil

        super().__init__(*args, **kwargs)

        grades = Q(active=True)
        fonctions = Q(active=True)

        if profil is not None:
            grades |= Q(pk=profil.grade_id)

            fonctions |= Q(
                pk__in=profil.fonctions.values_list(
                    "pk", flat=True
                )
            )

        self.fields["grade"].queryset = (
            Grade.objects.filter(grades)
            .order_by("-ordre", "nom")
        )

        if identite_seule:
            del self.fields["fonctions"], self.fields["actif"]
            return

        self.fields["fonctions"].queryset = (
            FonctionAgent.objects.filter(fonctions)
            .order_by("nom")
        )

        if auteur is not None:
            if droits is None:
                droits = provenance_habilitations(auteur)
            if profil is None:
                self.fields["actif"].disabled = cat.STATUT not in droits
            else:
                del self.fields["actif"]
                for champ in ("nom", "prenom", "grade", "telephone"):
                    self.fields[champ].disabled = cat.MODIFIER not in droits
            self.fields["fonctions"].disabled = not {cat.FONCTION_AJOUT, cat.FONCTION_RETRAIT}.intersection(droits)

    def clean_nom(self):
        return normaliser_nom(
            self.cleaned_data["nom"]
        )

    def clean_prenom(self):
        return normaliser_prenom(
            self.cleaned_data["prenom"]
        )

    def donnees_profil(self):
        return {
            "nom": self.cleaned_data["nom"],
            "prenom": self.cleaned_data["prenom"],
            "grade_id": self.cleaned_data["grade"].pk,
            "telephone": self.cleaned_data["telephone"],
            "fonctions_ids": list(
                self.cleaned_data["fonctions"]
                .values_list("pk", flat=True)
            ),
        }


class AgentForm(ProfilAgentForm):

    matricule = forms.CharField(
        label="Matricule",
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "inputmode": "numeric",
                "autocomplete": "off",
            }
        ),
    )

    email = forms.EmailField(
        label="Adresse e-mail",
        max_length=254,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.order_fields([
            "matricule",
            "nom",
            "prenom",
            "email",
            "grade",
            "telephone",
            "fonctions",
            "actif",
        ])

    def clean_matricule(self):
        return normaliser_matricule(
            self.cleaned_data["matricule"]
        )

    def clean_email(self):
        return normaliser_email(
            self.cleaned_data["email"]
        )

    def donnees_creation(self):
        return {
            **self.donnees_profil(),
            "matricule": self.cleaned_data["matricule"],
            "email": self.cleaned_data["email"],
            "actif": self.cleaned_data["actif"],
        }


class IdentiteAgentForm(ProfilAgentForm):
    matricule = forms.CharField(
        label="Matricule", max_length=150, widget=forms.TextInput(attrs={"inputmode": "numeric"}),
    )

    def __init__(self, *args, profil, personnel=False, **kwargs):
        agent = profil.utilisateur
        super().__init__(*args, profil=profil, identite_seule=True, initial={
            "matricule": agent.username, "nom": agent.last_name, "prenom": agent.first_name,
            "grade": profil.grade_id, "telephone": profil.telephone,
        }, **kwargs)
        if personnel:
            del self.fields["telephone"]
        self.fields["grade"].required = profil.grade_id is not None
        self.order_fields(("matricule", "nom", "prenom", "grade", "telephone"))

    def clean_matricule(self):
        matricule = self.cleaned_data["matricule"]
        if matricule == self.profil.utilisateur.username:
            return matricule
        return verifier_matricule_unique(matricule, self.profil.utilisateur_id)

    def donnees_profil(self):
        donnees = self.cleaned_data.copy()
        grade = donnees.pop("grade")
        donnees.setdefault("telephone", self.profil.telephone)
        return {**donnees, "grade_id": grade.pk if grade else None}


class FonctionsAgentForm(forms.Form):
    attribuer = forms.ModelMultipleChoiceField(
        label="Fonctions à attribuer", queryset=FonctionAgent.objects.none(), required=False,
        widget=forms.CheckboxSelectMultiple,
    )
    retirer = forms.ModelMultipleChoiceField(
        label="Fonctions à retirer", queryset=FonctionAgent.objects.none(), required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, profil, droits, **kwargs):
        super().__init__(*args, **kwargs)
        self.profil = profil
        detient = Q(agents=profil)
        for action, permission, selection in (
            ("attribuer", cat.FONCTION_AJOUT, Q(active=True) & ~detient),
            ("retirer", cat.FONCTION_RETRAIT, detient),
        ):
            if permission in droits:
                self.fields[action].queryset = FonctionAgent.objects.filter(selection)
            else:
                del self.fields[action]

    def lot(self):
        return [
            {"profil_id": self.profil.pk, "competence_id": f.pk, "action": action}
            for action, fonctions in self.cleaned_data.items() for f in fonctions
        ]


class QualificationsAgentForm(forms.Form):

    def __init__(self, data=None, *, profil, validateur, droits=None, **kwargs):
        from .models import Competence

        self.attributions = {
            attribution.competence_id: attribution
            for attribution in profil.attributions_competences.all()
        }
        if data is not None:
            data = data.copy()
            for pk, attribution in self.attributions.items():
                for champ in ("date_validation", "date_expiration"):
                    cle = f"{champ}_{pk}"
                    date = getattr(attribution, champ)
                    if cle not in data and date is not None:
                        data[cle] = date.isoformat()
        super().__init__(data, **kwargs)
        self.profil = profil

        self.catalogue = list(Competence.objects.select_related("categorie"))
        self.competences = [competence for competence in self.catalogue if competence.active]
        for competence in self.catalogue:
            if competence.pk in self.attributions:
                self.attributions[competence.pk].competence = competence

        if droits is None:
            droits = provenance_habilitations(validateur)
        peut_attribuer = cat.QUALIFICATION_AJOUT in droits
        peut_modifier = cat.QUALIFICATION_DATES in droits
        peut_retirer = cat.QUALIFICATION_RETRAIT in droits

        for competence in self.competences:
            pk = competence.pk
            attribution = self.attributions.get(pk)

            self.fields[f"competence_{pk}"] = forms.BooleanField(
                label=competence.nom,
                required=False,
                initial=attribution is not None,
                disabled=(
                    not peut_retirer
                    if attribution
                    else not peut_attribuer
                ),
            )

            for champ, label in (
                ("date_validation", "Début de validité"),
                ("date_expiration", "Fin de validité"),
            ):
                self.fields[f"{champ}_{pk}"] = forms.DateField(
                    label=label,
                    required=False,
                    initial=getattr(attribution, champ, None),
                    disabled=(
                        not peut_modifier
                        if attribution
                        else not peut_attribuer
                    ),
                    input_formats=["%Y-%m-%d"],
                    widget=forms.DateInput(
                        format="%Y-%m-%d",
                        attrs={"type": "date"},
                    ),
                )

    def lignes_competences(self):
        reference = timezone.localdate()
        for competence in self.catalogue:
            attribution = self.attributions.get(competence.pk)
            if not (competence.active or attribution):
                continue
            etat = etat_affiche_qualification(attribution, reference)
            ligne = {
                "competence": competence,
                "attribution": attribution,
                "code_etat": etat,
                "etat": LIBELLES_ETATS_QUALIFICATION[etat],
                "symbole": SYMBOLES_QUALIFICATIONS[etat],
            }
            if competence.active:
                ligne.update({
                    "choix": self[f"competence_{competence.pk}"],
                    "debut": self[f"date_validation_{competence.pk}"],
                    "fin": self[f"date_expiration_{competence.pk}"],
                })
            yield ligne

    def groupes_competences(self):
        modifiees = set(self.changed_data) | set(self.errors) if self.is_bound else set()
        for _, lignes in groupby(self.lignes_competences(), key=lambda ligne: ligne["competence"].categorie_id):
            lignes = list(lignes)
            yield {
                "titre": lignes[0]["competence"].libelle_categorie,
                "lignes": lignes,
                # Cartes par catégorie (C6.6) : les catégories détenues ou modifiées s'ouvrent d'emblée.
                "ouvert": any(ligne.get("attribution") for ligne in lignes) or any(
                    champ.name in modifiees for ligne in lignes
                    for nom in ("choix", "debut", "fin") if (champ := ligne.get(nom)) is not None
                ),
            }

    def clean(self):
        donnees = super().clean()

        for competence in self.competences:
            pk = competence.pk

            if not donnees.get(f"competence_{pk}"):
                continue

            debut = donnees.get(f"date_validation_{pk}")
            fin = donnees.get(f"date_expiration_{pk}")

            if debut and fin and fin < debut:
                self.add_error(
                    f"date_expiration_{pk}",
                    "La fin de validité ne peut pas "
                    "précéder le début.",
                )

        return donnees

    def operations(self):
        if not self.is_valid():
            raise ValueError("Formulaire invalide.")

        operations = []

        for competence in self.competences:
            pk = competence.pk
            attribution = self.attributions.get(pk)

            selectionnee = self.cleaned_data[
                f"competence_{pk}"
            ]

            debut = self.cleaned_data[
                f"date_validation_{pk}"
            ]

            fin = self.cleaned_data[
                f"date_expiration_{pk}"
            ]

            if selectionnee and attribution is None:
                operations.append({
                    "action": "attribuer",
                    "profil_id": self.profil.pk,
                    "competence_id": pk,
                    "date_validation": debut,
                    "date_expiration": fin,
                })

            elif not selectionnee and attribution:
                operations.append({
                    "action": "retirer",
                    "attribution_id": attribution.pk,
                })

            elif selectionnee and attribution:
                if (
                    attribution.date_validation != debut
                    or attribution.date_expiration != fin
                ):
                    operations.append({
                        "action": "modifier",
                        "attribution_id": attribution.pk,
                        "date_validation": debut,
                        "date_expiration": fin,
                    })

        return operations

    def lot(self):
        competences = {attribution.pk: pk for pk, attribution in self.attributions.items()}
        lot = self.operations()
        for operation in lot:
            if "attribution_id" in operation:
                operation["competence_id"] = competences[operation.pop("attribution_id")]
                operation["profil_id"] = self.profil.pk
        return lot
