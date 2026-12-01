from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db.models import Count

from planning.autorisations import GROUPE_ADMINISTRATEURS, permissions_catalogue


class Command(BaseCommand):
    help = "Inventorie les groupes et permissions hors catalogue, sans identifiants de titulaires."

    def handle(self, *args, **options):
        groupes = Group.objects.exclude(name=GROUPE_ADMINISTRATEURS).filter(
            profil_habilitation__isnull=True,
        ).annotate(titulaires=Count("user", distinct=True)).order_by("name")
        for groupe in groupes:
            codes = groupe.permissions.order_by("content_type__app_label", "codename").values_list(
                "content_type__app_label", "codename",
            )
            droits = ", ".join(f"{app}.{code}" for app, code in codes)
            self.stdout.write(f"{groupe.name} ({groupe.titulaires} titulaires) · {droits or 'aucune permission'}")

        permissions = Permission.objects.exclude(pk__in=permissions_catalogue()).annotate(
            titulaires=Count("user", distinct=True),
        ).filter(titulaires__gt=0).select_related("content_type").order_by("content_type__app_label", "codename")
        for permission in permissions:
            self.stdout.write(
                f"{permission.content_type.app_label}.{permission.codename} · "
                f"{permission.titulaires} attributions individuelles hors catalogue"
            )
