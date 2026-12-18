from collections import defaultdict
from contextlib import nullcontext
import json

from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError, OperationalError, transaction
from django.db.models import Count
from django.http import Http404
from django.shortcuts import render
from django.urls import reverse
from django.utils.cache import patch_vary_headers
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from . import catalogue_habilitations as cat
from .autorisations import (GROUPE_ADMINISTRATEURS, charger_attributions, exiger_administrateur_dispo,
                            habilitations_requete, profils_visibles_annuaire)
from .fiches_agents import url_fiche
from .filtres_agents import FiltresMatriceForm
from .habilitations import cle_stockage, preparer
from .identites_matrices import homonymes, identite_agent, identite_profil
from .preferences_matrices import DOMAINES, contexte_affichage
from .services.droits import empreinte, origines_heritees
from .services.lots_habilitations import ADMIN, CONFLIT, catalogue_profils, normaliser

ONGLETS = {"profils": "Profils attribués", "individuelles": "Habilitations individuelles", "gestion": "Gestion des profils"}


def cellule(ligne, col, nom, presente, revision, *, sources=(), modifiable=True):
    return {"col": col, "cle": f"{ligne}/{col}", "nom": nom, "presente": presente, "sources": sources,
            "modifiable": modifiable, "revision": revision}


def lignes_agents(request, mode, catalogue, filtres, colonnes):
    droits = habilitations_requete(request)
    query = profils_visibles_annuaire(droits).select_related("utilisateur", "grade")
    agents = list(filtres.filtrer(query))
    attributions = charger_attributions([p.utilisateur for p in agents])
    ambigus = homonymes()
    navigation = {"matrice": mode, "retour_matrice": request.GET.urlencode()}
    for agent in agents:
        u = agent.utilisateur
        attr = attributions[u.pk]
        rev = empreinte([u.is_active, attr.administrateur, sorted(attr.delegations),
                         [(pk, catalogue[pk].revision) for pk in sorted(attr.profils)]])
        cellules = []
        for col, nom in colonnes:
            if mode == "profils":
                p = catalogue.get(col)
                present = col in attr.profils if p else attr.administrateur
                cellules.append(cellule(agent.pk, col, nom, present, rev + (str(p.revision) if p else ""),
                                        modifiable=not p or (not p.protege and (present or not p.archive))))
            else:
                cellules.append(cellule(agent.pk, col, nom, col in attr.delegations, rev, sources=origines_heritees(attr, col)))
        yield {"id": agent.pk, "identite": identite_agent(agent, ambigus), "agent": agent,
               "url": url_fiche(request, agent, rubrique="habilitations", navigation=navigation), "cellules": cellules}


def lignes_gestion(request, catalogue, colonnes):
    groupes = list(Group.objects.values("pk", "name").annotate(nombre=Count("user")))
    comptes = {g["pk"]: g["nombre"] for g in groupes}
    lignes = [{"id": ADMIN, "nom": GROUPE_ADMINISTRATEURS, "nombre": g["nombre"], "reserve": True,
               "identite": identite_profil(GROUPE_ADMINISTRATEURS, marques=["Réservé"]),
               "url": reverse("profil_administrateur_reserve"),
               "cellules": [cellule(ADMIN, c, n, True, "", modifiable=False) for c, n in colonnes]}
              for g in groupes if g["name"] == GROUPE_ADMINISTRATEURS]
    for p in catalogue.values():
        lignes.append({"id": p.pk, "nom": p.nom, "archive": p.archive, "nombre": comptes[p.groupe_id],
                       "identite": identite_profil(p.nom, marques=["Archivé"] if p.archive else []),
                       "url": reverse("profil_habilitation", args=[p.pk]),
                       "cellules": [cellule(p.pk, c, n, c in p.codes, str(p.revision), modifiable=not p.archive and not p.protege)
                                    for c, n in colonnes]})
    recherche = request.GET.get("recherche", "").strip().casefold()
    lignes = [l for l in lignes if recherche in l["nom"].casefold()
              and (request.GET.get("archives") or not l.get("archive"))]
    return sorted(lignes, key=lambda l: l["nombre"] if request.GET.get("tri") == "nombre" else l["nom"].casefold(),
                  reverse=request.GET.get("ordre") == "desc")


def contexte(request, mode):
    catalogue = catalogue_profils()
    filtres = FiltresMatriceForm(request.GET, categories={}, mode_fonctions=True)
    if mode == "gestion":
        filtres.fields["tri"].choices = [("nom", "Nom"), ("nombre", "Titulaires")]
    filtres.is_valid()
    groupes = defaultdict(list)
    if mode == "profils":
        groupes["Profils"].append((ADMIN, GROUPE_ADMINISTRATEURS))
        groupes["Profils"].extend((p.pk, p.nom + (" (archivé)" if p.archive else ""))
                                 for p in sorted(catalogue.values(), key=lambda p: p.nom.casefold()))
    else:
        for code, droit in cat.CATALOGUE.items():
            groupes[droit.domaine].append((code, droit.libelle))
    colonnes = [col for groupe in groupes.values() for col in groupe]
    lignes = (lignes_gestion(request, catalogue, colonnes) if mode == "gestion"
              else list(lignes_agents(request, mode, catalogue, filtres, colonnes)))
    for ligne in lignes:
        ligne["revision_selection"] = empreinte([c["revision"] for c in ligne["cellules"]])
    return {"mode": mode, "onglets": ONGLETS.items(), "lignes": lignes, "groupes": groupes.items(),
            "colonnes": colonnes, "filtres": filtres, "url_filtres": reverse("matrice_habilitations", args=[mode]),
            "stockage": cle_stockage(request)}


def affichage(request, ctx):
    return contexte_affichage(request, ctx["mode"], [
        (DOMAINES.get(domaine, "profils"), domaine, colonnes) for domaine, colonnes in ctx["groupes"]
    ])


def lire_lot(request, ctx):
    visibles = {c["cle"]: c for ligne in ctx["lignes"] for c in ligne["cellules"] if c["modifiable"]}
    creations = []
    modifications = []
    if "lot" in request.POST:
        try:
            lot = json.loads(request.POST["lot"])
            if not isinstance(lot, dict) or set(lot) != {"creations", "cellules"} or not isinstance(lot["cellules"], list):
                raise ValidationError("Format du lot invalide.")
            creations = lot["creations"]
            for cle, revision, ajouter in lot["cellules"]:
                if cle not in visibles or visibles[cle]["revision"] != revision:
                    raise ValidationError(CONFLIT)
                modifications.append([*cle.split("/"), ajouter])
        except (ValueError, KeyError, TypeError, RecursionError) as erreur:
            raise ValidationError("Format du lot invalide.") from erreur
    else:
        for valeur in request.POST.getlist("cellule"):
            cle, _, revision = valeur.partition("|")
            if cle not in visibles or visibles[cle]["revision"] != revision:
                raise ValidationError(CONFLIT)
            modifications.append([*cle.split("/"), not visibles[cle]["presente"]])
        for index, nom in enumerate(request.POST.getlist("creation_nom")):
            if nom.strip():
                creations.append({"nom": nom, "droits": request.POST.getlist(f"creation_droit_{index}")})
        action = request.POST.get("action_selection")
        if action in {"attribuer", "retirer"}:
            souhait = action == "attribuer"
            revisions = {str(l["id"]): l["revision_selection"] for l in ctx["lignes"]}
            for selection in request.POST.getlist("selection"):
                ligne, _, revision = selection.partition("|")
                if revisions.get(ligne) != revision:
                    raise ValidationError(CONFLIT)
                cle = f"{ligne}/{request.POST.get('colonne', '')}"
                if cle in visibles and visibles[cle]["presente"] != souhait:
                    modifications.append([*cle.split("/"), souhait])
        if request.POST.get("nouveau_nom"):
            creations.append({"nom": request.POST["nouveau_nom"], "droits": request.POST.getlist("nouveau_droit")})
    return normaliser(ctx["mode"], modifications, creations)


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def matrice(request, mode):
    if mode not in ONGLETS:
        raise Http404
    exiger_administrateur_dispo(request.user, droits=habilitations_requete(request))
    fragment = request.method == "GET" and request.headers.get("X-Dispo-Resultats") == "1"
    with transaction.atomic() if request.method == "POST" else nullcontext():
        ctx = contexte(request, mode)
        if not fragment and request.method == "GET":
            ctx["lot_termine"] = request.session.pop("matrice_terminee_" + mode, None)
        status = 200
        if request.method == "POST":
            try:
                operation = lire_lot(request, ctx)
                if request.POST.get("continuer") == "oui":
                    return corriger(request, operation)
                return preparer(request, operation)
            except ValidationError as erreur:
                ctx["erreur"] = " ".join(erreur.messages)
                status = 409
            except (IntegrityError, OperationalError):
                ctx["erreur"] = "Conflit de modification. Rechargez la matrice."
                status = 409
        if not fragment:
            ctx.update(affichage(request, ctx))
        rep = render(request, "planning/_table_habilitations.html" if fragment else "planning/liste_habilitations.html",
                     ctx, status=status if ctx["filtres"].is_valid() else 400)
    patch_vary_headers(rep, ["X-Dispo-Resultats"])
    if fragment:
        rep["X-Dispo-Resultats"] = "1"
    return rep


def corriger(request, operation):
    ctx = contexte(request, operation["mode"])
    demandes = {f"{ligne}/{col}": valeur for ligne, col, valeur in operation["cellules"]}
    cellules = []
    for ligne in ctx["lignes"]:
        for c in ligne["cellules"]:
            if c["cle"] in demandes:
                c["preparee"] = True
                cellules.append([c["cle"], c["revision"], demandes[c["cle"]]])
    ctx["restauration"] = {"cellules": cellules, "creations": operation["creations"]}
    ctx.update(affichage(request, ctx))
    return render(request, "planning/liste_habilitations.html", ctx)
