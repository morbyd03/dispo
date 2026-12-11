"""Rejeu en mémoire des intentions sur la semaine civile d'un agent."""

from bisect import bisect_left, bisect_right
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import date, timedelta
from itertools import islice
from uuid import UUID

from .disponibilites import (
    ApercuJour, CalculateurDisponibilites, Creneau, ErreurPlan, PlanDisponibilites, _fenetres_unies,
)
from .temps_disponibilites import (
    BorneCivile, ErreurTemporelle, Intervalle, intervalle_jour, resoudre_saisie_stricte,
)

MAX_INTENTIONS = 128
MAX_LIGNES = 2048


@dataclass(frozen=True)
class ReferenceFragment:
    """Le PK ou l'UUID désigne la source, les autres champs le fragment observé."""

    source: int | UUID
    jour: date
    intervalle: Intervalle
    statut_id: int


@dataclass(frozen=True)
class Ajouter:
    id: UUID
    jour: date
    debut: BorneCivile
    fin: BorneCivile
    statut_id: int


@dataclass(frozen=True)
class Modifier:
    id: UUID
    cible: ReferenceFragment
    debut: BorneCivile | None = None
    fin: BorneCivile | None = None
    statut_id: int | None = None


@dataclass(frozen=True)
class Deplacer:
    id: UUID
    cible: ReferenceFragment
    jour: date
    debut: BorneCivile


@dataclass(frozen=True)
class Supprimer:
    id: UUID
    cible: ReferenceFragment


Intention = Ajouter | Modifier | Deplacer | Supprimer


class ErreurBrouillon(ErreurPlan):
    def __init__(self, code, *, intention=None, index=None, jour=None, cible=None, statuts=()):
        super().__init__(code, statuts=statuts)
        self.intention = intention
        self.index = index
        self.jour = jour
        self.cible = cible


@dataclass(frozen=True)
class ProjectionJour:
    jour: date
    intervalle: Intervalle | None
    fragments: tuple[ReferenceFragment, ...]


@dataclass(frozen=True)
class CompositionBrouillon:
    jours: tuple[ProjectionJour, ...]
    jours_modifies: tuple[date, ...]
    plan: PlanDisponibilites


@dataclass(frozen=True)
class _Portion:
    intervalle: Intervalle
    statut_id: int | None
    source: int | UUID
    pk: int | None = None
    reversible: bool = False

    def reference(self, jour):
        return ReferenceFragment(self.source, jour, self.intervalle, self.statut_id)

    def creneau(self, pk=None):
        return Creneau(self.intervalle, self.statut_id, pk)


def _portions(creneaux):
    return tuple(_Portion(c.intervalle, c.statut_id, c.pk, c.pk) for c in creneaux)


def _soustraire(portion, intervalle):
    return (portion if i is portion.intervalle else replace(portion, intervalle=i)
            for i in portion.intervalle.sans(intervalle))


def _projection(avant, couches):
    resultat = avant
    for couche in couches:
        plage = couche.intervalle
        debut = bisect_right(resultat, plage.debut, key=lambda p: p.intervalle.fin)
        fin = bisect_left(resultat, plage.fin, lo=debut, key=lambda p: p.intervalle.debut)
        fragments = [f for p in resultat[debut:fin] for f in _soustraire(p, plage)]
        if couche.statut_id is not None:
            fragments.append(couche)
        resultat = resultat[:debut] + tuple(sorted(fragments, key=lambda p: p.intervalle)) + resultat[fin:]
    return resultat


class _Rejeu:
    def __init__(self, calculateur, lundi):
        self.calculateur = calculateur
        self.fenetres = {}
        for decalage in range(7):
            jour = lundi + timedelta(days=decalage)
            try:
                self.fenetres[jour] = intervalle_jour(jour, calculateur.fuseau)
            except ErreurTemporelle as erreur:
                if erreur.code != "date_civile_inexistante":
                    raise
                self.fenetres[jour] = None
        self.avant = {
            jour: _portions(calculateur.portions(fenetre)) if fenetre else ()
            for jour, fenetre in self.fenetres.items()
        }
        self.apres = self.avant.copy()
        self.couches = {jour: [] for jour in self.fenetres}
        self.statuts = set()

    def fenetre(self, jour):
        if jour not in self.fenetres:
            raise ErreurBrouillon("jour_hors_semaine", jour=jour)
        fenetre = self.fenetres[jour]
        if fenetre is None:
            raise ErreurBrouillon("date_civile_inexistante", jour=jour)
        return fenetre

    def borne(self, civile, *, fin=False):
        return resoudre_saisie_stricte(civile, self.calculateur.fuseau, fin=fin)

    def origine(self, cible):
        self.fenetre(cible.jour)
        for portion in self.apres[cible.jour]:
            if portion.reference(cible.jour) == cible:
                debut = max(portion.intervalle.debut, self.calculateur.reference)
                if debut >= portion.intervalle.fin:
                    raise ErreurPlan("fragment_passe")
                self.statuts.add(portion.statut_id)
                return replace(portion, intervalle=Intervalle(debut, portion.intervalle.fin))
        raise ErreurPlan("reference_fragment_invalide")

    def plage(self, jour, debut, fin, *, deux_bornes=False):
        fenetre = self.fenetre(jour)
        plage = Intervalle(debut, fin)
        if plage.intersection(fenetre) != plage:
            raise ErreurPlan("plage_hors_jour_cible")
        if plage.debut < self.calculateur.reference:
            raise ErreurPlan("debut_ecoule")
        if deux_bornes and plage.duree < timedelta(minutes=1):
            raise ErreurPlan("duree_saisie_inferieure_minute")
        return plage

    def poser(self, jour, portion):
        self.couches[jour].append(portion)

    def retirer(self, jour, origine, identifiant):
        if origine.reversible:
            # Seule la couche visée est retirée. Les couches situées en dessous
            # réapparaissent aux bornes exactes, avec leur identité d'origine.
            self.couches[jour] = [
                p for couche in self.couches[jour]
                for p in (_soustraire(couche, origine.intervalle) if couche.source == origine.source else (couche,))
            ]
        else:
            self.poser(jour, _Portion(origine.intervalle, None, identifiant))

    def appliquer(self, intention):
        if isinstance(intention, Ajouter):
            jour = intention.jour
            plage = self.plage(jour, self.borne(intention.debut), self.borne(intention.fin, fin=True), deux_bornes=True)
            self.calculateur._verifier_statut(intention.statut_id, plage)
            self.statuts.add(intention.statut_id)
            self.poser(jour, _Portion(plage, intention.statut_id, intention.id, reversible=True))
            self.actualiser(jour)
            return

        cible = intention.cible
        origine = self.origine(cible)
        if isinstance(intention, Supprimer):
            self.retirer(cible.jour, origine, intention.id)
            self.actualiser(cible.jour)
            return

        ancien = origine.intervalle
        if isinstance(intention, Deplacer):
            jour = intention.jour
            debut = self.borne(intention.debut)
            plage = self.plage(jour, debut, debut + ancien.duree)
            statut = origine.statut_id
        else:
            jour = cible.jour
            debut = ancien.debut if intention.debut is None else self.borne(intention.debut)
            fin = ancien.fin if intention.fin is None else self.borne(intention.fin, fin=True)
            plage = self.plage(jour, debut, fin, deux_bornes=intention.debut is not None and intention.fin is not None)
            statut = origine.statut_id if intention.statut_id is None else intention.statut_id

        self.calculateur._verifier_statut(statut, plage, origine.creneau())
        self.statuts.add(statut)
        meme_statut = statut == origine.statut_id
        if meme_statut and plage == ancien:
            return

        if origine.reversible or meme_statut:
            self.retirer(cible.jour, origine, intention.id)
        self.poser(jour, _Portion(
            plage, statut, intention.id, origine.pk if meme_statut else None,
            reversible=origine.reversible or not meme_statut,
        ))
        self.actualiser(cible.jour)
        if jour != cible.jour:
            self.actualiser(jour)

    def actualiser(self, jour):
        self.apres[jour] = _projection(self.avant[jour], self.couches[jour])

    def resultat(self):
        jours, apercus, portions = [], [], []
        for jour, fenetre in self.fenetres.items():
            avant, apres = self.avant[jour], self.apres[jour]
            jours.append(ProjectionJour(jour, fenetre, tuple(p.reference(jour) for p in apres)))
            apercus.append(ApercuJour(
                jour, tuple(p.creneau(p.pk) for p in avant), tuple(p.creneau() for p in apres),
            ))
            # Un fragment quotidien revenu au même état reprend sa provenance
            # enregistrée, même si d'autres fragments de la journée ont changé.
            existants = {(p.intervalle, p.statut_id): p for p in avant}
            portions.extend(existants.get((p.intervalle, p.statut_id), p) for p in apres)

        fenetres = [f for f in self.fenetres.values() if f is not None]
        semaine = Intervalle(fenetres[0].debut, fenetres[-1].fin)
        for portion in _portions(self.calculateur.creneaux):
            portions.extend(_soustraire(portion, semaine))

        modifies = tuple(a.jour for a in apercus if a.effet != "inchange")
        plan = self.calculateur._finaliser_plan(
            _attribuer_pk(_reunir_portions(portions), self.calculateur.creneaux),
            _fenetres_unies(self.fenetres[j] for j in modifies),
            apercus=apercus, statuts=self.statuts,
        )
        return CompositionBrouillon(tuple(jours), modifies, plan)


def _reunir_portions(portions):
    """Réassemble les découpes de projection d'une même ligne source."""
    resultat = []
    for portion in sorted(portions, key=lambda p: p.intervalle):
        if resultat and resultat[-1].intervalle.fin == portion.intervalle.debut:
            precedente = resultat[-1]
            if replace(precedente, intervalle=portion.intervalle) == portion:
                resultat[-1] = replace(
                    precedente, intervalle=Intervalle(precedente.intervalle.debut, portion.intervalle.fin),
                )
                continue
        resultat.append(portion)
    return resultat


def _attribuer_pk(portions, originaux):
    """Réserve les lignes identiques, puis les survivances, puis les déplacements."""
    existants = {(c.intervalle, c.statut_id): c.pk for c in originaux}
    pks = [existants.get((p.intervalle, p.statut_id)) for p in portions]
    pris = set(pks)
    for indices in (
        (i for i, p in enumerate(portions) if isinstance(p.source, int)),
        range(len(portions)),
    ):
        for i in indices:
            if pks[i] is None and portions[i].pk not in pris and portions[i].pk is not None:
                pks[i] = portions[i].pk
                pris.add(pks[i])
    return tuple(p.creneau(pk) for p, pk in zip(portions, pks, strict=True))


def composer_brouillon(
    calculateur: CalculateurDisponibilites, lundi: date, intentions: Iterable[Intention],
) -> CompositionBrouillon:
    """Rejoue un lot ordonné. Au premier refus, aucun plan partiel n'est livré."""
    if lundi.weekday() != 0:
        raise ErreurBrouillon("lundi_iso_requis", jour=lundi)
    if len(calculateur.creneaux) > MAX_LIGNES:
        raise ErreurBrouillon("instantane_trop_volumineux")
    intentions = tuple(islice(intentions, MAX_INTENTIONS + 1))
    if len(intentions) > MAX_INTENTIONS:
        raise ErreurBrouillon("trop_d_intentions")
    try:
        rejeu = _Rejeu(calculateur, lundi)
    except (ErreurTemporelle, OverflowError) as erreur:
        raise ErreurBrouillon(getattr(erreur, "code", "date_hors_limites"), jour=lundi) from erreur

    identifiants = set()
    for index, intention in enumerate(intentions):
        if not isinstance(intention, (Ajouter, Modifier, Deplacer, Supprimer)):
            raise ErreurBrouillon("intention_inconnue", index=index)
        cible = None if isinstance(intention, Ajouter) else intention.cible
        jour = intention.jour if isinstance(intention, (Ajouter, Deplacer)) else getattr(cible, "jour", None)
        try:
            if not isinstance(intention.id, UUID) or intention.id in identifiants:
                raise ErreurPlan("identifiant_intention_invalide")
            if not isinstance(intention, Ajouter) and not isinstance(cible, ReferenceFragment):
                raise ErreurPlan("reference_fragment_invalide")
            identifiants.add(intention.id)
            rejeu.appliquer(intention)
        except (ErreurPlan, ErreurTemporelle, OverflowError) as erreur:
            raise ErreurBrouillon(
                getattr(erreur, "code", "date_hors_limites"),
                intention=intention.id, index=index,
                jour=getattr(erreur, "jour", None) or jour, cible=cible,
                statuts=getattr(erreur, "statuts", ()),
            ) from erreur
    return rejeu.resultat()
