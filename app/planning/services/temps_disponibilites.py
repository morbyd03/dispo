"""Intervalles d'instants et frontières civiles, indépendants de Django."""

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo


class ErreurTemporelle(ValueError):
    def __init__(self, code, jour=None):
        self.code = code
        self.jour = jour
        super().__init__(code)


def en_utc(instant: datetime) -> datetime:
    if instant.utcoffset() is None:
        raise ErreurTemporelle("instant_sans_fuseau")
    return instant.astimezone(UTC)


@dataclass(frozen=True, order=True)
class Intervalle:
    debut: datetime
    fin: datetime

    def __post_init__(self):
        object.__setattr__(self, "debut", en_utc(self.debut))
        object.__setattr__(self, "fin", en_utc(self.fin))
        if self.fin <= self.debut:
            raise ErreurTemporelle("duree_invalide")

    @property
    def duree(self):
        return self.fin - self.debut

    def intersection(self, autre):
        debut = max(self.debut, autre.debut)
        fin = min(self.fin, autre.fin)
        return Intervalle(debut, fin) if debut < fin else None

    def sans(self, autre):
        """Portions de cet intervalle extérieures à l'autre, dans l'ordre."""
        if self.fin <= autre.debut or autre.fin <= self.debut:
            return (self,)
        return tuple(
            Intervalle(debut, fin)
            for debut, fin in ((self.debut, autre.debut), (autre.fin, self.fin))
            if debut < fin
        )


@dataclass(frozen=True)
class BorneCivile:
    horaire: datetime
    occurrence: int | None = None
    fin_journee: bool = False

    def __post_init__(self):
        if self.horaire.tzinfo is not None:
            raise ErreurTemporelle("horaire_avec_fuseau")
        if self.occurrence not in (None, 1, 2):
            raise ErreurTemporelle("occurrence_invalide")

    @classmethod
    def depuis_saisie(cls, jour: date, heure: str, fuseau: ZoneInfo, *, fin=False, occurrence=None):
        if heure == "24:00" and fin:
            intervalle_jour(jour, fuseau)
            return cls(datetime.combine(jour + timedelta(days=1), time.min), fin_journee=True)
        chiffres = heure[:2] + heure[3:]
        if len(heure) != 5 or heure[2] != ":" or not (chiffres.isascii() and chiffres.isdecimal()):
            raise ErreurTemporelle("heure_invalide", jour)
        try:
            heure_civile = datetime.strptime(heure, "%H:%M").time()
        except ValueError as erreur:
            raise ErreurTemporelle("heure_invalide", jour) from erreur
        return cls(datetime.combine(jour, heure_civile), occurrence)


@dataclass(frozen=True)
class BorneResolue:
    instant: datetime
    occurrence: int | None = None
    decalage: timedelta = timedelta(0)


def _candidats(horaire, fuseau):
    return sorted({
        horaire.replace(tzinfo=fuseau, fold=fold).astimezone(UTC) for fold in (0, 1)
    })


def _occurrences(horaire, fuseau):
    return tuple(
        instant for instant in _candidats(horaire, fuseau)
        if instant.astimezone(fuseau).replace(tzinfo=None) == horaire
    )


def vers_horaire_civil(instant: datetime, fuseau: ZoneInfo) -> BorneCivile:
    local = en_utc(instant).astimezone(fuseau)
    horaire = local.replace(tzinfo=None, fold=0)
    occurrence = local.fold + 1 if len(_occurrences(horaire, fuseau)) == 2 else None
    return BorneCivile(horaire, occurrence)


def _limite_jour(jour, fuseau):
    """Premier instant de la date, ou de la date suivante si elle est sautée."""
    minuit = datetime.combine(jour, time.min)
    occurrences = _occurrences(minuit, fuseau)
    if occurrences:
        return occurrences[0]

    # Lors d'un saut à minuit, le décalage d'un horaire et le premier
    # instant de la journée diffèrent si le saut a commencé la veille.
    avant, apres = _candidats(minuit, fuseau)
    precision = timedelta(microseconds=1)
    while apres - avant > precision:
        milieu = avant + (apres - avant) // 2
        if milieu.astimezone(fuseau).date() < jour:
            avant = milieu
        else:
            apres = milieu
    return apres


def intervalle_jour(jour: date, fuseau: ZoneInfo) -> Intervalle:
    debut = _limite_jour(jour, fuseau)
    if debut.astimezone(fuseau).date() != jour:
        raise ErreurTemporelle("date_civile_inexistante", jour)
    return Intervalle(debut, _limite_jour(jour + timedelta(days=1), fuseau))


def est_debut_de_jour(instant: datetime, fuseau: ZoneInfo) -> bool:
    instant = en_utc(instant)
    jour = instant.astimezone(fuseau).date()
    return instant == _limite_jour(jour, fuseau)


def resoudre_borne(borne: BorneCivile, fuseau: ZoneInfo) -> BorneResolue:
    horaire = borne.horaire
    if borne.fin_journee:
        # 24:00 désigne la fin du jour saisi, même si le minuit civil
        # suivant est répété ou si la date du lendemain est sautée.
        jour_saisi = horaire.date() - timedelta(days=1)
        return BorneResolue(intervalle_jour(jour_saisi, fuseau).fin)
    occurrences = _occurrences(horaire, fuseau)
    if len(occurrences) == 2:
        choix = borne.occurrence or 2
        return BorneResolue(occurrences[choix - 1], choix)
    jour = horaire.date()
    if not occurrences and _limite_jour(jour, fuseau).astimezone(fuseau).date() != jour:
        raise ErreurTemporelle("date_civile_inexistante", jour)
    if borne.occurrence is not None:
        raise ErreurTemporelle("horaire_non_ambigu", jour)
    if occurrences:
        return BorneResolue(occurrences[0])

    instant = _candidats(horaire, fuseau)[-1]
    correction = instant.astimezone(fuseau).replace(tzinfo=None) - horaire
    return BorneResolue(instant, decalage=correction)


def resoudre_saisie_stricte(borne: BorneCivile, fuseau: ZoneInfo, *, fin=False) -> datetime:
    jour = borne.horaire.date()
    if borne.horaire.second or borne.horaire.microsecond:
        raise ErreurTemporelle("precision_saisie_invalide", jour)
    if borne.fin_journee and (not fin or borne.horaire.time() != time.min or borne.occurrence is not None):
        raise ErreurTemporelle("fin_journee_invalide", jour)
    resolue = resoudre_borne(borne, fuseau)
    if resolue.decalage:
        raise ErreurTemporelle("heure_inexistante", jour)
    if resolue.occurrence and borne.occurrence is None:
        raise ErreurTemporelle("occurrence_requise", jour)
    return resolue.instant


def projeter_jours(intervalle: Intervalle, fuseau: ZoneInfo):
    """Itère sur les jours locaux réellement traversés et leurs portions UTC."""
    jour = intervalle.debut.astimezone(fuseau).date()
    debut = _limite_jour(jour, fuseau)
    while debut < intervalle.fin:
        lendemain = jour + timedelta(days=1)
        fin = _limite_jour(lendemain, fuseau)
        debut_portion = max(debut, intervalle.debut)
        fin_portion = min(fin, intervalle.fin)
        if debut_portion < fin_portion:
            yield jour, Intervalle(debut_portion, fin_portion)
        jour, debut = lendemain, fin
