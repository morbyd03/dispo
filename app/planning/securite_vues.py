import logging

from django.contrib.auth import logout
from django.contrib.auth.views import (
    LoginView,
    PasswordResetView,
    PasswordResetConfirmView,
    PasswordChangeView,
)
from django.contrib.auth.decorators import login_required
from django.db import transaction, OperationalError
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import redirect
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_POST

from .formulaires_securite import (
    ChangementMotDePasseForm, ConnexionForm, ReinitialisationMotDePasseForm,
)
from .models import SecuriteCompte
from .recuperation_compte import enregistrer_demande_recuperation
from .securite_jetons import generateur_jetons_compte
from .securite_sessions import (
    CLE_VERSION_SESSION, actualiser_utilisateur_session, configurer_duree_session,
)
from .services.journal import journaliser
from .services.securite import changement_mot_de_passe_requis, revoquer_acces_compte


logger = logging.getLogger(__name__)


def reponse_conflit_securite():
    return HttpResponse(
        "Le service est temporairement indisponible. "
        "Rechargez la page avant de recommencer.",
        status=503,
        content_type="text/plain; charset=utf-8",
        headers={
            "Cache-Control": "no-store",
            "Retry-After": "5",
        },
    )


def abandonner_session_securite(request):
    try:
        logout(request)

    except OperationalError:
        logger.error(
            "Impossible de supprimer la session apres un conflit"
        )

        request.session.clear()


class TransactionSecuriteMixin:

    @method_decorator(never_cache)
    @method_decorator(sensitive_post_parameters())
    def dispatch(self, request, *args, **kwargs):

        if request.method != "POST":
            return super().dispatch(request, *args, **kwargs)

        try:
            with transaction.atomic():
                return super().dispatch(
                    request, *args, **kwargs
                )

        except OperationalError:
            logger.error(
                "Echec transactionnel : %s",
                type(self).__name__,
            )

            abandonner_session_securite(request)

            return reponse_conflit_securite()


class ReinitialisationMotDePasseSecurisee(
    TransactionSecuriteMixin,
    PasswordResetConfirmView,
):
    token_generator = generateur_jetons_compte
    form_class = ReinitialisationMotDePasseForm

    def form_valid(self, form):
        reponse = super().form_valid(form)
        revoquer_acces_compte(form.user.pk, changement_requis=False, mot_de_passe_administre=False)
        journaliser(auteur=form.user, action="compte.recuperer_par_courriel", objet=form.user)
        return reponse


class DemandeRecuperationSecurisee(TransactionSecuriteMixin, PasswordResetView):
    def form_valid(self, form):
        enregistrer_demande_recuperation(self.request, form.cleaned_data["email"])
        return HttpResponseRedirect(self.get_success_url())


class ConnexionSecurisee(
    TransactionSecuriteMixin,
    LoginView,
):
    authentication_form = ConnexionForm

    def form_valid(self, form):
        reponse = super().form_valid(form)
        utilisateur = form.get_user()
        if form.cleaned_data["rester_connecte"]:
            configurer_duree_session(self.request, utilisateur, rester_connecte=True)
        if changement_mot_de_passe_requis(utilisateur.pk):
            return redirect("changer_mot_de_passe")
        return reponse


class ChangementMotDePasseSecurise(
    TransactionSecuriteMixin,
    PasswordChangeView,
):
    form_class = ChangementMotDePasseForm

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            changement_requis=changement_mot_de_passe_requis(self.request.user.pk), **kwargs,
        )

    def form_valid(self, form):
        reponse = super().form_valid(form)
        if SecuriteCompte.objects.filter(utilisateur=form.user).filter(
            Q(changement_mot_de_passe_requis=True) | Q(mot_de_passe_administre=True),
        ).exists():
            self.request.session[CLE_VERSION_SESSION] = revoquer_acces_compte(
                form.user.pk, changement_requis=False, mot_de_passe_administre=False,
            )
        return reponse

    def post(self, request, *args, **kwargs):
        if not actualiser_utilisateur_session(request):
            from django.contrib.auth.views import redirect_to_login

            return redirect_to_login(
                request.get_full_path()
            )

        return super().post(request, *args, **kwargs)


@never_cache
@login_required
@require_POST
def deconnecter_toutes_sessions(request):
    try:
        with transaction.atomic():
            if actualiser_utilisateur_session(request):
                revoquer_acces_compte(request.user.pk)
                journaliser(auteur=request.user, action="compte.deconnecter_sessions", objet=request.user)
                logout(request)
    except OperationalError:
        abandonner_session_securite(request)
        return reponse_conflit_securite()
    return redirect("login")
