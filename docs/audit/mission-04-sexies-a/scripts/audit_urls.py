"""Déclencheurs locaux d'incident, exclus de l'application de référence."""
from django.urls import path

from config.urls import handler403, handler404, handler500
from config.urls import urlpatterns as production
from planning.erreurs import service_indisponible


def exception_de_controle(request):
    raise RuntimeError("Incident volontaire dans l'environnement d'audit fictif.")


def indisponibilite_de_controle(request):
    return service_indisponible()


urlpatterns = [
    path("__audit_sexies_a__/500/", exception_de_controle),
    path("__audit_sexies_a__/503/", indisponibilite_de_controle),
    *production,
]
