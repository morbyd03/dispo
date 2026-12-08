from itertools import groupby

from config.sqlite.base import cle_alphabetique
from django import forms
from django.db.models import Q
from django.utils import timezone

from .models import Competence, DemandeProfil, ElementDemandeProfil, FonctionAgent, Grade
from .qualifications import LIBELLES_ETATS_QUALIFICATION, etat_affiche_qualification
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


class DemandeProfilForm(forms.Form):
    commentaire = forms.CharField(
        label="Commentaire (facultatif)", max_length=1000, required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, nature, profil, filtrage=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.nature = nature
        self.filtrage = filtrage
        self.lignes = []
        if nature == Nature.GRADE:
            self.fields["valeur"] = forms.ModelChoiceField(
                label="Grade proposé", queryset=Grade.objects.filter(active=True),
            )
            self.order_fields(["valeur", "commentaire"])
            return
        reservees = set(ElementDemandeProfil.objects.filter(
            reserve_pour=profil.utilisateur_id, nature=nature,
        ).values_list("reference", flat=True))
        if nature == Nature.FONCTION:
            detentions = dict.fromkeys(profil.fonctions.values_list("pk", flat=True), True)
            catalogue = FonctionAgent.objects.filter(Q(active=True) | Q(pk__in=detentions))
        else:
            detentions = {
                a.competence_id: a for a in profil.attributions_competences.select_related("competence").order_by()
            }
            catalogue = Competence.objects.filter(Q(active=True) | Q(pk__in=detentions)).select_related("categorie")

        aujourdhui = timezone.localdate()
        for cible in catalogue:
            detention = detentions.get(cible.pk)
            categorie = cible.libelle_categorie if nature == Nature.QUALIFICATION else ""
            ligne = {
                "cible": cible, "detention": detention, "categorie": categorie,
                "categorie_id": str(cible.categorie_id or 0) if nature == Nature.QUALIFICATION else "",
                "reservee": cible.pk in reservees,
            }
            if nature == Nature.QUALIFICATION:
                ligne["etat"] = LIBELLES_ETATS_QUALIFICATION[etat_affiche_qualification(detention, aujourdhui)]
            self.lignes.append(ligne)
            if ligne["reservee"]:
                continue
            if detention:
                operations = [Operation.RETIRER]
                if nature == Nature.QUALIFICATION and cible.active:
                    operations = [Operation.MODIFIER, Operation.RENOUVELER, *operations]
            else:
                operations = [Operation.ATTRIBUER]
            nom = f"operation_{cible.pk}"
            self.fields[nom] = forms.ChoiceField(
                label="Modification", required=False,
                choices=[("", "Aucune modification"), *[(op, op.label) for op in operations]],
                widget=forms.Select(attrs={"data-operation-demande": ""}),
            )
            ligne["operation"] = self[nom]
            if nature == Nature.QUALIFICATION and cible.active:
                for champ, libelle, attribut in (
                    ("debut", "Date de validation", "date_validation"),
                    ("fin", "Date d’expiration", "date_expiration"),
                ):
                    nom = f"{champ}_{cible.pk}"
                    self.fields[nom] = forms.DateField(
                        label=libelle, required=False, initial=getattr(detention, attribut, None),
                        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
                    )
                    ligne[champ] = self[nom]

    def presenter_selection(self):
        terme = self.data.get("recherche_elements", "").strip()[:150]
        categorie = self.data.get("categorie_elements", "")
        categories = {ligne["categorie_id"]: ligne["categorie"] for ligne in self.lignes if ligne["categorie"]}
        if categorie not in categories:
            categorie = ""
        groupes = []
        preparees = []
        erreur_depot = self.is_bound and not self.filtrage and bool(self.errors)
        for cle, valeurs in groupby(self.lignes, key=lambda ligne: ligne["categorie_id"]):
            lignes = list(valeurs)
            for ligne in lignes:
                operation = ligne.get("operation")
                if operation:
                    valeur = operation.value()
                    ligne["preparee"] = dict(operation.field.choices).get(valeur, "") if valeur else ""
                    if ligne["preparee"]:
                        preparees.append(ligne)
                    ligne["ouverte"] = bool(valeur or any(
                        ligne[champ].errors for champ in ("operation", "debut", "fin") if champ in ligne
                    ))
                cible = ligne["cible"]
                recherche = cle_alphabetique(f"{cible.nom} {getattr(cible, 'code', '')}")
                masquee = (categorie and categorie != cle) or cle_alphabetique(terme) not in recherche
                ligne["masquee"] = bool(masquee and not (erreur_depot and ligne.get("ouverte")))
                ligne["date_visible"] = bool(ligne.get("debut") and operation.value() not in ("retirer", ""))
            groupes.append({
                "libelle": categories.get(cle, ""), "lignes": lignes,
                "masque": all(ligne["masquee"] for ligne in lignes),
            })
        return {
            "groupes": groupes, "preparees": preparees, "categories": categories,
            "recherche": terme, "categorie": categorie, "vide": all(g["masque"] for g in groupes),
        }

    def clean(self):
        donnees = super().clean()
        if self.nature == Nature.GRADE:
            valeur = donnees.get("valeur")
            if valeur:
                donnees["propositions"] = [{"valeur": valeur.pk, "operation": Operation.MODIFIER}]
            return donnees

        for nom in self.data:
            if nom.startswith(("operation_", "debut_", "fin_")) and (
                nom not in self.fields or len(self.data.getlist(nom)) != 1
            ):
                raise forms.ValidationError("Une modification en double ou indisponible a été transmise.")
        propositions = []
        for ligne in self.lignes:
            cible = ligne["cible"]
            operation = donnees.get(f"operation_{cible.pk}")
            if operation:
                proposition = {"valeur": cible.pk, "operation": operation}
                if operation != Operation.RETIRER:
                    for date in ("debut", "fin"):
                        champ = f"{date}_{cible.pk}"
                        if champ in self.fields:
                            proposition[date] = (donnees.get(champ) if champ in self.data
                                                 else self.fields[champ].initial)
                propositions.append(proposition)
        if not propositions and not self.errors and not self.filtrage:
            raise forms.ValidationError("Sélectionnez au moins une modification.")
        donnees["propositions"] = propositions
        return donnees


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
    commentaire = forms.CharField(
        label="Commentaire général (facultatif)", max_length=1000, required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )
    confirmer_personnel = forms.BooleanField(
        label="Je confirme la décision sur ma propre demande", required=False,
    )

    def __init__(self, *args, elements, situations, personnel, **kwargs):
        super().__init__(*args, **kwargs)
        self.lignes = []
        self.fields["confirmer_personnel"].required = personnel
        decision = ElementDemandeProfil.Decision
        for element in elements:
            situation = situations[element.pk]
            nom_decision, nom_motif = f"decision_{element.pk}", f"motif_{element.pk}"
            choix = [("", "Choisir une décision")]
            if not situation.blocage:
                choix.append((decision.ACCEPTE, "Accepter"))
            choix.append((decision.REFUSE, "Refuser"))
            self.fields[nom_decision] = forms.ChoiceField(
                label="Décision", choices=choix,
                widget=forms.Select(attrs={"data-decision-element": ""}),
            )
            self.fields[nom_motif] = forms.CharField(
                label="Motif du refus", required=False, max_length=1000,
                widget=forms.Textarea(attrs={"rows": 2, "data-motif-element": ""}),
            )
            self.lignes.append((element, self[nom_decision], self[nom_motif]))

    def clean(self):
        donnees = super().clean()
        for nom in self.data:
            if nom.startswith(("decision_", "motif_")) and (
                nom not in self.fields or len(self.data.getlist(nom)) != 1
            ):
                raise forms.ValidationError("Une décision en double ou étrangère à ce dossier a été transmise.")
        decisions = {}
        for element, choix, motif in self.lignes:
            decision = donnees.get(choix.name)
            raison = donnees.get(motif.name, "")
            if decision == ElementDemandeProfil.Decision.REFUSE and not raison:
                self.add_error(motif.name, "Indiquez le motif du refus.")
            decisions[element.pk] = (decision, raison)
        donnees["decisions"] = decisions
        return donnees
