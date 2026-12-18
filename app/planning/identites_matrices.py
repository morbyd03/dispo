"""Identification des lignes des matrices, sans ambiguïté entre homonymes."""
import unicodedata
from collections import Counter

from .models import ProfilAgent


def cle_nom(nom, prenom):
    """Deux noms qui ne diffèrent que par les accents, la casse ou les espaces se confondent à la lecture."""
    texte = unicodedata.normalize("NFKD", f"{nom} {prenom}".casefold())
    return " ".join("".join(c for c in texte if not unicodedata.combining(c)).replace("-", " ").split())


def homonymes():
    """Noms portés par plusieurs agents, y compris ceux que les filtres masquent."""
    noms = ProfilAgent.objects.values_list("utilisateur__last_name", "utilisateur__first_name")
    return {cle for cle, nombre in Counter(cle_nom(*nom) for nom in noms).items() if nombre > 1}


def identite_agent(profil, ambigus, *, marques=()):
    utilisateur = profil.utilisateur
    nom, prenom, matricule = utilisateur.last_name.strip(), utilisateur.first_name.strip(), utilisateur.username
    parties = [partie for partie in (nom, prenom) if partie]
    marques = [*marques, *([] if utilisateur.is_active else ["Désactivé"])]
    return {
        "parties": parties or [matricule],
        "repere": matricule if parties else "",
        # Le matricule accompagne toujours un nom incomplet ou partagé. Ailleurs, il dépend de la largeur.
        "repere_necessaire": len(parties) < 2 or cle_nom(nom, prenom) in ambigus,
        "marques": marques,
        "libelle": " · ".join([" ".join(parties)] * bool(parties) + [matricule, *marques]),
    }


def identite_profil(nom, *, marques=()):
    return {"parties": [nom], "repere": "", "marques": list(marques), "libelle": " · ".join([nom, *marques])}
