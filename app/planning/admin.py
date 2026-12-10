from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import GroupAdmin, UserAdmin
from django.contrib.auth.models import Group
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from django.contrib.admin.utils import unquote
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import models, transaction
from django.shortcuts import redirect
from django.views.decorators.debug import sensitive_variables
from .autorisations import GROUPE_ADMINISTRATEURS, permissions_catalogue
from .identites import comptes_par_email, identifiants_par_email, verifier_identifiant_numerique_unique

from .models import (
    Grade,
    FonctionAgent,
    ProfilAgent,
    StatutDisponibilite,
    CategorieQualification,
    Competence,
    CompetenceAgent,
    JournalAction,
)
from .services.journal import journaliser
from .services.securite import revoquer_acces_compte


class AdministrationLectureSeule(admin.ModelAdmin):

    actions = None

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(StatutDisponibilite)
class StatutDisponibiliteAdmin(AdministrationLectureSeule):
    list_display = ("code", "libelle", "couleur", "priorite", "mobilisable", "actif")
    fields = ("code", "libelle", "description", "couleur", "priorite", "mobilisable", "actif")
    readonly_fields = fields


@admin.register(Grade)
class GradeAdmin(AdministrationLectureSeule):
    list_display = ("code", "nom", "ordre", "active")
    list_filter = ("active",)
    search_fields = ("code", "nom")

    def get_readonly_fields(self, request, obj=None):
        return ("code",) if obj else ()


@admin.register(FonctionAgent)
class FonctionAgentAdmin(AdministrationLectureSeule):
    list_display = ("nom", "active")
    list_filter = ("active",)
    search_fields = ("nom",)


@admin.register(ProfilAgent)
class ProfilAgentAdmin(AdministrationLectureSeule):
    list_display = ("utilisateur", "grade", "telephone")
    list_filter = ("grade", "fonctions")
    search_fields = (
        "utilisateur__username",
        "utilisateur__first_name",
        "utilisateur__last_name",
    )
    list_select_related = ("utilisateur", "grade")
    autocomplete_fields = ("utilisateur", "grade")
    filter_horizontal = ("fonctions",)


@admin.register(Competence)
class CompetenceAdmin(AdministrationLectureSeule):
    list_display = ("code", "nom", "libelle_categorie", "active")
    list_filter = ("categorie", "active")
    list_select_related = ("categorie",)
    search_fields = ("code", "nom", "description", "categorie__nom")

    @admin.display(description="Catégorie", ordering="categorie__nom")
    def libelle_categorie(self, competence):
        return competence.libelle_categorie

    def get_readonly_fields(self, request, obj=None):
        return ("code",) if obj else ()


@admin.register(CategorieQualification)
class CategorieQualificationAdmin(AdministrationLectureSeule):
    list_display = ("ordre", "nom", "active")
    list_filter = ("active",)
    search_fields = ("nom", "description")


@admin.register(CompetenceAgent)
class CompetenceAgentAdmin(AdministrationLectureSeule):
    list_display = (
        "profil",
        "competence",
        "date_validation",
        "date_expiration",
        "valide_par",
    )
    list_filter = ("competence", "date_expiration")
    search_fields = (
        "profil__utilisateur__username",
        "profil__utilisateur__first_name",
        "profil__utilisateur__last_name",
    )
    autocomplete_fields = ("profil", "competence")
    readonly_fields = ("valide_par",)


@admin.register(JournalAction)
class JournalActionAdmin(AdministrationLectureSeule):
    def has_view_permission(self, request, obj=None):
        return request.user.is_active and request.user.is_staff and request.user.is_superuser

    def changelist_view(self, request, extra_context=None):
        if request.method not in {"GET", "HEAD"} or not self.has_view_permission(request):
            raise PermissionDenied
        return redirect("journal_actions")

    def change_view(self, request, object_id, form_url="", extra_context=None):
        return self.changelist_view(request)



class IdentiteTechniqueMixin:
    def clean(self):
        donnees = super().clean()
        username = donnees.get("username", "")
        email = donnees.get("email", "")
        if username and "username" in self.changed_data:
            try:
                verifier_identifiant_numerique_unique(username, self.instance.pk)
            except ValidationError as erreur:
                self.add_error("username", erreur)
            else:
                if comptes_par_email(username).exclude(pk=self.instance.pk).exists():
                    self.add_error("username", "Cet identifiant correspond déjà à l’adresse d’un autre compte.")
        if email and "email" in self.changed_data:
            if (identifiants_par_email(email).exclude(pk=self.instance.pk).exists()
                or comptes_par_email(email).exclude(pk=self.instance.pk).exists()):
                self.add_error("email", "Cette adresse correspond déjà à un autre compte.")
        return donnees


def groupes_reserves():
    return Group.objects.filter(
        models.Q(name=GROUPE_ADMINISTRATEURS) | models.Q(profil_habilitation__isnull=False)
    )


class GroupeTechniqueAdmin(GroupAdmin):
    actions = None

    def has_change_permission(self, request, obj=None):
        return super().has_change_permission(request, obj) and (
            obj is None or not groupes_reserves().filter(pk=obj.pk).exists()
        )

    def has_delete_permission(self, request, obj=None):
        return self.has_change_permission(request, obj)

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.name == "permissions":
            kwargs["queryset"] = db_field.remote_field.model.objects.exclude(pk__in=permissions_catalogue())
        return super().formfield_for_manytomany(db_field, request, **kwargs)


admin.site.unregister(Group)
admin.site.register(Group, GroupeTechniqueAdmin)


class CreationUtilisateurTechniqueForm(IdentiteTechniqueMixin, AdminUserCreationForm):
    pass


class ModificationUtilisateurTechniqueForm(IdentiteTechniqueMixin, UserChangeForm):
    pass


class UtilisateurTechniqueAdmin(UserAdmin):

    actions = None
    form = ModificationUtilisateurTechniqueForm
    add_form = CreationUtilisateurTechniqueForm

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        champs = {
            "username", "email", "is_active", "is_staff", "is_superuser", "groups", "user_permissions",
        }.intersection(form.changed_data)
        if not change and form.instance.has_usable_password():
            revoquer_acces_compte(form.instance.pk, changement_requis=True, mot_de_passe_administre=True)
            journaliser(
                auteur=request.user, action="compte.modifier_securite_technique", objet=form.instance,
                details={"champs": ["password"], "changement_requis": True},
            )
        if change and champs:
            revoquer_acces_compte(form.instance.pk)
            journaliser(
                auteur=request.user, action="compte.modifier_securite_technique",
                objet=form.instance, details={"champs": sorted(champs)},
            )

    def has_delete_permission(self, request, obj=None):
        return False

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        if db_field.name == "groups":
            kwargs["queryset"] = Group.objects.exclude(pk__in=groupes_reserves())
        elif db_field.name == "user_permissions":
            kwargs["queryset"] = db_field.remote_field.model.objects.exclude(pk__in=permissions_catalogue())
        return super().formfield_for_manytomany(db_field, request, **kwargs)

    def has_change_permission(self, request, obj=None):
        if obj is not None:
            if obj.groups.filter(pk__in=groupes_reserves()).exists():
                return False
            if ProfilAgent.objects.filter(
                utilisateur_id=obj.pk
            ).exists():
                return False

        return super().has_change_permission(request, obj)

    @sensitive_variables("ancien")
    def user_change_password(self, request, id, form_url=""):
        identifiant = unquote(id)
        if ProfilAgent.objects.filter(
            utilisateur_id=identifiant
        ).exists():
            raise PermissionDenied(
                "Les mots de passe des agents doivent etre "
                "geres par les procedures dediees."
            )

        if request.method != "POST" or str(request.user.pk) == identifiant:
            return super().user_change_password(request, id, form_url)
        with transaction.atomic():
            cible = self.get_object(request, identifiant)
            ancien = cible.password if cible else None
            reponse = super().user_change_password(request, id, form_url)
            if cible is not None:
                cible.refresh_from_db(fields=["password"])
                if cible.password != ancien:
                    provisoire = cible.has_usable_password()
                    revoquer_acces_compte(
                        cible.pk, changement_requis=True if provisoire else None,
                        mot_de_passe_administre=True if provisoire else None,
                    )
                    journaliser(
                        auteur=request.user, action="compte.modifier_securite_technique", objet=cible,
                        details={
                            "champs": ["password"], "sessions_revoquees": True,
                            "reconnexion_requise": provisoire, "changement_requis": provisoire,
                        },
                    )
            return reponse


admin.site.unregister(get_user_model())

admin.site.register(
    get_user_model(),
    UtilisateurTechniqueAdmin,
)
