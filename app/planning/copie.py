from datetime import datetime, time, timedelta

from django.db import transaction
from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Disponibilite


class StatutArchiveCopie(ValidationError):
    pass


@transaction.atomic
def copier_journee(profil, date_source, dates_destination):
    """
    Remplace intégralement chaque journée cible par une copie
    des disponibilités de la journée source.

    Les disponibilités débordant des journées cibles sont
    conservées hors de ces journées.
    """

    fuseau = timezone.get_current_timezone()

    def heure_locale(jour, heure):
        return forms.DateTimeField().clean(
            datetime.combine(jour, heure)
        )

    def minuit(jour):
        return timezone.make_aware(
            datetime.combine(jour, time.min),
            fuseau,
        )

    debut_source = minuit(date_source)
    fin_source = minuit(date_source + timedelta(days=1))

    disponibilites = (
        Disponibilite.objects.filter(
            profil=profil,
            debut__lt=fin_source,
            fin__gt=debut_source,
        ).select_related("statut")
    )
    destinations = sorted(set(dates_destination) - {date_source})

    portions = []

    for dispo in disponibilites:
        debut = max(dispo.debut, debut_source)
        fin = min(dispo.fin, fin_source)

        if debut < fin:
            if destinations and not dispo.statut.actif:
                raise StatutArchiveCopie(
                    f"La journée source contient le statut archivé {dispo.statut.code}. "
                    "Choisissez une autre journée ou modifiez le statut du créneau source."
                )
            debut_local = timezone.localtime(debut, fuseau)
            fin_local = timezone.localtime(fin, fuseau)

            portions.append((
                debut_local.time().replace(tzinfo=None),
                fin_local.time().replace(tzinfo=None),
                fin == fin_source,
                dispo.statut_id,
            ))

    if not portions:
        return {
            "creations": 0,
            "doublons": 0,
            "creneaux_source": 0,
        }

    creations = 0

    # Traiter les jours contigus ensemble pour ne pas recréer de portions provisoires.
    plages_destination = []
    for destination in destinations:
        debut = minuit(destination)
        fin = minuit(destination + timedelta(days=1))
        if plages_destination and plages_destination[-1][1] == debut:
            plages_destination[-1] = (plages_destination[-1][0], fin)
        else:
            plages_destination.append((debut, fin))

    for debut_destination, fin_destination in plages_destination:
        existantes = list(Disponibilite.objects.filter(
            profil=profil, debut__lt=fin_destination, fin__gt=debut_destination,
        ).select_related("statut"))
        for dispo in existantes:
            avant = dispo.debut < debut_destination
            apres = dispo.fin > fin_destination
            if avant and apres:
                if not dispo.statut.actif:
                    raise StatutArchiveCopie(
                        f"La copie devrait scinder un créneau de destination "
                        f"utilisant le statut archivé {dispo.statut.code}."
                    )
                Disponibilite.objects.create(
                    profil=profil, statut_id=dispo.statut_id, debut=fin_destination, fin=dispo.fin,
                )
            if avant:
                dispo.fin = debut_destination
                dispo.save(update_fields=["fin", "modifie_le"])
            elif apres:
                dispo.debut = fin_destination
                dispo.save(update_fields=["debut", "modifie_le"])
            else:
                dispo.delete()

    for destination in destinations:
        for heure_debut, heure_fin, finit_a_minuit, statut_id in portions:
            nouveau_debut = heure_locale(destination, heure_debut)
            nouvelle_fin = (
                minuit(destination + timedelta(days=1))
                if finit_a_minuit else heure_locale(destination, heure_fin)
            )
            if nouvelle_fin <= nouveau_debut:
                raise ValidationError("La période copiée doit avoir une durée positive.")
            Disponibilite.objects.create(
                profil=profil, statut_id=statut_id, debut=nouveau_debut, fin=nouvelle_fin,
            )
            creations += 1

    return {
        "creations": creations,
        "doublons": 0,
        "creneaux_source": len(portions),
    }
