"""Identité de l'instance (G13 b) : forme du logo du centre."""


def forme_logo(chemin):
    """Renvoie « horizontal » au-delà de 3:2, sinon « carre ».

    Seul l'en-tête de l'image est lu. Une image illisible est affichée comme
    un logo carré, sans empêcher le démarrage ; ses proportions restent
    préservées à l'affichage (object-fit: contain).
    """
    try:
        from PIL import Image

        with Image.open(chemin) as image:
            return "horizontal" if image.width > image.height * 1.5 else "carre"
    except Exception:
        return "carre"


def objet_courriel(marque, centre):
    """Objet des courriels (D1) : « diSPo · Centre », ou « diSPo » sans centre."""
    return " · ".join(filter(None, (marque, centre)))
