from django.apps import AppConfig


class PlanningConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'planning'

    def ready(self):
        from . import controle_import  # noqa: F401 — enregistre le contrôle Django
        from .services import profil  # noqa: F401 — relie le nettoyage au profil
