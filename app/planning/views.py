from dataclasses import replace
from datetime import date, timedelta
from types import SimpleNamespace
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Q
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from . import catalogue_habilitations as cat
from .autorisations import exiger_cible_operationnelle, habilitations_requete, peut_consulter_planning
from .calendrier_personnel import (
    ContexteCalendrier, VUES, decrire_borne, projeter_calendrier, resumer_jour_mois, transitions_du_jour,
)
from .apercu_collectif import projeter_apercu_collectif
from .filtres_agents import FiltresNomsComposesForm
from .forms import DisponibiliteForm
from .frise_civile import couleur_texte_evenement, projeter_frise
from .models import Disponibilite, ProfilAgent, StatutDisponibilite
from .preferences_calendrier import JOINTURE_PREFERENCES, destinations_menu, lire_preferences, vue_destination
from .selection_dates import USAGES as USAGES_SELECTION, projeter_mois_selection
from .services import ecritures_disponibilites as service
from .services.temps_disponibilites import ErreurTemporelle, Intervalle, intervalle_jour, projeter_jours, resoudre_borne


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


def _url_cible(nom, profil, *, args=(), jour=None, contexte=None):
    parametres = {"agent": profil.pk}
    if contexte:
        parametres.update(ancre=contexte.ancre.isoformat(), vue=contexte.vue)
    if jour:
        parametres["jour"] = jour.isoformat()
    return reverse(nom, args=args) + "?" + urlencode(parametres)


CLE_DATE_CALENDRIER = "dispo_date_calendrier_personnel"


def _vue_initiale(request):
    mobile = request.headers.get("Sec-CH-UA-Mobile")
    if mobile is not None:
        return "jour" if mobile == "?1" else "semaine"
    navigateur = request.headers.get("User-Agent", "")
    return "jour" if any(mot in navigateur for mot in ("Mobile", "iPhone", "iPod")) else "semaine"


def _date_calendrier(request, aujourd_hui):
    valeur = request.GET.get("date") or request.session.get(CLE_DATE_CALENDRIER)
    return date.fromisoformat(valeur) if valeur else aujourd_hui


def _url_calendrier(contexte=None, agent=None):
    parametres = {}
    if contexte:
        parametres.update(date=contexte.ancre.isoformat(), vue=contexte.vue)
    if agent is not None:
        parametres["agent"] = agent
    chemin = reverse("mes_disponibilites")
    return f"{chemin}?{urlencode(parametres)}" if parametres else chemin


def _contexte_retour(request):
    """Le contexte de présentation ne fait pas partie de la commande B2/B3."""
    ancre, vue = request.GET.get("ancre"), request.GET.get("vue")
    if ancre and vue in VUES:
        try:
            contexte = ContexteCalendrier(date.fromisoformat(ancre), vue)
            contexte.limites()
            return contexte
        except (ValueError, OverflowError):
            pass
    return None


def _evenements_transitoires(calendrier, profil, contexte):
    evenements = []
    for jour in calendrier["jours"]:
        date_jour = date.fromisoformat(jour["date"])
        for portion in jour["portions"]:
            statut = portion["statut"]
            titre = statut["code"]
            if statut["libelle"] != titre:
                titre += " — " + statut["libelle"]
            if statut["archive"]:
                titre += " (archivé)"
            if not statut["mobilisable"]:
                titre += " · Non mobilisable"
            url = _url_cible("modifier_disponibilite", profil, args=[portion["creneau_id"]],
                             jour=date_jour, contexte=contexte) if portion["modifiable"] else None
            couleur = statut["couleur"]
            evenements.append({
                "id": f'{portion["creneau_id"]}:{jour["date"]}', "url": url, "title": titre,
                "start": portion["debut"]["locale"], "end": portion["fin"]["locale"],
                "backgroundColor": couleur, "borderColor": couleur,
                "textColor": couleur_texte_evenement(couleur), "codeStatut": statut["code"],
                "passee": portion["passee"], "jour": jour["date"],
                "debut_utc": portion["debut"]["utc"], "fin_utc": portion["fin"]["utc"],
                "occurrence_debut": portion["debut"]["occurrence"],
                "occurrence_fin": portion["fin"]["occurrence"],
            })
    return evenements


def _frise_personnelle(calendrier, evenements, fuseau, agent, *, reference=None):
    liens = {evenement["id"]: evenement["url"] for evenement in evenements}
    jours, statuts = [], {}
    for jour in calendrier["jours"]:
        frise = {**jour, **projeter_frise(jour, fuseau, reference=reference if jour["aujourd_hui"] else None)}
        if not jour.get("inexistante"):
            frise["url_jour"] = _url_calendrier(ContexteCalendrier(frise["date"], "jour"), agent)
        for element in (*frise["segments"], *frise["details"]):
            portion = element["portion"]
            statut = portion["statut"]
            element["url"] = liens[f'{portion["creneau_id"]}:{jour["date"]}']
            element["texte"] = couleur_texte_evenement(statut["couleur"])
            statuts[statut["id"]] = statut
        jours.append(frise)
    return {
        "jours": jours,
        "statuts": sorted(statuts.values(), key=lambda s: (s["ordre"] is None, s["ordre"], s["code"])),
        "heures": range(25),
        "saut": any(j["zone"] and j["zone"]["type"] == "saut" for j in jours),
    }


def _mois_personnel(frise, contexte, agent):
    """Regroupe les jours projetés en lignes ISO sans élargir la lecture."""
    jours = frise["jours"]
    semaines = []
    for debut in range(0, len(jours), 7):
        ligne = jours[debut:debut + 7]
        lundi, dimanche = ligne[0]["date"], ligne[-1]["date"]
        iso = lundi.isocalendar()
        ancre = contexte.ancre if lundi <= contexte.ancre <= dimanche else lundi
        semaines.append({
            "numero": iso.week, "annee": iso.year, "lundi": lundi, "dimanche": dimanche,
            "url": _url_calendrier(ContexteCalendrier(ancre, "semaine"), agent),
            "jours": ligne,
        })
        for jour in ligne:
            date_jour = jour["date"]
            jour.update(
                resumer_jour_mois(jour), hors_mois=date_jour.month != contexte.ancre.month,
                url_semaine=_url_calendrier(ContexteCalendrier(date_jour, "semaine"), agent),
            )
    return {**frise, "semaines": semaines}


@login_required
@never_cache
def mes_disponibilites(request):
    droits = habilitations_requete(request)
    selecteur = cat.DISPONIBILITES_AUTRUI in droits
    cible = request.GET.get("agent")
    if not cible:
        # Le compte et ses préférences mobiles (C6-O03) sont lus avec le profil, en une requête.
        profil = (ProfilAgent.objects.select_related("utilisateur", JOINTURE_PREFERENCES)
                  .filter(utilisateur=request.user).first()
                  if not request.user.is_staff and not request.user.is_superuser else None)
        if profil is None and not selecteur:
            return redirect("planning_hebdomadaire" if peut_consulter_planning(
                request.user, profil_present=False, droits=droits,
            ) else "mon_profil")
    else:
        profil = _cible(request)

    fuseau = timezone.get_current_timezone()
    reference = timezone.now()
    aujourd_hui = reference.astimezone(fuseau).date()
    vue = request.GET.get("vue", _vue_initiale(request))
    if vue not in VUES:
        return HttpResponseBadRequest("Représentation de calendrier inconnue.")
    try:
        ancre = _date_calendrier(request, aujourd_hui)
        contexte = ContexteCalendrier(ancre, vue)
        precedent, suivant = contexte.decaler(-1), contexte.decaler(1)
        contexte.limites()
        intervalle_jour(ancre, fuseau)
        calendrier = projeter_calendrier(request.user, droits, profil, contexte, reference, fuseau) if profil else None
    except (ValueError, OverflowError):
        return HttpResponseBadRequest("Date civile ou période de calendrier invalide.")

    candidats = ()
    if selecteur:
        candidats = FiltresNomsComposesForm({}).filtrer(
            ProfilAgent.objects.select_related("utilisateur").filter(
                utilisateur__is_active=True, utilisateur__is_staff=False, utilisateur__is_superuser=False,
            ).exclude(utilisateur=request.user)
        )

    if request.session.get(CLE_DATE_CALENDRIER) != ancre.isoformat():
        request.session[CLE_DATE_CALENDRIER] = ancre.isoformat()
    autrui = profil is not None and profil.utilisateur_id != request.user.pk
    agent = profil.pk if autrui else None
    peut_modifier = profil is not None and profil.utilisateur.is_active and (not autrui or selecteur)
    # C6-O03 : un toucher sur une journée (bandeau, case du mois) ouvre la vue choisie
    # par l'agent pour la vue courante, à la date touchée. Mobile uniquement.
    preferences_mobiles = lire_preferences(profil.utilisateur if profil is not None and not autrui else request.user)
    destination = vue_destination(preferences_mobiles, vue)
    liens_bandeau = [
        {**jour, "jour": date.fromisoformat(jour["date"]),
         "url": _url_calendrier(ContexteCalendrier(date.fromisoformat(jour["date"]), destination), agent)}
        for jour in calendrier["bandeau"]
    ] if calendrier else []
    semaine = ancre.isocalendar()
    evenements = _evenements_transitoires(calendrier, profil, contexte) if calendrier else []
    frise = _frise_personnelle(
        calendrier, evenements, fuseau, agent, reference=reference if vue == "semaine" else None,
    ) if calendrier else None
    semaine_horizontale = frise if vue == "semaine" else None
    editeur_hebdomadaire = None
    if semaine_horizontale and peut_modifier and peut_consulter_planning(request.user, droits=droits):
        statuts_visibles = [statut["id"] for statut in frise["statuts"]]
        editeur_hebdomadaire = [
            {"objet": statut, "texte": couleur_texte_evenement(statut.couleur_affichage)}
            for statut in StatutDisponibilite.objects.filter(Q(actif=True) | Q(pk__in=statuts_visibles))
        ]
    for jour in frise["jours"] if frise else ():
        if not jour.get("inexistante"):
            jour["url_journee"] = _url_calendrier(ContexteCalendrier(jour["date"], destination), agent)
    mois = _mois_personnel(frise, contexte, agent) if frise and vue == "mois" else None
    url_ajouter = _url_cible("ajouter_disponibilite", profil, contexte=contexte) if peut_modifier else ""
    url_declarer = f"{url_ajouter}&declarer_ancre=1" if url_ajouter and frise else ""
    heure_locale = reference.astimezone(fuseau)
    minute_locale = 60 * heure_locale.hour + heure_locale.minute
    return render(request, "planning/mes_disponibilites.html", {
        "calendrier": calendrier, "contexte": contexte, "aujourd_hui": aujourd_hui,
        "annee_iso": semaine.year, "semaine_iso": semaine.week,
        "evenements": evenements, "semaine_horizontale": semaine_horizontale,
        "editeur_hebdomadaire": editeur_hebdomadaire,
        "frise_mobile": frise if vue != "mois" else None, "mois_personnel": mois,
        "frise_personnelle": frise, "minute_locale": str(minute_locale),
        "url_ajout_frise": url_ajouter if frise else "",
        "profil": profil, "autrui": autrui, "peut_modifier": peut_modifier,
        "historique_autrui_limite": autrui and cat.HISTORIQUE_DISPONIBILITES not in droits,
        "agent_selectionne": agent, "selecteur": selecteur,
        "candidats": candidats,
        "possede_profil": profil is not None and (not autrui or ProfilAgent.objects.filter(
            utilisateur=request.user, utilisateur__is_staff=False, utilisateur__is_superuser=False,
        ).exists()),
        "url_soi": _url_calendrier(contexte),
        "url_precedent": _url_calendrier(replace(contexte, ancre=precedent), agent),
        "url_suivant": _url_calendrier(replace(contexte, ancre=suivant), agent),
        "url_aujourd_hui": _url_calendrier(replace(contexte, ancre=aujourd_hui), agent),
        "url_semaine_depuis_jour": _url_calendrier(replace(contexte, vue="semaine"), agent) if vue == "jour" else "",
        "mini_debut_semaine": contexte.lundi if vue == "semaine" else None,
        "vues": [(cle, libelle, _url_calendrier(replace(contexte, vue=cle), agent))
                 for cle, libelle in VUES.items()],
        "bandeau": liens_bandeau,
        "url_ajouter": url_ajouter, "url_declarer": url_declarer,
        "url_copier": _url_cible("copier_journee", profil, contexte=contexte) if peut_modifier else "",
        "url_supprimer_dates": _url_cible("supprimer_dates", profil, contexte=contexte) if peut_modifier else "",
        "selecteur_vues_masque": preferences_mobiles["selecteur_vues"] == "masque",
        "destinations_journee": destinations_menu(preferences_mobiles, vue),
    })


def _frises_apercu(comparaison, limite):
    fuseau = timezone.get_current_timezone()
    fenetres, avant, apres = comparaison
    fenetre_globale = Intervalle(fenetres[0][1].debut, fenetres[-1][1].fin)
    jours_visibles = {jour for jour, fenetre in fenetres if not limite or fenetre.fin > limite}
    statuts = StatutDisponibilite.objects.in_bulk({c.statut_id for c in (*avant, *apres)})
    couleurs = {pk: couleur_texte_evenement(statut.couleur_affichage) for pk, statut in statuts.items()}

    def par_jour(creneaux):
        morceaux = {}
        for numero, creneau in enumerate(creneaux, 1):
            plage = creneau.intervalle.intersection(fenetre_globale)
            if not plage or limite and plage.fin <= limite:
                continue
            if limite and plage.debut < limite:
                plage = Intervalle(limite, plage.fin)
            for jour, portion in projeter_jours(plage, fuseau):
                if jour not in jours_visibles:
                    continue
                statut = statuts[creneau.statut_id]
                morceaux.setdefault(jour, []).append({
                    "creneau_id": numero, "debut": decrire_borne(portion.debut, fuseau),
                    "fin": decrire_borne(portion.fin, fuseau),
                    "statut": {"code": statut.code, "libelle": statut.libelle, "couleur": statut.couleur_affichage,
                               "archive": not statut.actif, "mobilisable": statut.mobilisable},
                    "texte": couleurs[statut.pk],
                })
        for portions in morceaux.values():
            portions.sort(key=lambda portion: portion["debut"]["utc"])
        return morceaux

    avant, apres = par_jour(avant), par_jour(apres)
    for jour, fenetre in fenetres:
        if limite and fenetre.fin <= limite:
            continue
        axe = {"date": jour.isoformat(), "debut_utc": fenetre.debut.isoformat(), "fin_utc": fenetre.fin.isoformat(),
               "lecture_autorisee": True, "transitions": transitions_du_jour(fenetre, fuseau), "bornes_precises": True}
        frises = [projeter_frise({**axe, "portions": portions.get(jour, [])}, fuseau) for portions in (avant, apres)]
        for frise in frises:
            for element in frise["segments"]:
                element["texte"] = element["portion"]["texte"]
        yield {"date": jour, "duree": int(fenetre.duree.total_seconds() // 3600),
               "frises": tuple(zip(("Avant", "Après"), frises))}


def _apercu(request, apercu, retour, *, message=None, statut=200, preuve=None, restauration_base=False, direct=False,
            operation=None):
    avant, apres, jours = (), (), ()
    comparaison = ()
    profil_cible = None
    if apercu:
        profil_cible = ProfilAgent.objects.select_related("utilisateur").get(pk=apercu.profil_id)
        aujourd_hui = timezone.localdate()
        limite = None
        if (profil_cible.utilisateur_id != request.user.pk
                and cat.HISTORIQUE_DISPONIBILITES not in habilitations_requete(request)):
            limite = intervalle_jour(aujourd_hui, timezone.get_current_timezone()).debut
        plan = apercu.plan
        if apercu.comparaison:
            comparaison = tuple(_frises_apercu(apercu.comparaison, limite))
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
    contexte = _contexte_retour(request)
    cible = profil_cible.pk if profil_cible else request.GET.get("agent")
    parametres = {"agent": cible} if cible else {}
    if contexte:
        parametres.update(ancre=contexte.ancre.isoformat(), vue=contexte.vue)
    url_confirmer = reverse("confirmer_disponibilite")
    if parametres:
        url_confirmer += "?" + urlencode(parametres)
    classique = request.POST.get("parcours") == "classique" or request.resolver_match.url_name == "supprimer_disponibilite"
    # Lot E (EC) : copie et suppression collectives présentées en calendriers mensuels Avant / Après.
    collectif = None
    if apercu and operation in OPERATIONS_COLLECTIVES:
        collectif = projeter_apercu_collectif(
            request.user, habilitations_requete(request), profil_cible, apercu.plan, statuts,
            timezone.now(), timezone.get_current_timezone(), operation=operation,
        )
    return render(request, "planning/apercu_disponibilites.html", {
        "apercu": apercu, "retour": retour, "message": message,
        "profil_cible": profil_cible if profil_cible and (not classique or profil_cible.utilisateur_id != request.user.pk) else None,
        "url_confirmer": url_confirmer,
        "preuve": apercu.preuve if apercu else preuve, "avant": avant, "apres": apres, "jours": jours,
        "conflit": statut == 409, "restauration_base": restauration_base,
        "classique": classique,
        "cle_confirmation": _cle_confirmation_classique(request.user.pk) if classique else None,
        "touche_autrui": bool(apercu and service.touche_autre_declaration(apercu.plan)),
        "direct": direct,
        "comparaison": comparaison,
        "decalages": [a for a in apercu.plan.avertissements if a.code == "decalage_jour_semaine"] if apercu else [],
        "collectif": collectif,
    }, status=statut)


OPERATIONS_COLLECTIVES = ("copier", "supprimer_jours")


def _preparer_apercu(request, profil, commande, retour):
    apercu = service.preparer_disponibilites(auteur_id=request.user.pk, profil_id=profil.pk, commande=commande)
    return _apercu(request, apercu, retour, operation=commande["type"])


@login_required
@never_cache
@require_POST
def confirmer_disponibilite(request):
    preuve = request.POST.get("preuve", "")
    contexte = _contexte_retour(request)
    retour = _url_calendrier(contexte, request.GET.get("agent"))
    classique = request.headers.get("Accept") == "application/json" and request.POST.get("parcours") == "classique"
    try:
        resultat = service.confirmer_disponibilites(
            auteur_id=request.user.pk, preuve=preuve,
            automatique=classique and request.POST.get("automatique") == "1",
            accuse_decalage=request.POST.get("accuse_decalage") == "1",
        )
    except service.AccuseDecalageRequis as erreur:
        if classique:
            return JsonResponse({"etat": "accuse_decalage_requis"}, status=400)
        return _apercu(request, None, retour, message=erreur.message, statut=400)
    except PermissionDenied:
        if classique:
            return JsonResponse({"etat": "acces_refuse"}, status=403)
        raise
    except service.ResultatDisponibilitesIncertain as erreur:
        if classique:
            return JsonResponse({"etat": "incertain"}, status=503)
        return _apercu(request, None, retour, message=erreur.message, statut=503, preuve=preuve)
    if isinstance(resultat, service.ConflitDisponibilites):
        return _apercu(request, resultat.apercu, retour, message=resultat.message, statut=409,
                       restauration_base=resultat.restauration_base, operation=resultat.commande.get("type"))
    # ED : message propre à la suppression ; les reçus antérieurs n'ont pas d'opération.
    retour_message = ("Aucune disponibilité modifiée." if resultat["sans_effet"]
                      else "Dates supprimées." if resultat.get("operation") == "supprimer_jours"
                      else "Disponibilités enregistrées.")
    if not classique or request.headers.get("X-Dispo-Affichage") != "modale":
        messages.success(request, retour_message)
    destination = _url_calendrier(contexte, resultat["profil_id"])
    if classique:
        return JsonResponse({"etat": "confirme", "retour": destination, "message": retour_message})
    return redirect(destination)


SEL_FORMULAIRE = "planning.formulaire-disponibilite.v1"


def _cle_confirmation_classique(compte):
    return salted_hmac("planning.confirmation-classique.v1", str(compte), algorithm="sha256").hexdigest()


def _borne_affichee(instant):
    local = timezone.localtime(instant)
    return [local.date().isoformat(), local.strftime("%H:%M")]


def _initialiser_declaration(request, contexte, local):
    explicite = request.GET.get("date")
    jour = contexte.ancre if contexte else local.date()
    if explicite:
        jour = date.fromisoformat(explicite)
    passe = jour < local.date()
    if passe or (not contexte and not explicite):
        debut = [local.date(), local.strftime("%H:%M")]
    else:
        debut = [jour, request.GET.get("heure", "")]
    fin = [debut[0], ""]
    if request.GET.get("fin_date") and request.GET.get("fin_heure"):
        fin = [date.fromisoformat(request.GET["fin_date"]), request.GET["fin_heure"]]
    return {"debut": debut, "fin": fin}, passe


def _mesurer_bornes(commande, initial, instant):
    fuseau = timezone.get_current_timezone()
    try:
        bornes = []
        for nom in ("debut", "fin"):
            saisie = commande[nom]
            civil = service.borne_civile_saisie(saisie, fuseau, fin=nom == "fin")
            bornes.append(resoudre_borne(civil, fuseau).instant if civil else initial[nom])
        debut, fin = bornes
        duree_saisie = Intervalle(debut, fin).duree.total_seconds()
        if all(commande[nom] for nom in ("debut", "fin")) and duree_saisie < 60:
            raise ErreurTemporelle("duree_saisie_inferieure_minute")
        if fin <= instant:
            raise ErreurTemporelle("fin_ecoulee")
        return JsonResponse({
            "secondes": Intervalle(max(debut, instant), fin).duree.total_seconds(),
            "debut_rabattu": debut < instant,
        })
    except (ErreurTemporelle, OverflowError) as erreur:
        return JsonResponse({"erreur": service.message_erreur_saisie(erreur).message}, status=422)


def _occurrence_du_point_entree(request, nom, borne):
    prefixe = "fin_" if nom == "fin" else ""
    occurrence = request.GET.get(prefixe + "occurrence")
    if borne == [request.GET.get(prefixe + "date"), request.GET.get(prefixe + "heure")] and occurrence in ("1", "2"):
        return [*borne, int(occurrence)]
    return borne


def _formulaire_disponibilite(request, pk=None, *, suppression=False):
    profil = _cible(request, ecriture=True)
    contexte = _contexte_retour(request)
    retour = _url_calendrier(contexte, profil.pk)
    instant = timezone.now()
    initial, origine, jour, jeton = {}, None, None, None
    ancre_passee = False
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
        jeton = {
            "auteur": request.user.pk, "profil": profil.pk, "jour": jour.isoformat(),
            "fuseau": str(timezone.get_current_timezone()), "source": service.identite_ligne_classique(origine),
            "bornes": {nom: _borne_affichee(initial[nom]) for nom in ("debut", "fin")},
        }
        initial["origine"] = signing.dumps(jeton, salt=SEL_FORMULAIRE)
    elif request.method == "GET":
        local = timezone.localtime(instant)
        try:
            initial, ancre_passee = _initialiser_declaration(request, contexte, local)
        except (ValueError, OverflowError):
            return HttpResponseBadRequest("Dates de préremplissage invalides.")
        initial["statut"] = StatutDisponibilite.objects.get(code=StatutDisponibilite.CODE_IND).pk
    if suppression:
        commande = {"type": "supprimer", "pk": pk, "jour": jour.isoformat(), "fuseau_classique": jeton["fuseau"]}
        return _preparer_apercu(request, profil, commande, retour)

    formulaire = DisponibiliteForm(
        request.POST if request.method == "POST" else None, initial=initial,
        statut_initial=origine.statut_id if origine else None,
    )
    if request.method == "POST" and formulaire.is_valid():
        donnees = formulaire.cleaned_data
        commande = {"type": "modifier" if origine else "declarer", "statut": donnees["statut"].pk,
                    "fuseau_classique": str(timezone.get_current_timezone())}
        try:
            if origine:
                ouvert = signing.loads(donnees["origine"], salt=SEL_FORMULAIRE, max_age=service.DUREE_PREUVE)
                if any(ouvert[champ] != jeton[champ] for champ in ("auteur", "profil", "jour", "fuseau", "source")):
                    raise signing.BadSignature
                commande.update(pk=pk, jour=jour.isoformat())
            for nom in ("debut", "fin"):
                valeur = donnees[nom]
                commande[nom] = (None if valeur == ouvert["bornes"][nom] else valeur) if origine else (
                    _occurrence_du_point_entree(request, nom, valeur)
                )
            if request.POST.get("mesurer") == "1":
                return _mesurer_bornes(commande, initial, instant)
            apercu = service.preparer_disponibilites(
                auteur_id=request.user.pk, profil_id=profil.pk, commande=commande,
                source_classique=jeton["source"] if origine else None,
            )
            direct = request.POST.get("parcours") == "classique" and not service.apercu_classique_requis(apercu.plan)
            return _apercu(request, apercu, retour, direct=direct)
        except signing.BadSignature:
            formulaire.add_error(None, "Le créneau ou le contexte d’ouverture a changé ou a expiré. Revenez au calendrier pour rouvrir le créneau.")
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
    if request.POST.get("mesurer") == "1":
        erreur = next(iter(formulaire.non_field_errors()), "Complétez les dates, les heures et le statut.")
        return JsonResponse({"erreur": erreur}, status=422)
    return render(request, "planning/formulaire_disponibilite.html", {
        "formulaire": formulaire, "modification": origine is not None, "retour": retour,
        "ancre_passee": ancre_passee,
        "aujourd_hui": timezone.localdate(instant),
        "fuseau": timezone.get_current_timezone_name(),
        "cle_confirmation": _cle_confirmation_classique(request.user.pk),
        "statuts": [{"objet": statut, "texte": couleur_texte_evenement(statut.couleur_affichage)}
                    for statut in formulaire.fields["statut"].queryset],
        "profil_cible": profil if profil.utilisateur_id != request.user.pk else None,
        "url_supprimer": _url_cible("supprimer_disponibilite", profil, args=[pk], jour=jour,
                                   contexte=contexte) if origine else None,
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
        retour = _url_calendrier(_contexte_retour(request), request.GET.get("agent"))
        return _apercu(request, None, retour, message=erreur.message, statut=400)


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
    """« Copie dates » (lot E, EB) : sélection des sources et des ancres, puis aperçu serveur.

    La route historique ``copier-journee/`` est conservée (Q5). Aucune écriture ici :
    la préparation renvoie l'aperçu signé, seule la confirmation écrit.
    """
    profil = _cible(request, ecriture=True)
    contexte = _contexte_retour(request)
    retour = _url_calendrier(contexte, profil.pk)
    erreur, archives = None, []
    if request.method == "POST":
        substitutions = _substitutions_copie(request.POST)
        try:
            sources = _dates_copie(request.POST.get("sources", ""))
            ancres = _dates_copie(request.POST.get("ancres", ""))
            periodes = _periodes_copie(request.POST.get("periodes", ""))
            if not sources or not (ancres or periodes):
                raise ValidationError("Sélectionnez au moins une date source et une date cible.")
            commande = {
                "type": "copier", "sources": [d.isoformat() for d in sources],
                "ancres": [d.isoformat() for d in ancres], "substitutions": substitutions,
            }
            if periodes:
                # EC bis : répétition bornée ; absente des commandes sans période (empreintes inchangées).
                commande["periodes"] = [[d.isoformat(), f.isoformat()] for d, f in periodes]
            return _preparer_apercu(request, profil, commande, retour)
        except ValidationError as exception:
            erreur = " ".join(exception.messages)
            ids = getattr(exception, "statuts_archives", ())
            if ids:
                archives = list(StatutDisponibilite.objects.filter(actif=False, pk__in=set(ids)).order_by("code"))
                for archive in archives:
                    archive.substitution = str(substitutions.get(str(archive.pk), ""))
    statuts_actifs = [
        {"objet": statut, "texte": couleur_texte_evenement(statut.couleur_affichage)}
        for statut in StatutDisponibilite.objects.filter(actif=True)
    ] if archives else []
    mois_initial = (contexte.ancre if contexte else timezone.localdate()).strftime("%Y-%m")
    return render(request, "planning/copier_dates.html", {
        "retour": retour, "profil": profil,
        "profil_cible": profil if profil.utilisateur_id != request.user.pk else None,
        "mois_initial": mois_initial, "plafond": PLAFOND_COPIE,
        "cle_confirmation": _cle_confirmation_classique(request.user.pk),
        "erreur": erreur, "archives": archives, "statuts_actifs": statuts_actifs,
        "url_preparer": request.get_full_path(),
    })


PLAFOND_COPIE = 1500


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def supprimer_dates_disponibilites(request):
    """« Supprimer dates » (lot E, ED) : sélection libre des journées, puis aperçu serveur.

    Aucune écriture ici : la préparation renvoie l'aperçu signé, seule la confirmation écrit.
    Le moteur refuse les journées passées et ne supprime que les portions futures d'aujourd'hui.
    """
    profil = _cible(request, ecriture=True)
    contexte = _contexte_retour(request)
    retour = _url_calendrier(contexte, profil.pk)
    erreur = None
    if request.method == "POST":
        try:
            jours = _dates_copie(request.POST.get("jours", ""), operation="suppression")
            if not jours:
                raise ValidationError("Sélectionnez au moins une date.")
            commande = {"type": "supprimer_jours", "jours": [d.isoformat() for d in jours]}
            return _preparer_apercu(request, profil, commande, retour)
        except ValidationError as exception:
            erreur = " ".join(exception.messages)
    mois_initial = (contexte.ancre if contexte else timezone.localdate()).strftime("%Y-%m")
    return render(request, "planning/supprimer_dates.html", {
        "retour": retour, "profil": profil,
        "profil_cible": profil if profil.utilisateur_id != request.user.pk else None,
        "mois_initial": mois_initial, "plafond": PLAFOND_COPIE,
        "cle_confirmation": _cle_confirmation_classique(request.user.pk),
        "erreur": erreur, "url_preparer": request.get_full_path(),
    })


def _dates_copie(valeur, *, operation="copie"):
    """Liste de dates ISO séparées par des virgules, dédoublonnée et bornée avant tout calcul."""
    if len(valeur) > 11 * PLAFOND_COPIE:
        raise ValidationError("La suppression est limitée à 1 500 journées par opération." if operation == "suppression"
                              else "La copie est limitée à 1 500 journées cibles par opération.")
    dates = set()
    for element in filter(None, (morceau.strip() for morceau in valeur.split(","))):
        try:
            dates.add(date.fromisoformat(element))
        except ValueError:
            raise ValidationError("Une date sélectionnée est invalide.") from None
    return sorted(dates)


def _periodes_copie(valeur):
    """Périodes « début/fin » séparées par des virgules (EC bis), bornées avant tout calcul.

    Bornes inversées et chevauchements sont refusés explicitement, jamais corrigés.
    """
    if len(valeur) > 22 * PLAFOND_COPIE:
        raise ValidationError("La copie est limitée à 1 500 journées cibles par opération.")
    periodes = set()
    for element in filter(None, (morceau.strip() for morceau in valeur.split(","))):
        try:
            debut, fin = (date.fromisoformat(borne) for borne in element.split("/"))
        except ValueError:
            raise ValidationError("Une période sélectionnée est invalide.") from None
        if debut > fin:
            raise ValidationError("Une période de répétition se termine avant de commencer.")
        periodes.add((debut, fin))
    periodes = sorted(periodes)
    if any(suivante[0] <= precedente[1] for precedente, suivante in zip(periodes, periodes[1:])):
        raise ValidationError("Deux périodes de répétition se chevauchent.")
    return periodes


def _substitutions_copie(donnees):
    return {
        nom.removeprefix("substitution_"): int(valeur)
        for nom, valeur in donnees.items()
        if nom.startswith("substitution_") and nom.removeprefix("substitution_").isascii()
        and nom.removeprefix("substitution_").isdecimal() and valeur.isascii() and valeur.isdecimal()
        and len(nom) <= 31 and len(valeur) <= 18
    }


def _mois_selection(valeur):
    """Mois civil ``AAAA-MM`` ; les années extrêmes restent refusées par la projection."""
    if not isinstance(valeur, str) or len(valeur) != 7 or valeur[4] != "-":
        raise ValueError
    annee, mois = valeur[:4], valeur[5:]
    if not (annee.isascii() and annee.isdecimal() and mois.isascii() and mois.isdecimal()):
        raise ValueError
    return date(int(annee), int(mois), 1)


@login_required
@never_cache
@require_http_methods(["GET"])
def selection_dates_mois(request):
    """Lecture bornée à un mois des mini-frises d'un agent pour le calendrier de sélection (lot E)."""
    profil = _cible(request, ecriture=True)
    usage = request.GET.get("usage")
    if usage not in USAGES_SELECTION:
        return JsonResponse({"erreur": "Usage de sélection inconnu."}, status=400)
    try:
        mois = _mois_selection(request.GET.get("mois"))
        donnees = projeter_mois_selection(
            request.user, habilitations_requete(request), profil, mois, usage,
            timezone.now(), timezone.get_current_timezone(),
        )
    except (ValueError, OverflowError, ErreurTemporelle):
        return JsonResponse({"erreur": "Mois invalide (format AAAA-MM)."}, status=400)
    return JsonResponse(donnees)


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
