"""Plans de disponibilité d'un agent, calculés sur un instantané en mémoire."""

from bisect import bisect_left, bisect_right
from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from .temps_disponibilites import (
    BorneCivile, ErreurTemporelle, Intervalle, en_utc, est_debut_de_jour, intervalle_jour,
    resoudre_borne, vers_horaire_civil,
)


@dataclass(frozen=True)
class Creneau:
    intervalle: Intervalle
    statut_id: int
    pk: int | None = None


@dataclass(frozen=True)
class ProblemeJour:
    jour: date
    code: str


class ErreurPlan(ValueError):
    def __init__(self, code, *, problemes=(), statuts=()):
        self.code = code
        self.problemes = tuple(problemes)
        self.statuts = tuple(statuts)
        super().__init__(code)


@dataclass(frozen=True)
class Avertissement:
    code: str
    jour: date | None = None
    borne: str | None = None
    avant: datetime | date | None = None
    apres: datetime | date | None = None
    intervalle: Intervalle | None = None


@dataclass(frozen=True)
class JourCopie:
    source: date
    destination: date
    ancre: date


def rythme_motif(sources: Iterable[date]) -> int:
    """Étendue calendaire du motif : rythme de répétition dans une période (EC bis)."""
    sources = sorted(set(sources))
    return (sources[-1] - sources[0]).days + 1


def _repetitions(sources, periode):
    """Occurrences du motif depuis le début de la période, sans jamais en dépasser la fin.

    Le dernier motif peut être incomplet ; les écarts des motifs discontinus sont conservés.
    """
    debut, fin = periode
    rythme = rythme_motif(sources)
    ancre = debut
    while ancre <= fin:
        for source in sources:
            destination = ancre + (source - sources[0])
            if destination <= fin:
                yield JourCopie(source, destination, ancre)
        ancre += timedelta(days=rythme)


def periodes_disjointes(periodes: Iterable[tuple[date, date]]) -> tuple[tuple[date, date], ...]:
    """Périodes triées ; refus explicite des bornes inversées et des chevauchements."""
    periodes = tuple(sorted(set(periodes)))
    for debut, fin in periodes:
        if debut > fin:
            raise ErreurPlan("periode_invalide")
    for (_, fin), (debut, _) in zip(periodes, periodes[1:]):
        if debut <= fin:
            raise ErreurPlan("periodes_chevauchantes")
    return periodes


def nombre_journees_cibles(sources: Iterable[date], ancres: Iterable[date], periodes=()) -> int:
    """Journées cibles d'une copie, sans construire le motif (contrôle du plafond)."""
    sources = sorted(set(sources))
    if not sources:
        return 0
    decalages = [(s - sources[0]).days for s in sources]
    rythme = decalages[-1] + 1
    total = len(sources) * len(set(ancres))
    for debut, fin in set(periodes):
        duree = (fin - debut).days + 1
        if duree > 0:
            total += duree // rythme * len(sources) + sum(1 for d in decalages if d < duree % rythme)
    return total


def motif_copie(sources: Iterable[date], ancres: Iterable[date], periodes=()) -> tuple[JourCopie, ...]:
    """Associe les jours sélectionnés sans interpréter leur contenu.

    ``periodes`` (EC bis) : couples (début, fin) dans lesquels le motif est répété au rythme
    de son étendue calendaire, sans dépasser la fin. Les ancres manuelles sont inchangées.
    """
    sources, ancres = sorted(set(sources)), sorted(set(ancres))
    periodes = periodes_disjointes(periodes)
    if not sources or not (ancres or periodes):
        raise ErreurPlan("selection_vide")
    repetitions = [jour for periode in periodes for jour in _repetitions(sources, periode)]
    # Garantie serveur : aucune journée hors de sa période.
    if any(not any(d <= j.destination <= f for d, f in periodes) for j in repetitions):
        raise ErreurPlan("hors_periode")
    correspondances = tuple(sorted(
        [*(JourCopie(source, ancre + (source - sources[0]), ancre) for ancre in ancres for source in sources),
         *repetitions],
        key=lambda jour: jour.destination,
    ))
    collisions = [
        ProblemeJour(jour, "collision_ancres")
        for jour, nombre in Counter(j.destination for j in correspondances).items()
        if nombre > 1
    ]
    if collisions:
        raise ErreurPlan("copie_invalide", problemes=collisions)
    return correspondances


def _etat(creneaux):
    return tuple((c.intervalle, c.statut_id) for c in creneaux)


@dataclass(frozen=True)
class ApercuJour:
    jour: date
    avant: tuple[Creneau, ...]
    apres: tuple[Creneau, ...]
    source: date | None = None

    @property
    def effet(self):
        if _etat(self.avant) == _etat(self.apres):
            return "inchange"
        if not self.avant:
            return "ajout"
        return "remplacement" if self.apres else "effacement"


@dataclass(frozen=True)
class Portee:
    lectures: tuple[Intervalle, ...]
    ecritures: tuple[Intervalle, ...]
    statuts: tuple[int, ...]
    origine: Creneau | None


@dataclass(frozen=True)
class PlanDisponibilites:
    avant: tuple[Creneau, ...]
    apres: tuple[Creneau, ...]
    supprimes: tuple[Creneau, ...]
    modifies: tuple[tuple[Creneau, Creneau], ...]
    crees: tuple[Creneau, ...]
    portee: Portee
    intervalles_modifies: tuple[Intervalle, ...]
    bornes_modifiees: tuple[datetime, ...]
    apercus_jours: tuple[ApercuJour, ...]
    avertissements: tuple[Avertissement, ...]

    @property
    def sans_effet(self):
        return not (self.supprimes or self.modifies or self.crees)


def _fenetres_unies(intervalles):
    """Regroupe les fenêtres de calcul, jamais les créneaux déclarés."""
    fenetres = []
    for intervalle in sorted(intervalles):
        if fenetres and intervalle.debut <= fenetres[-1].fin:
            precedent = fenetres[-1]
            fenetres[-1] = Intervalle(precedent.debut, max(precedent.fin, intervalle.fin))
        else:
            fenetres.append(intervalle)
    return tuple(fenetres)


def _soustraire(creneaux, fenetres):
    """Balaye les lignes et les fenêtres triées, avec leurs bornes exactes."""
    resultat = []
    index = 0
    for creneau in creneaux:
        debut, fin = creneau.intervalle.debut, creneau.intervalle.fin
        while index < len(fenetres) and fenetres[index].fin <= debut:
            index += 1
        if index == len(fenetres) or fenetres[index].debut >= fin:
            resultat.append(creneau)
            continue
        prochain = index
        pk = creneau.pk
        while prochain < len(fenetres) and fenetres[prochain].debut < fin:
            fenetre = fenetres[prochain]
            if debut < fenetre.debut:
                resultat.append(Creneau(Intervalle(debut, fenetre.debut), creneau.statut_id, pk))
                pk = None
            debut = max(debut, fenetre.fin)
            if debut >= fin:
                break
            prochain += 1
        if debut < fin:
            resultat.append(Creneau(Intervalle(debut, fin), creneau.statut_id, pk))
        index = prochain
    return resultat


def _transitions(creneaux):
    transitions = {}
    for creneau in creneaux:
        transitions[creneau.intervalle.fin] = None
        transitions[creneau.intervalle.debut] = creneau.statut_id
    return transitions


def _changements(avant, apres):
    transitions_avant, transitions_apres = _transitions(avant), _transitions(apres)
    bornes = sorted(transitions_avant.keys() | transitions_apres.keys())
    statut_avant = statut_apres = None
    differences = []
    for borne, suivante in zip(bornes, bornes[1:]):
        statut_avant = transitions_avant.get(borne, statut_avant)
        statut_apres = transitions_apres.get(borne, statut_apres)
        if statut_avant != statut_apres:
            differences.append(Intervalle(borne, suivante))
    nouvelles_bornes = transitions_avant.keys() ^ transitions_apres.keys()
    return _fenetres_unies(differences), tuple(sorted(nouvelles_bornes))


class CalculateurDisponibilites:
    """Snapshot trié d'un seul profil et catalogue {ID: actif} fourni par l'appelant."""

    def __init__(
        self, creneaux: Iterable[Creneau], statuts: Mapping[int, bool],
        *, fuseau: ZoneInfo, reference: datetime,
    ):
        self.fuseau = fuseau
        self.reference = en_utc(reference)
        self.statuts = dict(statuts)
        self.creneaux = tuple(sorted(creneaux, key=lambda c: c.intervalle))
        self._par_pk = {c.pk: c for c in self.creneaux}
        if None in self._par_pk or len(self._par_pk) != len(self.creneaux):
            raise ErreurPlan("identifiants_invalides")
        for creneau in self.creneaux:
            self._statut_actif(creneau.statut_id)
        if any(a.intervalle.fin > b.intervalle.debut for a, b in zip(self.creneaux, self.creneaux[1:])):
            raise ErreurPlan("snapshot_superpose")
        self._debuts = tuple(c.intervalle.debut for c in self.creneaux)
        self._fins = tuple(c.intervalle.fin for c in self.creneaux)

    def portions(self, intervalle: Intervalle) -> tuple[Creneau, ...]:
        """Projette le snapshot sur une fenêtre UTC, sans modifier les lignes."""
        debut = bisect_right(self._fins, intervalle.debut)
        fin = bisect_left(self._debuts, intervalle.fin)
        return tuple(
            replace(c, intervalle=c.intervalle.intersection(intervalle))
            for c in self.creneaux[debut:fin]
        )

    def _statut_actif(self, statut_id):
        if statut_id not in self.statuts:
            raise ErreurPlan("statut_inconnu", statuts=(statut_id,))
        return self.statuts[statut_id]

    def _verifier_statut(self, statut_id, plage, origine=None):
        if not self._statut_actif(statut_id) and (
            origine is None or statut_id != origine.statut_id
            or plage.intersection(origine.intervalle) != plage
        ):
            raise ErreurPlan("statut_archive", statuts=(statut_id,))

    def _fragment_editable(self, pk, jour):
        origine = self._par_pk.get(pk)
        if origine is None:
            raise ErreurPlan("creneau_introuvable")
        fragment = origine.intervalle.intersection(intervalle_jour(jour, self.fuseau))
        if fragment is None:
            raise ErreurPlan("fragment_introuvable")
        debut = max(fragment.debut, self.reference)
        if fragment.fin <= debut:
            raise ErreurPlan("fragment_passe")
        return replace(origine, intervalle=Intervalle(debut, fragment.fin))

    def _resoudre(self, civil, nom, avertissements):
        res = resoudre_borne(civil, self.fuseau)
        if res.decalage:
            avertissements.append(Avertissement(
                "heure_decalee", civil.horaire.date(), nom, civil.horaire,
                civil.horaire + res.decalage,
            ))
        elif res.occurrence and civil.occurrence is None:
            avertissements.append(Avertissement(
                "seconde_occurrence", civil.horaire.date(), nom, civil.horaire, res.instant,
            ))
        return res.instant

    def _plage_saisie(self, debut, fin, *, origine=None):
        avertissements = []
        if origine is None and (debut is None or fin is None):
            raise ErreurPlan("borne_manquante")
        d = origine.intervalle.debut if debut is None else self._resoudre(debut, "debut", avertissements)
        f = origine.intervalle.fin if fin is None else self._resoudre(fin, "fin", avertissements)
        if f <= self.reference:
            raise ErreurPlan("fin_ecoulee")
        plage = Intervalle(d, f)
        if debut is not None and fin is not None and plage.duree < timedelta(minutes=1):
            raise ErreurPlan("duree_saisie_inferieure_minute")
        if d < self.reference:
            avertissements.append(Avertissement("debut_ecoule", borne="debut", avant=d, apres=self.reference))
            plage = Intervalle(self.reference, f)
        return plage, avertissements

    def _avertir_recouvrement(self, plage, avertissements, *, origine=None):
        for portion in self.portions(plage):
            if origine and portion.pk == origine.pk and (
                portion.intervalle.intersection(origine.intervalle) == portion.intervalle
            ):
                continue
            avertissements.append(Avertissement("recouvrement", intervalle=portion.intervalle))

    def declarer(self, debut: BorneCivile, fin: BorneCivile, statut_id: int) -> PlanDisponibilites:
        if not self._statut_actif(statut_id):
            raise ErreurPlan("statut_archive", statuts=(statut_id,))
        plage, avertissements = self._plage_saisie(debut, fin)
        self._avertir_recouvrement(plage, avertissements)
        return self._plan((plage,), (Creneau(plage, statut_id),), avertissements=avertissements)

    def modifier(
        self, pk: int, jour: date, statut_id: int,
        *, debut: BorneCivile | None = None, fin: BorneCivile | None = None,
    ) -> PlanDisponibilites:
        """Une borne à None reprend exactement celle du fragment éditable."""
        origine = self._fragment_editable(pk, jour)
        ancienne = origine.intervalle
        plage, avertissements = self._plage_saisie(debut, fin, origine=origine)
        meme_statut = statut_id == origine.statut_id
        self._verifier_statut(statut_id, plage, origine)
        ecritures = (ancienne, plage) if meme_statut else (plage,)
        if meme_statut and plage == ancienne:
            return self._plan(ecritures, (), origine=origine, appliquer=(), avertissements=avertissements)
        self._avertir_recouvrement(plage, avertissements, origine=origine if meme_statut else None)
        ajout = Creneau(plage, statut_id, pk if meme_statut else None)
        return self._plan(ecritures, (ajout,), origine=origine, avertissements=avertissements)

    def supprimer(self, pk: int, jour: date) -> PlanDisponibilites:
        origine = self._fragment_editable(pk, jour)
        return self._plan((origine.intervalle,), (), origine=origine)

    def supprimer_jours(self, jours: Iterable[date]) -> PlanDisponibilites:
        jours = sorted(set(jours))
        if not jours:
            raise ErreurPlan("selection_vide")
        aujourd_hui = self.reference.astimezone(self.fuseau).date()
        ecritures, apercus = [], []
        for jour in jours:
            fenetre = intervalle_jour(jour, self.fuseau)
            if jour < aujourd_hui or fenetre.fin <= self.reference:
                raise ErreurPlan("jour_passe", problemes=(ProblemeJour(jour, "jour_passe"),))
            ecritures.append(Intervalle(max(fenetre.debut, self.reference), fenetre.fin))
            avant = self.portions(fenetre)
            apres = tuple(
                replace(c, intervalle=Intervalle(c.intervalle.debut, min(c.intervalle.fin, self.reference)))
                for c in avant if c.intervalle.debut < self.reference
            )
            apercus.append(ApercuJour(jour, avant, apres))
        return self._plan(ecritures, (), apercus=apercus)

    def _transposer(self, instant, jours, nom, avertissements):
        civile = vers_horaire_civil(instant, self.fuseau)
        destination = civile.horaire + (jours.destination - jours.source)
        cible = BorneCivile(destination, civile.occurrence)
        try:
            return self._resoudre(cible, nom, avertissements)
        except ErreurTemporelle as erreur:
            if erreur.code != "horaire_non_ambigu":
                raise
            return self._resoudre(BorneCivile(destination), nom, avertissements)

    def copier(
        self, sources: Iterable[date], ancres: Iterable[date], substitutions: Mapping[int, int] | None = None,
        periodes=(),
    ) -> PlanDisponibilites:
        correspondances = motif_copie(sources, ancres, periodes)
        substitutions = dict(substitutions or {})
        aujourd_hui = self.reference.astimezone(self.fuseau).date()
        fenetres = {}
        problemes = []
        for jour in sorted({j.source for j in correspondances} | {j.destination for j in correspondances}):
            try:
                fenetres[jour] = intervalle_jour(jour, self.fuseau)
            except ErreurTemporelle as erreur:
                problemes.append(ProblemeJour(jour, erreur.code))
        for j in correspondances:
            cible = fenetres.get(j.destination)
            if j.destination <= aujourd_hui:
                problemes.append(ProblemeJour(j.destination, "destination_avant_demain"))
            elif cible is not None and cible.debut < self.reference:
                problemes.append(ProblemeJour(j.destination, "destination_deja_commencee"))
        if problemes:
            raise ErreurPlan("copie_invalide", problemes=problemes)

        source = {jour: self.portions(fenetres[jour]) for jour in sorted({j.source for j in correspondances})}
        archives = {c.statut_id for portions in source.values() for c in portions if not self.statuts[c.statut_id]}
        non_remplaces = [s for s in sorted(archives) if not self.statuts.get(substitutions.get(s), False)]
        if non_remplaces:
            raise ErreurPlan("substitution_active_requise", statuts=non_remplaces)

        ecritures, appliquer, ajouts, apercus, avertissements = [], [], [], [], []
        for jours in correspondances:
            cible = fenetres[jours.destination]
            avant = self.portions(cible)
            try:
                apres = self._copier_jour(jours, source[jours.source], fenetres, substitutions, avertissements)
            except ErreurTemporelle as erreur:
                problemes.append(ProblemeJour(jours.destination, erreur.code))
                continue
            ecritures.append(cible)
            apercu = ApercuJour(jours.destination, avant, apres, jours.source)
            apercus.append(apercu)
            if apercu.effet != "inchange":
                if avant:
                    avertissements.append(Avertissement("remplacement_jour", jours.destination))
                appliquer.append(cible)
                ajouts.extend(apres)
        if problemes:
            raise ErreurPlan("copie_invalide", problemes=problemes)
        origine_motif = min(source)
        # EC bis : motif tronqué par la fin de sa période.
        par_ancre = Counter(j.ancre for j in correspondances)
        for ancre, nombre in sorted(par_ancre.items()):
            if nombre < len(source):
                derniere = max(j.destination for j in correspondances if j.ancre == ancre)
                avertissements.append(Avertissement("motif_incomplet", ancre, avant=ancre, apres=derniere))
        for ancre in sorted({j.ancre for j in correspondances}):
            if ancre.weekday() != origine_motif.weekday():
                recalage = ancre + timedelta(days=(origine_motif.weekday() - ancre.weekday()) % 7)
                avertissements.append(Avertissement("decalage_jour_semaine", ancre, avant=ancre, apres=recalage))
        return self._plan(
            ecritures, ajouts, lectures=(fenetres[j] for j in source), appliquer=appliquer,
            apercus=apercus, avertissements=avertissements,
        )

    def _copier_jour(self, jours, portions, fenetres, substitutions, avertissements):
        source = fenetres[jours.source]
        cible = fenetres[jours.destination]
        apres = []
        for creneau in portions:
            intervalle = creneau.intervalle
            if jours.source != jours.destination:
                debut = cible.debut if intervalle.debut == source.debut else self._transposer(
                    intervalle.debut, jours, "debut", avertissements,
                )
                fin = cible.fin if intervalle.fin == source.fin else self._transposer(
                    intervalle.fin, jours, "fin", avertissements,
                )
                intervalle = Intervalle(debut, fin)
                if intervalle.intersection(cible) != intervalle:
                    raise ErreurTemporelle("plage_hors_jour_cible")
            statut_id = creneau.statut_id
            if not self.statuts[statut_id]:
                statut_id = substitutions[statut_id]
            apres.append(Creneau(intervalle, statut_id))
        apres.sort(key=lambda c: c.intervalle)
        if any(a.intervalle.fin > b.intervalle.debut for a, b in zip(apres, apres[1:])):
            raise ErreurTemporelle("plages_copiees_superposees")
        return tuple(apres)

    def _plan(self, ecritures, ajouts, *, appliquer=None, lectures=(), origine=None, apercus=(), avertissements=()):
        ecritures = _fenetres_unies(ecritures)
        lectures = _fenetres_unies(lectures)
        retraits = ecritures if appliquer is None else _fenetres_unies(appliquer)
        apres = _soustraire(self.creneaux, retraits)
        occupees = {c.pk for c in apres}
        existants = {(c.intervalle, c.statut_id): c.pk for c in self.creneaux}
        for ajout in ajouts:
            identique = existants.get((ajout.intervalle, ajout.statut_id))
            pk = identique if identique is not None and identique not in occupees else ajout.pk
            if pk in occupees:
                pk = None
            apres.append(replace(ajout, pk=pk))
            occupees.add(pk)
        apres.sort(key=lambda c: c.intervalle)
        return self._finaliser_plan(
            apres, ecritures, lectures=lectures, origine=origine, apercus=apercus,
            avertissements=avertissements, statuts={c.statut_id for c in ajouts},
        )

    def _finaliser_plan(
        self, apres, ecritures, *, lectures=(), origine=None, apercus=(), avertissements=(), statuts=(),
    ):
        intervalles, bornes = _changements(self.creneaux, apres)
        # Les limites de jour sont déjà des frontières éditables, même
        # lorsque la ligne stockée traverse ce minuit.
        bornes = tuple(b for b in bornes if not est_debut_de_jour(b, self.fuseau))
        if not intervalles and not bornes:
            apres = self.creneaux
        par_pk = {c.pk: c for c in apres if c.pk is not None}
        supprimes = tuple(c for c in self.creneaux if c.pk not in par_pk)
        modifies = tuple((c, par_pk[c.pk]) for c in self.creneaux if c.pk in par_pk and c != par_pk[c.pk])
        crees = tuple(c for c in apres if c.pk is None)
        statuts = {
            c.statut_id for f in _fenetres_unies(lectures + ecritures) for c in self.portions(f)
        } | set(statuts)
        if origine:
            statuts.add(origine.statut_id)
        return PlanDisponibilites(
            self.creneaux, tuple(apres), supprimes, modifies, crees,
            Portee(lectures, ecritures, tuple(sorted(statuts)), origine),
            intervalles, bornes, tuple(apercus), tuple(avertissements),
        )
