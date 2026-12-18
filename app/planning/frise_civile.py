"""Projection graphique des portions autorisées de C1 sur un axe civil."""

from datetime import date, datetime, time, timedelta


SECONDES_JOUR = 24 * 3600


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


def _position(secondes):
    # Séparateur décimal stable pour les propriétés CSS, même en français.
    return f"{100 * secondes / SECONDES_JOUR:.12f}%"


def _rectangle(debut, fin):
    return {"gauche": _position(debut), "largeur": _position(fin - debut)}


def _heure(secondes):
    minutes = int(secondes) // 60
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _offset(instant):
    secondes = int(instant.utcoffset().total_seconds())
    heures, reste = divmod(abs(secondes), 3600)
    signe = "+" if secondes >= 0 else "−"
    precision = f":{reste % 60:02d}" if reste % 60 else ""
    return f"UTC{signe}{heures:02d}:{reste // 60:02d}{precision}"


def _decrire_borne(borne, minuit, *, fin=False, precis=False):
    local = datetime.fromisoformat(borne["locale"])
    heure = ("24:00" if fin and local.replace(tzinfo=None) == minuit + timedelta(days=1)
             else local.strftime("%H:%M"))
    if precis and (local.second or local.microsecond):
        heure += f":{local.second:02d}"
        if local.microsecond:
            heure += f".{local.microsecond:06d}"
    occurrence = borne["occurrence"]
    return f"{heure} ({occurrence}ᵉ occurrence, {_offset(local)})" if occurrence else f"{heure} ({_offset(local)})"


def _bandes(jour, minuit, fuseau):
    """Intervalles UTC de projection et anomalie civile éventuelle.

    Chaque bande a un offset constant. On sépare aussi les deux occurrences
    sur tout leur intervalle, y compris si aucun créneau n'est déclaré.
    """
    debut, fin = (datetime.fromisoformat(jour[cle]) for cle in ("debut_utc", "fin_utc"))
    transitions = jour["transitions"]
    if len(transitions) > 1:
        return [], None
    limites = {debut, fin}
    zone = None
    repetition = None
    if transitions:
        transition = transitions[0]
        instant = datetime.fromisoformat(transition["instant_utc"])
        saut = transition["saut_secondes"]
        apres = (datetime.fromisoformat(transition["apres"]).replace(tzinfo=None) - minuit).total_seconds()
        if saut > 0 and 0 <= apres <= SECONDES_JOUR:
            gauche, droite = max(0, apres - saut), apres
            if gauche < droite:
                zone = {**_rectangle(gauche, droite), "type": "saut",
                        "libelle": f"{_heure(gauche)}–{_heure(droite)} · Heure inexistante"}
            limites.add(instant)
        elif saut < 0 and 0 <= apres < apres - saut <= SECONDES_JOUR:
            ecart = timedelta(seconds=-saut)
            repetition = (instant - ecart, instant, instant + ecart)
            if repetition[0] < debut or repetition[-1] > fin:
                return [], None
            limites.update(repetition)
            zone = {**_rectangle(apres, apres - saut), "type": "repetition",
                    "libelle": f"{_heure(apres)}–{_heure(apres - saut)} · Heure répétée"}
        else:
            return [], None

    bornes = sorted(limites)
    bandes = []
    for borne, suivante in zip(bornes, bornes[1:]):
        locale = borne.astimezone(fuseau)
        gauche = (locale.replace(tzinfo=None) - minuit).total_seconds()
        droite = gauche + (suivante - borne).total_seconds()
        niveau = None
        if repetition and repetition[0] <= borne < repetition[2]:
            niveau = 1 if borne < repetition[1] else 2
        if not (0 <= gauche < droite <= SECONDES_JOUR):
            return [], None
        bandes.append((borne, suivante, gauche, niveau, _offset(locale)))

    # Une transition au minuit de fin peut appartenir au jour civil suivant.
    # Refuser une frise partielle que le contrat ne permet pas de décrire.
    if bandes[0][2] and not zone:
        return [], None
    dernier = bandes[-1]
    if dernier[2] + (dernier[1] - dernier[0]).total_seconds() != SECONDES_JOUR:
        return [], None
    return bandes, zone


def _intersections(debut, fin, bandes):
    for borne, suivante, gauche, niveau, offset in bandes:
        premier, dernier = max(debut, borne), min(fin, suivante)
        if premier < dernier:
            position = gauche + (premier - borne).total_seconds()
            yield premier, dernier, position, position + (dernier - premier).total_seconds(), niveau, offset


def projeter_mini_frise(jour, portions, fuseau):
    """Géométrie et couleurs seules, sans identifiant ni borne nominative."""
    if not jour["lecture_autorisee"]:
        return {"segments": [], "zone": None, "axe_indisponible": False}
    minuit = datetime.combine(date.fromisoformat(jour["date"]), time.min)
    bandes, zone = _bandes(jour, minuit, fuseau)
    return {
        "segments": [
            {**_rectangle(position, droite), "couleur": couleur, "niveau": niveau}
            for debut, fin, couleur in portions
            for _, _, position, droite, niveau, _ in _intersections(debut, fin, bandes)
        ],
        "zone": zone, "axe_indisponible": not bandes,
    }


def projeter_frise(jour, fuseau, *, reference=None):
    """Positions civiles, niveaux et détails issus des seules portions C1."""
    civil = date.fromisoformat(jour["date"])
    if jour.get("inexistante") or not jour["lecture_autorisee"]:
        return {"date": civil, "segments": [], "details": [], "zone": None, "axe_indisponible": False}
    minuit = datetime.combine(civil, time.min)
    bandes, zone = _bandes(jour, minuit, fuseau)
    maintenant = next((
        {"position": _position(gauche + (reference - debut).total_seconds()), "occurrence": niveau}
        for debut, fin, gauche, niveau, _ in bandes
        if reference is not None and debut <= reference < fin
    ), None)
    segments, details = [], []
    for portion in jour["portions"]:
        debut, fin = (datetime.fromisoformat(portion[cle]["utc"]) for cle in ("debut", "fin"))
        precis = jour.get("bornes_precises", False)
        detail = (f'{_decrire_borne(portion["debut"], minuit, precis=precis)} → '
                  f'{_decrire_borne(portion["fin"], minuit, fin=True, precis=precis)}')
        details.append({"portion": portion, "horaires": detail})
        for premier, dernier, position, droite, niveau, offset in _intersections(debut, fin, bandes):
            horaire = f"{_heure(position)}–{_heure(droite)}"
            precision = f"{horaire} ({niveau}ᵉ occurrence, {offset})" if niveau else f"{horaire} ({offset})"
            segments.append({
                **_rectangle(position, droite), "portion": portion, "niveau": niveau,
                "horaire": horaire, "detail": detail, "precision": precision,
                "debut_utc": premier.isoformat(), "fin_utc": dernier.isoformat(),
            })
    for precedent, suivant in zip(segments, segments[1:]):
        suivant["frontiere"] = (precedent["fin_utc"] == suivant["debut_utc"]
                                and precedent["niveau"] == suivant["niveau"]
                                and precedent["portion"]["creneau_id"] != suivant["portion"]["creneau_id"])
    return {
        "date": civil, "segments": segments, "details": details, "zone": zone,
        "axe_indisponible": not bandes, "maintenant": maintenant,
    }
