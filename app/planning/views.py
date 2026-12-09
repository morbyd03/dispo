from datetime import date, datetime, time, timedelta
from types import SimpleNamespace
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from . import catalogue_habilitations as cat
from .autorisations import exiger_cible_operationnelle, habilitations_requete, peut_consulter_planning
from .forms import DisponibiliteForm, CopieJourneeForm
from .models import Disponibilite, ProfilAgent, StatutDisponibilite
from .services import ecritures_disponibilites as service
from .services.temps_disponibilites import Intervalle, intervalle_jour


def _cible(request, *, ecriture=False):
    cible = request.GET.get("agent")
    if cible is not None:
        try:
            cible = int(cible)
        except ValueError as erreur:
            raise PermissionDenied from erreur
        profil = get_object_or_404(ProfilAgent.objects.select_related("utilisateur"), pk=cible)
        exiger_cible_operationnelle(profil.utilisateur)
        droits = habilitations_requete(request)
        if profil.utilisateur_id != request.user.pk:
            droit_historique = not ecriture and cat.HISTORIQUE_DISPONIBILITES in droits
            if (not droit_historique and
                    (not profil.utilisateur.is_active or cat.DISPONIBILITES_AUTRUI not in droits)):
                raise PermissionDenied
        return profil
    profil = ProfilAgent.objects.filter(utilisateur=request.user).select_related("utilisateur").first()
    if profil is None or request.user.is_staff or request.user.is_superuser:
        raise PermissionDenied
    return profil


def _url_cible(nom, profil, *, args=(), jour=None):
    parametres = {"agent": profil.pk}
    if jour:
        parametres["jour"] = jour.isoformat()
    return reverse(nom, args=args) + "?" + urlencode(parametres)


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
@never_cache
def mes_disponibilites(request):
    if request.GET.get("agent") is None and not ProfilAgent.objects.filter(utilisateur=request.user).exists():
        return redirect("planning_hebdomadaire" if peut_consulter_planning(
            request.user, profil_present=False,
        ) else "mon_profil")
    profil = _cible(request)
    droits = habilitations_requete(request)
    peut_modifier = profil.utilisateur.is_active and (
        profil.utilisateur_id == request.user.pk or cat.DISPONIBILITES_AUTRUI in droits
    )
    disponibilites = service.lire_pour_auteur(
        request.user, droits, profil_id=profil.pk if profil.utilisateur_id != request.user.pk else None,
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
            "url": _url_cible("modifier_disponibilite", profil, args=[disponibilite.pk]) if peut_modifier else None,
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
            "profil": profil,
            "autrui": profil.utilisateur_id != request.user.pk,
            "url_ajouter": _url_cible("ajouter_disponibilite", profil) if peut_modifier else "",
            "url_copier": _url_cible("copier_journee", profil) if peut_modifier else "",
        },
    )

def _apercu(request, apercu, retour, *, message=None, statut=200, preuve=None):
    avant, apres, jours = (), (), ()
    profil_cible = None
    if apercu:
        profil_cible = ProfilAgent.objects.select_related("utilisateur").get(pk=apercu.profil_id)
        aujourd_hui = timezone.localdate()
        limite = None
        if (profil_cible.utilisateur_id != request.user.pk
                and cat.HISTORIQUE_DISPONIBILITES not in habilitations_requete(request)):
            limite = intervalle_jour(aujourd_hui, timezone.get_current_timezone()).debut
        plan = apercu.plan
        avant = (*plan.supprimes, *(a for a, _ in plan.modifies))
        apres = (*plan.crees, *(b for _, b in plan.modifies))
        ids = {c.statut_id for c in (*avant, *apres)}
        ids.update(c.statut_id for j in plan.apercus_jours for c in (*j.avant, *j.apres))
        statuts = StatutDisponibilite.objects.in_bulk(ids)

        def presenter(creneaux):
            plages = []
            for creneau in creneaux:
                intervalle = creneau.intervalle
                if limite is not None:
                    if intervalle.fin <= limite:
                        continue
                    intervalle = Intervalle(max(intervalle.debut, limite), intervalle.fin)
                plages.append(SimpleNamespace(
                    intervalle=intervalle,
                    statut_libelle=str(statuts.get(creneau.statut_id, "Statut indisponible")),
                ))
            return sorted(plages, key=lambda plage: plage.intervalle)

        avant, apres = presenter(avant), presenter(apres)
        jours = [SimpleNamespace(jour=j.jour, effet=j.effet, avant=presenter(j.avant), apres=presenter(j.apres))
                 for j in plan.apercus_jours
                 if limite is None or j.jour >= aujourd_hui]
    return render(request, "planning/apercu_disponibilites.html", {
        "apercu": apercu, "retour": retour, "message": message,
        "profil_cible": profil_cible,
        "preuve": apercu.preuve if apercu else preuve, "avant": avant, "apres": apres, "jours": jours,
    }, status=statut)


def _preparer_apercu(request, profil, commande, retour):
    apercu = service.preparer_disponibilites(auteur_id=request.user.pk, profil_id=profil.pk, commande=commande)
    return _apercu(request, apercu, retour)


@login_required
@never_cache
@require_POST
def confirmer_disponibilite(request):
    preuve = request.POST.get("preuve", "")
    retour = reverse("mes_disponibilites")
    try:
        resultat = service.confirmer_disponibilites(auteur_id=request.user.pk, preuve=preuve)
    except service.ResultatDisponibilitesIncertain as erreur:
        return _apercu(request, None, retour, message=erreur.message, statut=503, preuve=preuve)
    if isinstance(resultat, service.ConflitDisponibilites):
        return _apercu(request, resultat.apercu, retour, message=resultat.message, statut=409)
    messages.success(request, "Aucune disponibilité modifiée." if resultat["sans_effet"] else "Disponibilités enregistrées.")
    return redirect(retour + "?" + urlencode({"agent": resultat["profil_id"]}))


def _formulaire_disponibilite(request, pk=None, *, suppression=False):
    profil = _cible(request, ecriture=True)
    retour = _url_cible("mes_disponibilites", profil)
    instant = timezone.now()
    initial, origine, jour = {}, None, None
    if pk is not None:
        lignes = Disponibilite.objects.filter(profil=profil)
        if profil.utilisateur_id != request.user.pk and cat.HISTORIQUE_DISPONIBILITES not in habilitations_requete(request):
            lignes = lignes.filter(fin__gt=intervalle_jour(timezone.localdate(), timezone.get_current_timezone()).debut)
        origine = get_object_or_404(lignes, pk=pk)
        defaut = timezone.localtime(max(origine.debut, min(instant, origine.fin - timedelta(microseconds=1)))).date()
        try:
            jour = date.fromisoformat(request.GET["jour"]) if "jour" in request.GET else defaut
            fenetre = intervalle_jour(jour, timezone.get_current_timezone())
        except ValueError:
            raise PermissionDenied from None
        debut, fin = max(origine.debut, fenetre.debut, instant), min(origine.fin, fenetre.fin)
        if debut >= fin:
            return render(request, "planning/apercu_disponibilites.html", {
                "retour": retour, "message": "Cette portion est accessible en lecture seule.",
            })
        initial = {"debut": debut, "fin": fin, "statut": origine.statut_id}
    elif request.method == "GET" and request.GET.get("date"):
        try:
            initial["debut"] = datetime.combine(
                date.fromisoformat(request.GET["date"]), time.fromisoformat(request.GET.get("heure", "08:00")),
            )
            if request.GET.get("fin_date") and request.GET.get("fin_heure"):
                initial["fin"] = datetime.combine(
                    date.fromisoformat(request.GET["fin_date"]), time.fromisoformat(request.GET["fin_heure"]),
                )
        except ValueError:
            pass
    if suppression:
        commande = {"type": "supprimer", "pk": pk, "jour": jour.isoformat()}
        return _preparer_apercu(request, profil, commande, retour)

    formulaire = DisponibiliteForm(
        request.POST if request.method == "POST" else None, initial=initial,
        statut_initial=origine.statut_id if origine else None,
    )
    if request.method == "POST" and formulaire.is_valid():
        donnees = formulaire.cleaned_data
        # Le formulaire ne réinterprète pas les bornes que l'utilisateur n'a pas changées.
        commande = {"type": "modifier" if origine else "declarer", "statut": donnees["statut"].pk}
        if origine:
            commande.update(pk=pk, jour=jour.isoformat())
        for nom in ("debut", "fin"):
            valeur = donnees[nom]
            if origine:
                local = timezone.localtime(initial[nom])
                if valeur == [local.date().isoformat(), local.strftime("%H:%M")]:
                    valeur = None
            commande[nom] = valeur
        try:
            return _preparer_apercu(request, profil, commande, retour)
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
    return render(request, "planning/formulaire_disponibilite.html", {
        "formulaire": formulaire, "modification": origine is not None, "retour": retour,
        "url_supprimer": _url_cible("supprimer_disponibilite", profil, args=[pk], jour=jour) if origine else None,
    })


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def ajouter_disponibilite(request):
    return _formulaire_disponibilite(request)


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def modifier_disponibilite(request, pk):
    return _formulaire_disponibilite(request, pk)


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def supprimer_disponibilite(request, pk):
    try:
        return _formulaire_disponibilite(request, pk, suppression=True)
    except ValidationError as erreur:
        return _apercu(request, None, reverse("mes_disponibilites"), message=erreur.message, statut=400)


@login_required
def planning_hebdomadaire(request):
    droits = habilitations_requete(request)
    if not peut_consulter_planning(request.user, droits=droits):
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

    fuseau = timezone.get_current_timezone()
    fin_jour_semaine = intervalle_jour(lundi_suivant, fuseau).debut
    disponibilites = service.lire_pour_auteur(
        request.user, droits, debut=intervalle_jour(lundi, fuseau).debut,
        fin=fin_jour_semaine, collectif=True,
    )
    jours = []
    for numero in range(7):
        jour_courant = lundi + timedelta(days=numero)
        fenetre = intervalle_jour(jour_courant, fuseau)
        jours.append({
            "date": jour_courant,
            "disponibilites": [d for d in disponibilites if d.debut < fenetre.fin and d.fin > fenetre.debut],
        })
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
            "cibles_disponibilites": ProfilAgent.objects.filter(
                utilisateur__is_active=True, utilisateur__is_staff=False, utilisateur__is_superuser=False,
            ).exclude(utilisateur=request.user).select_related("utilisateur").order_by(
                "utilisateur__last_name", "utilisateur__first_name", "pk",
            ) if cat.DISPONIBILITES_AUTRUI in droits else (),
        },
    )

@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def copier_journee_disponibilites(request):
    profil = _cible(request, ecriture=True)
    retour = _url_cible("mes_disponibilites", profil)
    formulaire = CopieJourneeForm(request.POST if request.method == "POST" else None)
    archives = []
    substitutions = {}
    if request.method == "POST" and formulaire.is_valid():
        donnees = formulaire.cleaned_data
        substitutions = {
            nom.removeprefix("substitution_"): int(valeur)
            for nom, valeur in request.POST.items()
            if nom.startswith("substitution_") and nom.removeprefix("substitution_").isascii()
            and nom.removeprefix("substitution_").isdecimal() and valeur.isascii() and valeur.isdecimal()
            and len(nom) <= 31 and len(valeur) <= 18
        }
        commande = {
            "type": "copier", "sources": [donnees["date_source"].isoformat()],
            "ancres": [d.isoformat() for d in donnees["dates_destination"]],
            "substitutions": substitutions,
        }
        try:
            return _preparer_apercu(request, profil, commande, retour)
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
            ids = getattr(erreur, "statuts_archives", ())
            if ids:
                archives = list(StatutDisponibilite.objects.filter(actif=False, pk__in=set(ids) | set(substitutions)))
                for archive in archives:
                    archive.substitution = substitutions.get(str(archive.pk))
    return render(request, "planning/copier_journee.html", {
        "formulaire": formulaire, "retour": retour, "gabarit_copie": "planning/base.html",
        "archives": archives,
        "statuts_actifs": StatutDisponibilite.objects.filter(actif=True) if archives else (),
    })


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
