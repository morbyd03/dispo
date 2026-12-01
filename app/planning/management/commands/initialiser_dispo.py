from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.db import transaction

from planning.autorisations import GROUPE_ADMINISTRATEURS


class Command(BaseCommand):
    help = "Initialise le groupe réservé aux administrateurs de Dispo."

    @transaction.atomic
    def handle(self, *args, **options):
        Group.objects.get_or_create(name=GROUPE_ADMINISTRATEURS)
        self.stdout.write(self.style.SUCCESS("Groupe Administrateurs Dispo initialisé."))
