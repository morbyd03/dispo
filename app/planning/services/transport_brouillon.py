"""Contrat JSON interne du brouillon hebdomadaire."""

import json
from datetime import UTC, date, datetime, timedelta
from uuid import UUID

from .brouillon_disponibilites import MAX_INTENTIONS, Ajouter, Deplacer, Modifier, ReferenceFragment, Supprimer
from .temps_disponibilites import BorneCivile, ErreurTemporelle, Intervalle

TAILLE_INTENTIONS = 64 * 1024
MAX_PK = 2**63 - 1


class ErreurBrouillonServeur(ValueError):
    def __init__(self, code, *, index=None, jour=None):
        self.code = code
        self.index = index
        self.jour = jour
        super().__init__(code)


def identifiant(valeur):
    if type(valeur) is not int or not 1 <= valeur <= MAX_PK:
        raise ValueError
    return valeur


def uuid(valeur):
    if not isinstance(valeur, str) or len(valeur) != 36:
        raise ValueError
    identifiant_uuid = UUID(valeur)
    if str(identifiant_uuid) != valeur:
        raise ValueError
    return identifiant_uuid


def _date(valeur):
    if not isinstance(valeur, str) or len(valeur) != 10:
        raise ValueError
    jour = date.fromisoformat(valeur)
    if jour.isoformat() != valeur:
        raise ValueError
    return jour


def lire_lundi(valeur):
    try:
        lundi = _date(valeur)
        if lundi.weekday() != 0:
            raise ValueError
        # B1 peut convertir les minuits de part et d'autre de la semaine.
        lundi - timedelta(days=1)
        lundi + timedelta(days=8)
        return lundi
    except (ValueError, OverflowError) as erreur:
        raise ErreurBrouillonServeur("semaine_invalide") from erreur


def _jour(valeur, lundi):
    jour = _date(valeur)
    if not 0 <= (jour - lundi).days < 7:
        raise ErreurBrouillonServeur("jour_hors_semaine", jour=jour)
    return jour


def _instant(valeur):
    if not isinstance(valeur, str) or not 25 <= len(valeur) <= 32:
        raise ValueError
    instant = datetime.fromisoformat(valeur).astimezone(UTC) if valeur.endswith("+00:00") else None
    if instant is None or instant.isoformat() != valeur:
        raise ValueError
    return instant


def serialiser_fragment(fragment):
    return {
        "source": fragment.source if isinstance(fragment.source, int) else str(fragment.source),
        "jour": fragment.jour.isoformat(),
        "debut": fragment.intervalle.debut.isoformat(), "fin": fragment.intervalle.fin.isoformat(),
        "statut": fragment.statut_id,
    }


def _fragment(fragment, lundi):
    _champs(fragment, {"source", "jour", "debut", "fin", "statut"})
    source = fragment["source"]
    return ReferenceFragment(
        uuid(source) if isinstance(source, str) else identifiant(source),
        _jour(fragment["jour"], lundi),
        Intervalle(_instant(fragment["debut"]), _instant(fragment["fin"])),
        identifiant(fragment["statut"]),
    )


def _champs(objet, requis, facultatifs=()):
    if not isinstance(objet, dict) or not requis <= objet.keys() or objet.keys() - requis - set(facultatifs):
        raise ValueError


def _borne(valeur, jour, fuseau, *, fin=False):
    if not isinstance(valeur, list) or not 1 <= len(valeur) <= 2:
        raise ValueError
    heure = valeur[0]
    occurrence = valeur[1] if len(valeur) == 2 else None
    if not isinstance(heure, str) or len(heure) != 5:
        raise ValueError
    if len(valeur) == 2 and (type(occurrence) is not int or occurrence not in (1, 2) or heure == "24:00"):
        raise ValueError
    return BorneCivile.depuis_saisie(jour, heure, fuseau, fin=fin, occurrence=occurrence)


def _lire_intention(objet, lundi, fuseau):
    if not isinstance(objet, dict):
        raise ValueError
    operation = objet.get("type")
    requis = {"type", "id"}
    if operation == "ajouter":
        _champs(objet, requis | {"jour", "debut", "fin", "statut"})
        jour = _jour(objet["jour"], lundi)
        return Ajouter(
            uuid(objet["id"]), jour, _borne(objet["debut"], jour, fuseau),
            _borne(objet["fin"], jour, fuseau, fin=True), identifiant(objet["statut"]),
        )
    requis.add("cible")
    if operation == "deplacer":
        _champs(objet, requis | {"jour", "debut"})
        jour = _jour(objet["jour"], lundi)
        return Deplacer(uuid(objet["id"]), _fragment(objet["cible"], lundi), jour, _borne(objet["debut"], jour, fuseau))
    if operation == "supprimer":
        _champs(objet, requis, {"immediate"})
        return Supprimer(uuid(objet["id"]), _fragment(objet["cible"], lundi), _immediate(objet))
    if operation == "modifier":
        _champs(objet, requis, {"debut", "fin", "statut", "immediate"})
        cible = _fragment(objet["cible"], lundi)
        return Modifier(
            uuid(objet["id"]), cible,
            _borne(objet["debut"], cible.jour, fuseau) if "debut" in objet else None,
            _borne(objet["fin"], cible.jour, fuseau, fin=True) if "fin" in objet else None,
            identifiant(objet["statut"]) if "statut" in objet else None,
            _immediate(objet),
        )
    raise ValueError


def _immediate(objet):
    valeur = objet.get("immediate", False)
    if type(valeur) is not bool:
        raise ValueError
    return valeur


def _objet_sans_doublon(paires):
    objet = dict(paires)
    if len(objet) != len(paires):
        raise ValueError
    return objet


def _constante_invalide(valeur):
    raise ValueError


def lire_json(brut):
    return json.loads(
        brut.decode("utf-8"), object_pairs_hook=_objet_sans_doublon,
        parse_constant=_constante_invalide,
    )


def lire_intentions(representation, lundi, fuseau):
    if not isinstance(representation, (str, bytes)):
        raise ErreurBrouillonServeur("intentions_invalides")
    if len(representation) > TAILLE_INTENTIONS:
        raise ErreurBrouillonServeur("intentions_trop_volumineuses")
    try:
        brut = representation if isinstance(representation, bytes) else representation.encode("utf-8")
        if len(brut) > TAILLE_INTENTIONS:
            raise ErreurBrouillonServeur("intentions_trop_volumineuses")
        donnees = lire_json(brut)
    except ErreurBrouillonServeur:
        raise
    except (ValueError, RecursionError) as erreur:
        raise ErreurBrouillonServeur("intentions_invalides") from erreur
    if not isinstance(donnees, list):
        raise ErreurBrouillonServeur("intentions_invalides")
    if len(donnees) > MAX_INTENTIONS:
        raise ErreurBrouillonServeur("trop_d_intentions")

    intentions = []
    ids = set()
    for index, objet in enumerate(donnees):
        try:
            intention = _lire_intention(objet, lundi, fuseau)
        except (ValueError, OverflowError) as erreur:
            code = erreur.code if isinstance(erreur, (ErreurBrouillonServeur, ErreurTemporelle)) else "intention_invalide"
            raise ErreurBrouillonServeur(code, index=index, jour=getattr(erreur, "jour", None)) from erreur
        if intention.id in ids:
            raise ErreurBrouillonServeur("identifiant_intention_invalide", index=index)
        ids.add(intention.id)
        intentions.append(intention)
    return donnees, tuple(intentions)
