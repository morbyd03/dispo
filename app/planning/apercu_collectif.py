"""Aperçu collectif du lot E (EC) : calendriers mensuels Avant / Après calculés côté serveur.

Commun à la copie de dates (EB) et à la suppression collective (ED). Les journées
concernées proviennent exclusivement du plan du calculateur ; les autres journées
des mois affichés reprennent la lecture bornée du calendrier personnel. Aucune
reconstruction du résultat n'est confiée au navigateur.
"""

from collections import Counter
from datetime import date, datetime

from .calendrier_personnel import ContexteCalendrier, decrire_borne, decrire_statut, projeter_calendrier, resumer_jour_mois
from .frise_civile import couleur_texte_evenement, projeter_frise


EFFETS = {
    "ajout": "Ajout",
    "remplacement": "Remplacement",
    "effacement": "Effacement",
    "inchange": "Inchangée",
}



def _libelle_effet(effet, operation):
    # ED : la journée en cours ne perd que ses heures à venir.
    if effet == "remplacement" and operation != "copier":
        return "Suppression partielle"
    return EFFETS[effet]


def _statut_inconnu(pk):
    return {"id": pk, "code": "?", "libelle": "Statut indisponible", "couleur": "#888888",
            "archive": False, "mobilisable": False, "ordre": None}


def _etat(jour, creneaux, statuts, fuseau):
    """Mini-frise, état et détail exact d'une journée à partir de créneaux du plan."""
    debut_jour = datetime.fromisoformat(jour["debut_utc"])
    fin_jour = datetime.fromisoformat(jour["fin_utc"])
    portions = []
    for index, creneau in enumerate(sorted(creneaux, key=lambda c: (c.intervalle.debut, c.intervalle.fin))):
        debut, fin = max(creneau.intervalle.debut, debut_jour), min(creneau.intervalle.fin, fin_jour)
        if debut >= fin:
            continue
        statut = statuts.get(creneau.statut_id)
        portions.append({
            # Les créneaux à créer n'ont pas encore d'identifiant : chacun reste distinct.
            "creneau_id": creneau.pk if creneau.pk is not None else f"nouveau-{index}",
            "debut": decrire_borne(debut, fuseau), "fin": decrire_borne(fin, fuseau),
            "statut": decrire_statut(statut) if statut else _statut_inconnu(creneau.statut_id),
        })
    return _resumer({**jour, "portions": portions}, fuseau)


def _resumer(jour, fuseau):
    frise = projeter_frise(jour, fuseau)
    resume = resumer_jour_mois({**jour, **frise})
    return {
        "lecture_autorisee": jour["lecture_autorisee"], "etat": resume["etat"],
        "mini_frise": resume["mini_frise"],
        # Heures civiles seules ; décalage UTC et occurrence ajoutés les jours de changement d'heure.
        "plages": [{
            "horaires": segment["precision"] if frise["zone"] else segment["horaire"],
            "statut": segment["portion"]["statut"],
            "texte": couleur_texte_evenement(segment["portion"]["statut"]["couleur"]),
        } for segment in frise["segments"]],
    }


def _libelle_jour(civil, effet, source, avant, apres, operation):
    morceaux = [f"{civil:%d/%m/%Y}", _libelle_effet(effet, operation).lower()]
    if source and operation == "copier":
        morceaux.append(f"copie du {source:%d/%m/%Y}")
    if effet == "effacement" and operation == "copier":
        morceaux.append("source vide")
    morceaux.append(f"avant : {avant['etat'].lower()}")
    morceaux.append(f"après : {apres['etat'].lower()}")
    return " · ".join(morceaux)


def projeter_apercu_collectif(auteur, droits, profil, plan, statuts, reference, fuseau, *, operation):
    """Mois concernés (grilles ISO), détail des journées, semaines et synthèse de l'opération."""
    concernes = {a.jour: a for a in plan.apercus_jours}
    mois_concernes = sorted({j.replace(day=1) for j in concernes})
    mois, details = [], {}
    for premier in mois_concernes:
        contexte = ContexteCalendrier(premier, "mois")
        calendrier = projeter_calendrier(auteur, droits, profil, contexte, reference, fuseau)
        semaines = []
        for jour in calendrier["jours"]:
            civil = date.fromisoformat(jour["date"])
            if civil.weekday() == 0:
                iso = civil.isocalendar()
                semaines.append({"numero": iso.week, "annee": iso.year, "lundi": civil, "jours": []})
            hors_mois = civil.month != premier.month
            apercu = concernes.get(civil) if not hors_mois else None
            cellule = {"date": civil, "hors_mois": hors_mois, "aujourd_hui": jour["aujourd_hui"],
                       "effet": None, "inexistante": jour.get("inexistante", False)}
            if apercu is not None and not jour.get("inexistante"):
                avant = _etat(jour, apercu.avant, statuts, fuseau)
                apres = _etat(jour, apercu.apres, statuts, fuseau)
                effet = apercu.effet
                cellule.update(effet=effet, libelle_effet=_libelle_effet(effet, operation), source=apercu.source, avant=avant, apres=apres,
                               avant_apres=(("Avant", avant), ("Après", apres)),
                               libelle=_libelle_jour(civil, effet, apercu.source, avant, apres, operation))
                details[civil] = cellule
            else:
                etat = _resumer(jour, fuseau) if not jour.get("inexistante") else {
                    "lecture_autorisee": False, "etat": "Date civile inexistante",
                    "mini_frise": {"segments": [], "zone": None, "axe_indisponible": False}, "plages": [],
                }
                cellule.update(avant=etat, apres=etat, libelle=f"{civil:%d/%m/%Y} · {etat['etat'].lower()} · non concernée")
            semaines[-1]["jours"].append(cellule)
        mois.append({"cle": f"{premier:%Y-%m}", "premier": premier, "semaines": semaines})

    semaines_iso = {}
    for civil in sorted(details):
        iso = civil.isocalendar()
        semaine = semaines_iso.setdefault((iso.year, iso.week), {
            "annee": iso.year, "numero": iso.week, "jours": [], "effets": Counter(),
        })
        semaine["jours"].append(details[civil])
        semaine["effets"][details[civil]["effet"]] += 1
    for semaine in semaines_iso.values():
        semaine["changees"] = sum(n for effet, n in semaine["effets"].items() if effet != "inchange")
        semaine["effets"] = dict(semaine["effets"])

    effets = Counter(d["effet"] for d in details.values())
    changements_heure = [c for c in details.values() if c["apres"]["mini_frise"]["zone"]]
    return {
        "operation": operation,
        "mois": mois,
        "semaines": list(semaines_iso.values()),
        "synthese": {
            "journees": len(details), "mois": len(mois),
            **{effet: effets.get(effet, 0) for effet in EFFETS},
            "changees": sum(n for effet, n in effets.items() if effet != "inchange"),
        },
        # Journées concernées par un changement d'heure : durée civile de 23 ou 25 heures.
        "changements_heure": changements_heure,
        "effacements": [c for c in details.values() if c["effet"] == "effacement"],
        # EC bis : motifs tronqués par la fin de leur période de répétition.
        "motifs_incomplets": [a for a in plan.avertissements if a.code == "motif_incomplet"],
        # EC-O02 : synthèse explicite des avertissements, toujours visible ; le détail est dépliable.
        "alertes": _alertes(effets, plan, changements_heure, operation),
    }


def _pluriel(n, singulier, pluriel):
    return f"{n} {singulier if n == 1 else pluriel}"


def _alertes(effets, plan, changements_heure, operation):
    alertes = []
    if effets.get("remplacement"):
        n = effets["remplacement"]
        # ED : seule la journée en cours garde sa partie passée.
        alertes.append(_pluriel(n, "remplacée", "remplacées") if operation == "copier"
                       else "aujourd’hui : heures passées conservées")
    if effets.get("effacement") and operation == "copier":
        # En suppression, vider les journées est l'effet demandé : ce n'est pas une réserve (ED).
        n = effets["effacement"]
        alertes.append(_pluriel(n, "vidée", "vidées"))
    # ECbis-O02 : synthèse brève, le détail reste dépliable et l'accusé obligatoire.
    if any(a.code == "decalage_jour_semaine" for a in plan.avertissements):
        alertes.append("jours de semaine décalés")
    incomplets = sum(1 for a in plan.avertissements if a.code == "motif_incomplet")
    if incomplets:
        alertes.append(_pluriel(incomplets, "motif incomplet", "motifs incomplets"))
    if changements_heure:
        alertes.append("changement d’heure")
    return alertes
