from datetime import date

from django import forms
from django.db.models import Q

from .models import StatutDisponibilite


class BorneDisponibiliteForm(forms.MultiValueField):
    def __init__(self, label, *, fin=False):
        super().__init__(
            (forms.DateField(), forms.RegexField(r"^[0-9]{2}:[0-9]{2}$")),
            label=label,
            widget=forms.SplitDateTimeWidget(
                date_attrs={"type": "date"},
                time_attrs={"type": "text" if fin else "time", "placeholder": "HH:MM"},
                date_format="%Y-%m-%d", time_format="%H:%M",
            ),
        )

    def compress(self, donnees):
        return [donnees[0].isoformat(), donnees[1]] if donnees else None


class DisponibiliteForm(forms.Form):
    debut = BorneDisponibiliteForm("Début de disponibilité")
    fin = BorneDisponibiliteForm("Fin de disponibilité", fin=True)
    statut = forms.ModelChoiceField(queryset=StatutDisponibilite.objects.none(), empty_label="Choisir un statut")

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
