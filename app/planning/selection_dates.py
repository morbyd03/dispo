"""Calendrier de sélection de dates du lot E (copie et suppression collectives).

Lecture mensuelle bornée des mini-frises d'un seul agent. Les règles de
sélection exposées ici guident l'interface ; le calculateur et les services
d'écriture restent seuls juges lors de l'aperçu et de la confirmation.
"""

from datetime import date, timedelta

from . import catalogue_habilitations as cat
from .calendrier_personnel import ContexteCalendrier, projeter_calendrier, resumer_jour_mois
from .frise_civile import projeter_frise


USAGES = ("source", "cible", "suppression")
JOUR = timedelta(days=1)


def bornes_selection(usage, aujourd_hui, *, historique, actif):
    """Première et dernière dates sélectionnables, ``None`` pour l'absence de borne."""
    if usage == "cible":
        # Les destinations de copie commencent demain (CDC E §6).
        return aujourd_hui + JOUR, None
    if usage == "suppression":
        # Aujourd'hui reste sélectionnable : seules ses portions futures seront supprimées (CDC E §11).
        return aujourd_hui, None
    # Sources : droit de consultation historique (CDC E §5), jamais l'avenir d'un agent désactivé.
    return (None if historique else aujourd_hui), (None if actif else aujourd_hui)


def _raison(jour, debut, fin):
    if jour.get("inexistante"):
        return "inexistante"
    civil = date.fromisoformat(jour["date"])
    if (debut and civil < debut) or (fin and civil > fin):
        return "hors_bornes"
    if not jour["lecture_autorisee"]:
        return "consultation"
    return None


def projeter_mois_selection(auteur, droits, profil, mois, usage, reference, fuseau):
    """Grille ISO d'un mois (six semaines au plus), sans identifiant de créneau."""
    contexte = ContexteCalendrier(mois.replace(day=1), "mois")
    calendrier = projeter_calendrier(auteur, droits, profil, contexte, reference, fuseau)
    aujourd_hui = date.fromisoformat(calendrier["aujourd_hui"])
    autrui = profil.utilisateur_id != auteur.pk
    debut, fin = bornes_selection(
        usage, aujourd_hui,
        historique=not autrui or cat.HISTORIQUE_DISPONIBILITES in droits,
        actif=profil.utilisateur.is_active,
    )
    semaines = []
    for jour in calendrier["jours"]:
        civil = date.fromisoformat(jour["date"])
        if civil.weekday() == 0:
            iso = civil.isocalendar()
            semaines.append({"numero": iso.week, "annee": iso.year, "lundi": jour["date"], "jours": []})
        resume = resumer_jour_mois({**jour, **projeter_frise(jour, fuseau)})
        raison = _raison(jour, debut, fin)
        semaines[-1]["jours"].append({
            "date": jour["date"], "hors_mois": civil.month != contexte.ancre.month,
            "aujourd_hui": jour["aujourd_hui"], "selectionnable": raison is None, "raison": raison,
            "etat": resume["etat"],
            "statuts": [
                {"code": s["code"], "libelle": s["libelle"], "archive": s["archive"]}
                for s in sorted(resume["statuts"], key=lambda s: (s["ordre"] is None, s["ordre"], s["code"]))
            ],
            "mini_frise": {**resume["mini_frise"], "sans_axe": not jour["lecture_autorisee"]
                           or resume["mini_frise"]["axe_indisponible"]},
        })
    return {
        "mois": f"{contexte.ancre.year:04d}-{contexte.ancre.month:02d}", "usage": usage, "aujourd_hui": aujourd_hui.isoformat(),
        "bornes": {"debut": debut.isoformat() if debut else None, "fin": fin.isoformat() if fin else None},
        "semaines": semaines,
    }
