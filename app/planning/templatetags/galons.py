from django import template
from django.templatetags.static import static

from ..galons import GALONS

register = template.Library()


@register.simple_tag
def url_galon(nom):
    return static(f"planning/galons/{nom}") if isinstance(nom, str) and nom in GALONS else ""
