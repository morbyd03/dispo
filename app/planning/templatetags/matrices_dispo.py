from django import template

from planning.preferences_matrices import DOMAINES, groupe_qualification

register = template.Library()
register.filter("groupe_qualification", groupe_qualification)


@register.filter
def groupe_droits(domaine):
    return DOMAINES.get(domaine, "profils")
