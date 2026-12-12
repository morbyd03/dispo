from datetime import date
import re

from django import forms
from django.db.models import Q

from .models import StatutDisponibilite


class HeureDisponibiliteForm(forms.CharField):
    def __init__(self, *, fin=False):
        super().__init__(max_length=16)
        self.fin = fin

    def clean(self, valeur):
        valeur = re.sub(r"\s+", "", super().clean(valeur)).lower()
        if re.fullmatch(r"[0-9]{3,4}", valeur):
            valeur = valeur[:-2] + ":" + valeur[-2:]
        saisie = re.fullmatch(r"([0-9]{1,2})(?:[:h]([0-9]{2})|h)?", valeur)
        if saisie:
            heure, minute = int(saisie[1]), int(saisie[2] or 0)
            if minute < 60 and (heure < 24 or (self.fin and heure == 24 and minute == 0)):
                return f"{heure:02d}:{minute:02d}"
        raise forms.ValidationError("Saisissez une heure à la minute, par exemple 6:53.")


class BorneDisponibiliteWidget(forms.SplitDateTimeWidget):
    template_name = "planning/composants/borne_disponibilite.html"

    def decompress(self, valeur):
        if isinstance(valeur, (list, tuple)):
            return valeur
        return super().decompress(valeur)


class BorneDisponibiliteForm(forms.MultiValueField):
    def __init__(self, label, *, fin=False):
        super().__init__(
            (forms.DateField(input_formats=["%Y-%m-%d"]), HeureDisponibiliteForm(fin=fin)),
            label=label,
            widget=BorneDisponibiliteWidget(
                date_attrs={"type": "date"},
                time_attrs={"placeholder": "HH:mm", "inputmode": "numeric", "maxlength": 16,
                            "autocomplete": "off", "spellcheck": "false"},
                date_format="%Y-%m-%d", time_format="%H:%M",
            ),
        )

    def compress(self, donnees):
        return [donnees[0].isoformat(), donnees[1]] if donnees else None


class DisponibiliteForm(forms.Form):
    debut = BorneDisponibiliteForm("Début de disponibilité")
    fin = BorneDisponibiliteForm("Fin de disponibilité", fin=True)
    statut = forms.ModelChoiceField(queryset=StatutDisponibilite.objects.none(), empty_label="Choisir un statut")
    origine = forms.CharField(widget=forms.HiddenInput, required=False, max_length=4096)

    def __init__(self, *args, statut_initial=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["statut"].queryset = StatutDisponibilite.objects.filter(Q(actif=True) | Q(pk=statut_initial))


class CopieJourneeForm(forms.Form):
    date_source = forms.DateField(
        label="Date source",
        widget=forms.DateInput(
            attrs={"type": "date"},
            format="%Y-%m-%d",
        ),
        input_formats=["%Y-%m-%d"],
    )

    dates_destination = forms.CharField(
        widget=forms.HiddenInput(),
        required=True,
    )

    def clean_dates_destination(self):
        valeur = self.cleaned_data["dates_destination"]

        dates = []

        for element in valeur.split(","):
            element = element.strip()

            try:
                dates.append(date.fromisoformat(element))
            except ValueError:
                raise forms.ValidationError(
                    "Une date de destination est invalide."
                )

        dates = sorted(set(dates))

        if not dates:
            raise forms.ValidationError(
                "Sélectionnez au moins une date."
            )

        if len(dates) > 100:
            raise forms.ValidationError(
                "Vous pouvez sélectionner au maximum 100 dates."
            )

        return dates
