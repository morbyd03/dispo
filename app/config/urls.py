"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect
from django.templatetags.static import static
from planning.securite_vues import (
    ConnexionSecurisee,
    DemandeRecuperationSecurisee,
    ReinitialisationMotDePasseSecurisee,
)

urlpatterns = [

    # Réinitialisation des mots de passe
    path(
        "mot-de-passe-oublie/",
        DemandeRecuperationSecurisee.as_view(
            template_name="registration/password_reset_form.html",
        ),
        name="password_reset",
    ),
    path(
        "mot-de-passe-oublie/email-envoye/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="registration/password_reset_done.html",
        ),
        name="password_reset_done",
    ),
    path(
        "reinitialisation/<uidb64>/<token>/",
        ReinitialisationMotDePasseSecurisee.as_view(
            template_name="registration/password_reset_confirm.html",
        ),
        name="password_reset_confirm",
    ),
    path(
        "reinitialisation/terminee/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="registration/password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),



    # Favicon demandé à la racine par les navigateurs : toujours celui de diSPo (G13 b).
    # URL résolue à la requête : le manifeste des fichiers statiques peut manquer à l'import.
    path("favicon.ico", lambda request: redirect(static("planning/identite/favicon.ico"))),

    path("admin/", admin.site.urls),
    path(
        "connexion/",
        ConnexionSecurisee.as_view(
            template_name="registration/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),

    path(
        "deconnexion/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),

    path("", include("planning.urls")),
]

handler403 = "planning.erreurs.acces_interdit"
handler404 = "planning.erreurs.page_introuvable"
handler500 = "planning.erreurs.erreur_interne"
