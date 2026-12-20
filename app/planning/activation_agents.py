from django.conf import settings
from .securite_jetons import generateur_jetons_compte
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.views.decorators.debug import sensitive_variables


@sensitive_variables("jeton", "token", "lien", "message", "chemin")
def envoyer_activation_agent(agent, *, jeton=None):
    if not agent.is_active or not agent.email:
        raise ValueError("Le compte doit être actif et posséder un e-mail.")

    uid = urlsafe_base64_encode(force_bytes(agent.pk))
    token = jeton if jeton is not None else generateur_jetons_compte.make_token(agent)

    chemin = reverse(
        "password_reset_confirm",
        kwargs={"uidb64": uid, "token": token},
    )

    lien = settings.DISPO_ORIGINE + chemin

    message = (
        f"Bonjour {agent.first_name or agent.username},\n\n"
        f"Votre identifiant de connexion : {agent.username}\n\n"
        "Vous pouvez aussi utiliser votre adresse e-mail pour vous connecter.\n\n"
        f"Votre compte {settings.DISPO_MARQUE} a été créé.\n\n"
        "Pour définir votre mot de passe, cliquez sur ce lien :\n"
        f"{lien}\n\n"
        "Si vous n'attendiez pas cet e-mail, ignorez-le.\n"
    )

    return send_mail(
        subject=f"{settings.DISPO_OBJET_COURRIEL} - Activation de votre compte",
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[agent.email],
        fail_silently=False,
    )


@sensitive_variables("jeton", "token", "lien", "message", "chemin")
def envoyer_reinitialisation_agent(agent, *, jeton=None):
    if not agent.is_active or not agent.email:
        raise ValueError(
            "Le compte doit être actif et posséder un e-mail."
        )

    uid = urlsafe_base64_encode(force_bytes(agent.pk))
    token = jeton if jeton is not None else generateur_jetons_compte.make_token(agent)

    chemin = reverse(
        "password_reset_confirm",
        kwargs={"uidb64": uid, "token": token},
    )

    lien = settings.DISPO_ORIGINE + chemin

    message = (
        f"Bonjour {agent.first_name or agent.username},\n\n"
        f"Votre identifiant de connexion : {agent.username}\n\n"
        "Vous pouvez aussi utiliser votre adresse e-mail pour vous connecter.\n\n"
        f"Votre administrateur {settings.DISPO_MARQUE} vous invite à définir "
        "un nouveau mot de passe.\n\n"
        "Cliquez sur le lien suivant :\n"
        f"{lien}\n\n"
        "Si vous n'attendiez pas cet e-mail, ignorez-le.\n"
        "Votre mot de passe actuel restera inchangé.\n\n"
        f"L'équipe {settings.DISPO_MARQUE}"
    )

    return send_mail(
        subject=f"{settings.DISPO_OBJET_COURRIEL} - Réinitialisation de votre mot de passe",
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[agent.email],
        fail_silently=False,
    )
