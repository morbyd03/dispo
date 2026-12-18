from django import template

from planning.preferences_matrices import DOMAINES, groupe_qualification

# Libellés des cellules étroites, d'après la galerie C6.2-F.
LIBELLES_COURTS = {
    "Non attribuée": "Abs.", "Attribuée": "Attr.", "Attribuée (archivée)": "Arch.",
    "Expire bientôt": "Bientôt", "Validité future": "Future", "Archivée": "Arch.",
    "Attribué": "Attr.", "Droit direct": "Direct", "Absent": "Abs.", "Sans droit direct": "Sans dir.",
}

register = template.Library()
register.filter("groupe_qualification", groupe_qualification)


@register.filter
def libelle_court(libelle):
    return LIBELLES_COURTS.get(libelle, libelle)


@register.filter
def groupe_droits(domaine):
    return DOMAINES.get(domaine, "profils")
