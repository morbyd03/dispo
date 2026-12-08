from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from .forms import DisponibiliteForm, CopieJourneeForm
from .models import Disponibilite, ProfilAgent
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from datetime import date, datetime, time, timedelta
from django.utils import timezone
from django.contrib import messages
from .copie import StatutArchiveCopie, copier_journee
from .autorisations import peut_consulter_planning

def profil_operationnel(utilisateur):
    if not utilisateur.is_active:
        raise PermissionDenied("Compte inactif.")

    profil = ProfilAgent.objects.filter(
        utilisateur=utilisateur
    ).first()

    if profil is None:
        raise PermissionDenied("Aucun profil agent associe.")

    return profil


def couleur_texte_evenement(couleur):
    composantes = [int(couleur[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    rouge, vert, bleu = (
        canal / 12.92 if canal <= 0.04045 else ((canal + 0.055) / 1.055) ** 2.4
        for canal in composantes
    )
    luminance = 0.2126 * rouge + 0.7152 * vert + 0.0722 * bleu
    contraste_noir = (luminance + 0.05) / 0.05
    contraste_blanc = 1.05 / (luminance + 0.05)
    return "#000000" if contraste_noir >= contraste_blanc else "#FFFFFF"


@login_required
def mes_disponibilites(request):
    if not ProfilAgent.objects.filter(
        utilisateur=request.user
    ).exists():
        return redirect("planning_hebdomadaire" if peut_consulter_planning(
            request.user, profil_present=False,
        ) else "mon_profil")

    profil = profil_operationnel(request.user)

    disponibilites = list(
        Disponibilite.objects.filter(
            profil=profil
        ).select_related("statut").order_by("debut")
    )

    evenements = []

    for disponibilite in disponibilites:
        debut = timezone.localtime(disponibilite.debut)
        fin = timezone.localtime(disponibilite.fin)

        statut = disponibilite.statut
        couleur = statut.couleur_affichage
        titre = str(statut)
        if not statut.mobilisable:
            titre += " · Non mobilisable"
        evenements.append({
            "id": disponibilite.pk,
            "title": titre,
            "start": debut.isoformat(),
            "end": fin.isoformat(),
            "backgroundColor": couleur,
            "borderColor": couleur,
            "textColor": couleur_texte_evenement(couleur),
            "codeStatut": statut.code,
        })

    return render(
        request,
        "planning/mes_disponibilites.html",
        {
            "disponibilites": disponibilites,
            "evenements": evenements,
        },
    )

@login_required
def ajouter_disponibilite(request):
    profil = profil_operationnel(request.user)
    modal = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    if request.method == "POST":
        with transaction.atomic():
            formulaire = DisponibiliteForm(request.POST)

            if formulaire.is_valid():
                disponibilite = formulaire.save(commit=False)
                disponibilite.profil = profil
                disponibilite.save()

                if modal:
                    return JsonResponse({"success": True})

                return redirect("mes_disponibilites")
    else:
        formulaire = DisponibiliteForm()

        date_choisie = request.GET.get("date")
        heure_choisie = request.GET.get("heure", "08:00")
        fin_date_choisie = request.GET.get("fin_date")
        fin_heure_choisie = request.GET.get("fin_heure")

        if date_choisie:
            try:
                jour = date.fromisoformat(date_choisie)
                heure = time.fromisoformat(heure_choisie)

                debut = datetime.combine(jour, heure)
                fin = debut + timedelta(hours=1)

                if fin_date_choisie and fin_heure_choisie:
                    fin = datetime.combine(
                        date.fromisoformat(fin_date_choisie),
                        time.fromisoformat(fin_heure_choisie),
                    )

                formulaire = DisponibiliteForm(
                    initial={"debut": debut, "fin": fin}
                )
            except ValueError:
                pass

    template = (
        "planning/_formulaire_modal.html"
        if modal
        else "planning/formulaire_disponibilite.html"
    )

    return render(
        request,
        template,
        {"formulaire": formulaire},
        status=400 if modal and request.method == "POST" else 200,
    )

@login_required
def modifier_disponibilite(request, pk):
    profil = profil_operationnel(request.user)
    modal = request.headers.get("X-Requested-With") == "XMLHttpRequest"
    disponibilites = Disponibilite.objects.filter(pk=pk, profil=profil)

    if request.method == "POST":
        with transaction.atomic():
            formulaire = DisponibiliteForm(request.POST, instance=get_object_or_404(disponibilites))

            if formulaire.is_valid():
                formulaire.save()

                if modal:
                    return JsonResponse({"success": True})

                return redirect("mes_disponibilites")
    else:
        formulaire = DisponibiliteForm(instance=get_object_or_404(disponibilites))

    template = (
        "planning/_formulaire_modal.html"
        if modal
        else "planning/formulaire_disponibilite.html"
    )

    return render(
        request,
        template,
        {
            "formulaire": formulaire,
            "modification": True,
        },
        status=400 if modal and request.method == "POST" else 200,
    )

@login_required
def supprimer_disponibilite(request, pk):
    profil = profil_operationnel(request.user)
    disponibilite = get_object_or_404(
        Disponibilite,
        pk=pk,
        profil=profil,
    )

    if request.method == "POST":
        disponibilite.delete()

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"success": True})

        return redirect("mes_disponibilites")

    return render(
        request,
        "planning/confirmer_suppression.html",
        {"disponibilite": disponibilite},
    )

@login_required
def planning_hebdomadaire(request):
    if not peut_consulter_planning(request.user):
        raise PermissionDenied("Le planning collectif nécessite un profil opérationnel.")
    aujourd_hui = timezone.localdate()

    date_demandee = request.GET.get("semaine")

    if date_demandee:
        try:
            jour = date.fromisoformat(date_demandee)
        except ValueError:
            jour = aujourd_hui
    else:
        jour = aujourd_hui

    lundi = jour - timedelta(days=jour.weekday())
    lundi_suivant = lundi + timedelta(days=7)

    debut_semaine = timezone.make_aware(
        datetime.combine(lundi, time.min)
    )
    fin_semaine = timezone.make_aware(
        datetime.combine(lundi_suivant, time.min)
    )

    disponibilites = (
        Disponibilite.objects
        .filter(
            debut__lt=fin_semaine,
            fin__gt=debut_semaine,
        )
        .filter(profil__utilisateur__is_active=True)
        .select_related("profil__utilisateur", "statut")
        .order_by("debut", "profil__utilisateur__username")
    )

    jours = []

    for numero in range(7):
        jour_courant = lundi + timedelta(days=numero)

        debut_jour = timezone.make_aware(
            datetime.combine(jour_courant, time.min)
        )
        fin_jour = timezone.make_aware(
            datetime.combine(
                jour_courant + timedelta(days=1),
                time.min,
            )
        )

        disponibilites_jour = [
            disponibilite
            for disponibilite in disponibilites
            if (
                disponibilite.debut < fin_jour
                and disponibilite.fin > debut_jour
            )
        ]

        jours.append({
            "date": jour_courant,
            "disponibilites": disponibilites_jour,
        })

        # Calcul des alertes SSUAP sur la semaine affichée.
        # On prolonge jusqu'au lundi suivant à 6 h
        # pour inclure la fin de la garde du week-end.
    return render(
        request,
        "planning/planning_hebdomadaire.html",
        {
            "jours": jours,
            "lundi": lundi,
            "dimanche": lundi + timedelta(days=6),
            "semaine_precedente": (
                lundi - timedelta(days=7)
            ).isoformat(),
            "semaine_suivante": (
                lundi + timedelta(days=7)
            ).isoformat(),
            "couverture_active": False,
        },
    )

@login_required
@xframe_options_sameorigin
def copier_journee_disponibilites(request):
    profil = profil_operationnel(request.user)
    modal = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    gabarit = ("planning/base_copie_integree.html" if request.GET.get("integree") == "1"
               else "planning/base.html")

    if request.method == "POST":
        formulaire = CopieJourneeForm(request.POST)

        if formulaire.is_valid():
            date_source = formulaire.cleaned_data["date_source"]
            dates_destination = formulaire.cleaned_data[
                "dates_destination"
            ]

            try:
                resultat = copier_journee(
                    profil=profil,
                    date_source=date_source,
                    dates_destination=dates_destination,
                )
            except (ValidationError, OverflowError) as erreur:
                explication = (
                    erreur.message if isinstance(erreur, StatutArchiveCopie)
                    else "Copie impossible : horaires ou dates invalides."
                )
                formulaire.add_error(
                    None,
                    f"{explication} Aucune disponibilité n’a été modifiée.",
                )
                return render(
                    request,
                    "planning/copier_journee.html",
                    {"formulaire": formulaire, "gabarit_copie": gabarit},
                    status=400 if modal else 200,
                )

            if resultat["creneaux_source"] == 0:
                message = (
                    "Aucune disponibilité ne couvre "
                    "la journée source sélectionnée."
                )
                messages.warning(request, message)
            else:
                message = (
                    f"{resultat['creations']} disponibilité(s) "
                    f"créée(s), {resultat['doublons']} "
                    "doublon(s) ignoré(s)."
                )
                messages.success(request, message)

            if modal:
                return JsonResponse({
                    "success": True,
                    "message": message,
                    "creations": resultat["creations"],
                    "doublons": resultat["doublons"],
                })

            return redirect("mes_disponibilites")

    else:
        formulaire = CopieJourneeForm()

    template = "planning/copier_journee.html"

    return render(
        request,
        template,
        {"formulaire": formulaire, "gabarit_copie": gabarit},
        status=400 if modal and request.method == "POST" else 200,
    )

@login_required
def couverture_ssuap_calendrier(request):
    """État SSUAP de chaque date pour le calendrier."""
    if not peut_consulter_planning(request.user):
        raise PermissionDenied("Le planning collectif nécessite un profil opérationnel.")
    try:
        debut_jour = date.fromisoformat(request.GET["debut"])
        fin_jour = date.fromisoformat(request.GET["fin"])
    except (KeyError, ValueError):
        return JsonResponse(
            {"erreur": "Dates invalides (format AAAA-MM-JJ)."},
            status=400,
        )

    nombre_jours = (fin_jour - debut_jour).days

    if not 1 <= nombre_jours <= 62:
        return JsonResponse(
            {"erreur": "La période doit couvrir entre 1 et 62 jours."},
            status=400,
        )

    resultats = {
        (debut_jour + timedelta(days=index)).isoformat(): "non_evalue"
        for index in range(nombre_jours)
    }

    return JsonResponse({
        "jours": resultats,
        "couverture_active": False,
    })
