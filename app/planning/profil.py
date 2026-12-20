from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .securite_vues import ChangementMotDePasseSecurise
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import OperationalError
from django.http import FileResponse
from django.templatetags.static import static
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from . import catalogue_habilitations as cat
from .autorisations import habilitations_requete, peut_consulter_annuaire, profils_visibles_annuaire
from .demandes_profil import CONFLIT
from .edition_fiches import edition_fiche
from .fiches_agents import afficher_fiche, chargement_fiches, rubrique_matrice, url_profil
from .formulaires_profil import PhotoPersonnelleForm, TelephonePersonnelForm
from .models import ProfilAgent
from .preferences_calendrier import JOINTURE_PREFERENCES
from .services.profil import charger_profil_personnel, chemin_photo, modifier_photo, modifier_telephone


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def mon_profil(request):
    return afficher_profil(request)


def afficher_profil(request, *, telephone=None, photo=None, compte=None, nouvelle_demande=None):
    agent = request.user
    droits = habilitations_requete(request)
    profil = None
    if not agent.is_staff and not agent.is_superuser:
        profil = chargement_fiches(
            ProfilAgent.objects.filter(utilisateur=agent).select_related(JOINTURE_PREFERENCES), droits,
        ).first()
    if nouvelle_demande is not None:
        return afficher_fiche(request, profil, personnel=True, droits=droits, rubrique="mes-demandes",
                             nouvelle_demande=nouvelle_demande)
    if compte is not None:
        return afficher_fiche(request, profil, personnel=True, droits=droits, rubrique="compte-securite", compte=compte)
    if telephone is not None or photo is not None:
        if telephone is not None and profil is not None and cat.MODIFIER in droits:
            return edition_fiche(request, profil, rubrique="identite", personnel=True, telephone=telephone)
        return afficher_fiche(request, profil, personnel=True, droits=droits, photo=photo,
                              edition_telephone=telephone is not None, telephone=telephone)
    edition = request.GET.get("edition")
    if edition == "habilitations":
        from .habilitations import edition_habilitations

        return edition_habilitations(request, profil, droits)
    if request.method == "POST" or edition in {
        "identite", "fonctions", "qualifications",
    }:
        if profil is None:
            raise PermissionDenied("Aucun profil opérationnel associé.")
        return edition_fiche(request, profil, rubrique=edition, personnel=True)
    if edition == "telephone":
        if profil is None:
            raise PermissionDenied("Aucun profil opérationnel associé.")
        if cat.MODIFIER in droits:
            return redirect(url_profil(request, rubrique="identite", edition="identite"))
        return afficher_fiche(request, profil, personnel=True, droits=droits, edition_telephone=True)
    rubrique = request.GET.get("rubrique") if request.GET.get("rubrique") in {"compte-securite", "mes-demandes", "preferences"} else rubrique_matrice(request)
    return afficher_fiche(request, profil, personnel=True, droits=droits, rubrique=rubrique)


@login_required
@never_cache
@require_POST
def telephone_personnel(request):
    charger_profil_personnel(request.user.pk)
    formulaire = TelephonePersonnelForm(request.POST)
    if formulaire.is_valid():
        try:
            modifier_telephone(request.user.pk, formulaire.cleaned_data["telephone"])
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
        except OperationalError:
            formulaire.add_error(None, CONFLIT)
        else:
            messages.success(request, "Téléphone enregistré.")
            return redirect(url_profil(request, rubrique="identite"))
    return afficher_profil(request, telephone=formulaire)


@login_required
@never_cache
@require_POST
def photo_personnelle(request):
    charger_profil_personnel(request.user.pk)
    formulaire = PhotoPersonnelleForm(request.POST, request.FILES)
    supprimer = request.POST.get("action") == "supprimer" and not request.FILES
    if supprimer or formulaire.is_valid():
        try:
            modifier_photo(request.user.pk, None if supprimer else formulaire.cleaned_data["photo"])
        except ValidationError as erreur:
            formulaire.add_error(None, erreur)
        except (OperationalError, OSError):
            formulaire.add_error(None, "La photo n’a pas pu être enregistrée. Réessayez.")
        else:
            messages.success(request, "Photo supprimée." if supprimer else "Photo enregistrée.")
            return redirect(url_profil(request, rubrique="identite"))
    return afficher_profil(request, photo=formulaire)


@login_required
@never_cache
@require_http_methods(["GET", "HEAD"])
def consulter_photo(request, pk=None):
    if pk is None:
        _, profil = charger_profil_personnel(request.user.pk)
    else:
        droits = habilitations_requete(request)
        if not peut_consulter_annuaire(request.user, droits=droits):
            raise PermissionDenied("Accès interdit.")
        profil = get_object_or_404(profils_visibles_annuaire(droits, coordonnees=True).only("photo"), pk=pk)

    chemin = chemin_photo(profil.photo)
    if chemin is not None:
        try:
            return FileResponse(chemin.open("rb"), content_type="image/jpeg")
        except OSError:
            pass
    return redirect(static("planning/avatar.svg"))


class ChangerMotDePasse(ChangementMotDePasseSecurise):
    template_name = "planning/changer_mot_de_passe.html"
    success_url = reverse_lazy("mon_profil")

    def get_success_url(self):
        return url_profil(self.request, rubrique="compte-securite")

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            retour_fiche=url_profil(self.request, rubrique="compte-securite"), **kwargs,
        )

    def render_to_response(self, context, **response_kwargs):
        if context["changement_requis"]:
            return super().render_to_response(context, **response_kwargs)
        return afficher_profil(self.request, compte={"actif": "mot-de-passe", "mot_de_passe": context["form"]})

    def form_valid(self, form):
        reponse = super().form_valid(form)

        messages.success(
            self.request,
            "Votre mot de passe a été modifié avec succès."
        )

        return reponse
