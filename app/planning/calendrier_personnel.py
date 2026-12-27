"""Contexte civil et projection bornée du calendrier personnel."""

from calendar import monthrange
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from . import catalogue_habilitations as cat
from .frise_civile import projeter_mini_frise
from .services.ecritures_disponibilites import lire_pour_auteur
from .services.temps_disponibilites import ErreurTemporelle, Intervalle, intervalle_jour, projeter_jours, vers_horaire_civil


VUES = {"jour": "Jour", "semaine": "Semaine", "mois": "Mois"}
JOUR = timedelta(days=1)


def ajouter_mois(jour, pas):
    annee, mois = divmod(jour.year * 12 + jour.month - 1 + pas, 12)
    return date(annee, mois + 1, min(jour.day, monthrange(annee, mois + 1)[1]))


@dataclass(frozen=True)
class ContexteCalendrier:
    ancre: date
    vue: str

    @property
    def lundi(self):
        return self.ancre - self.ancre.weekday() * JOUR

    def limites(self):
        """Première date affichée et première date exclue."""
        if self.vue == "jour":
            return self.ancre, self.ancre + JOUR
        if self.vue == "semaine":
            return self.lundi, self.lundi + 7 * JOUR
        premier = self.ancre.replace(day=1)
        suivant = ajouter_mois(premier, 1)
        return premier - premier.weekday() * JOUR, suivant + (-suivant.weekday() % 7) * JOUR

    def decaler(self, pas):
        if self.vue == "mois":
            return ajouter_mois(self.ancre, pas)
        return self.ancre + pas * (7 if self.vue == "semaine" else 1) * JOUR


def decrire_statut(statut):
    return {
        "id": statut.pk, "code": statut.code, "libelle": statut.libelle,
        "couleur": statut.couleur_affichage, "archive": not statut.actif,
        "mobilisable": statut.mobilisable, "ordre": statut.priorite,
    }


def decrire_borne(instant, fuseau):
    return {
        "utc": instant.isoformat(), "locale": instant.astimezone(fuseau).isoformat(),
        "occurrence": vers_horaire_civil(instant, fuseau).occurrence,
    }


def transitions_du_jour(fenetre, fuseau):
    """Localise le changement d'offset du jour, y compris à son ouverture."""
    precision = timedelta(microseconds=1)

    def offset(instant):
        return instant.astimezone(fuseau).utcoffset()

    def transition(instant):
        avant = instant - precision
        return {
            "instant_utc": instant.isoformat(), "avant": avant.astimezone(fuseau).isoformat(),
            "apres": instant.astimezone(fuseau).isoformat(),
            "saut_secondes": (offset(instant) - offset(avant)).total_seconds(),
        }

    debut, fin = fenetre.debut, fenetre.fin - precision
    initial = offset(debut)
    transitions = [transition(debut)] if offset(debut - precision) != initial else []
    if offset(fin) != initial:
        while fin - debut > precision:
            milieu = debut + (fin - debut) // 2
            if offset(milieu) == initial:
                debut = milieu
            else:
                fin = milieu
        transitions.append(transition(fin))
    return transitions


def resumer_jour_mois(jour):
    """État, statuts et mini-frise d'un jour projeté puis passé à ``projeter_frise``.

    Partagé par le calendrier mensuel et le calendrier de sélection du lot E.
    """
    portions = jour["portions"]
    duree = sum(
        (datetime.fromisoformat(p["fin"]["utc"]) - datetime.fromisoformat(p["debut"]["utc"]) for p in portions),
        timedelta(),
    )
    if jour.get("inexistante"):
        etat = "Date civile inexistante"
    elif not jour["lecture_autorisee"]:
        etat = "Consultation non autorisée"
    elif not portions:
        etat = "Non renseigné"
    elif duree == timedelta(seconds=jour["duree_secondes"]):
        etat = "Entièrement renseigné"
    else:
        etat = "Partiellement renseigné"
    return {
        "etat": etat,
        "statuts": {p["statut"]["id"]: p["statut"] for p in portions}.values(),
        "mini_frise": {
            "zone": jour["zone"], "axe_indisponible": jour["axe_indisponible"],
            "segments": [{
                "gauche": s["gauche"], "largeur": s["largeur"], "niveau": s["niveau"],
                "couleur": s["portion"]["statut"]["couleur"],
                "archive": s["portion"]["statut"]["archive"], "frontiere": s.get("frontiere"),
            } for s in jour["segments"]],
        },
    }


def projeter_calendrier(auteur, droits, profil, contexte, reference, fuseau):
    """Les détails restent dans la période affichée. Le bandeau de Jour reçoit une miniature."""
    debut, fin = contexte.limites()
    aujourd_hui = reference.astimezone(fuseau).date()
    autrui = profil.utilisateur_id != auteur.pk
    historique = not autrui or cat.HISTORIQUE_DISPONIBILITES in droits
    gestion = profil.utilisateur.is_active and (not autrui or cat.DISPONIBILITES_AUTRUI in droits)
    debut_bandeau, fin_bandeau = contexte.lundi, contexte.lundi + 7 * JOUR
    debut_lecture, fin_lecture = (debut_bandeau, fin_bandeau) if contexte.vue == "jour" else (debut, fin)
    jours, statuts_par_jour, fenetres = {}, {}, {}
    miniatures = {}
    for i in range((fin_lecture - debut_lecture).days):
        jour = debut_lecture + i * JOUR
        date_iso = jour.isoformat()
        lecture = ((historique or jour >= aujourd_hui)
                   and (profil.utilisateur.is_active or jour <= aujourd_hui))
        jour_donnees = jours[jour] = {
            "date": date_iso, "aujourd_hui": jour == aujourd_hui, "visible": debut <= jour < fin,
            "lecture_autorisee": lecture, "portions": [],
        }
        try:
            fenetre = fenetres[jour] = intervalle_jour(jour, fuseau)
        except ErreurTemporelle as erreur:
            if erreur.code != "date_civile_inexistante":
                raise
            jour_donnees.update(inexistante=True, duree_secondes=0, lecture_autorisee=False)
            continue
        statuts_par_jour[jour] = {}
        jour_donnees.update(
            debut_utc=fenetre.debut.isoformat(), fin_utc=fenetre.fin.isoformat(),
            duree_secondes=fenetre.duree.total_seconds(), transitions=transitions_du_jour(fenetre, fuseau),
        )

    affiches = [j for j in jours if jours[j]["visible"]]
    if fenetres:
        enveloppe = Intervalle(next(iter(fenetres.values())).debut, next(reversed(fenetres.values())).fin)
        lignes = lire_pour_auteur(
            auteur, droits, debut=enveloppe.debut, fin=enveloppe.fin,
            profil_id=profil.pk if autrui else None, reference=reference,
        )
        visibles = [fenetres[j] for j in affiches if j in fenetres]
        limite_affichage = Intervalle(visibles[0].debut, visibles[-1].fin) if visibles else None
        debut_aujourd_hui = intervalle_jour(aujourd_hui, fuseau).debut
        for ligne in lignes:
            # La lecture B2/B3 revalide également la cible. Si son statut
            # change en cours de requête, rester du côté le plus restrictif.
            active = profil.utilisateur.is_active and ligne.profil.utilisateur.is_active
            fin_ligne = ligne.fin if active else min(ligne.fin, reference)
            if (not active and not historique) or fin_ligne <= ligne.debut:
                continue
            autorisee = Intervalle(ligne.debut, fin_ligne)
            fenetre_ligne = autorisee.intersection(enveloppe)
            if fenetre_ligne is None:
                continue
            statut = decrire_statut(ligne.statut)
            originale = None
            if (limite_affichage and autorisee.intersection(limite_affichage) == autorisee
                    and (historique or ligne.debut > debut_aujourd_hui)
                    and (active or fin_ligne < reference)):
                originale = {"debut": decrire_borne(ligne.debut, fuseau), "fin": decrire_borne(ligne.fin, fuseau)}
            for jour, portion in projeter_jours(fenetre_ligne, fuseau):
                donnees = jours[jour]
                if not donnees["lecture_autorisee"] or (not active and jour > aujourd_hui):
                    continue
                statuts_par_jour[jour].setdefault(statut["id"], statut)
                if contexte.vue == "jour":
                    miniatures.setdefault(jour, []).append((portion.debut, portion.fin, statut["couleur"]))
                if donnees["visible"]:
                    donnees["portions"].append({
                        "creneau_id": ligne.pk, "agent_id": profil.pk,
                        "debut": decrire_borne(portion.debut, fuseau),
                        "fin": decrire_borne(portion.fin, fuseau), "originale": originale,
                        "statut": statut, "passee": portion.fin <= reference,
                        "en_cours": portion.debut < reference < portion.fin,
                        "modifiable": gestion and active and portion.fin > reference,
                    })

    bandeau = []
    for jour in jours:
        if debut_bandeau <= jour < fin_bandeau:
            donnees = jours[jour]
            resume = {
                "date": donnees["date"], "lecture_autorisee": donnees["lecture_autorisee"],
                "inexistante": donnees.get("inexistante", False),
                "statuts": sorted(statuts_par_jour.get(jour, {}).values(),
                                  key=lambda s: (s["ordre"] is None, s["ordre"], s["code"])),
            }
            if contexte.vue == "jour":
                resume["mini_frise"] = projeter_mini_frise(donnees, miniatures.get(jour, ()), fuseau)
            bandeau.append(resume)
    return {
        "agent_id": profil.pk, "vue": contexte.vue, "ancre": contexte.ancre.isoformat(),
        "reference_utc": reference.isoformat(), "fuseau": str(fuseau), "aujourd_hui": aujourd_hui.isoformat(),
        "jours": [jours[j] for j in affiches], "bandeau": bandeau,
    }
