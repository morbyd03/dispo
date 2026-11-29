from datetime import timedelta
from ipaddress import ip_address, ip_network

from django.conf import settings
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .models import CompteurSecurite


def lire_ip(valeur):
    try:
        adresse = ip_address(valeur)
    except ValueError:
        return None
    if adresse.version == 6:
        if adresse.scope_id:
            return None
        return adresse.ipv4_mapped or adresse
    return adresse


def adresse_client(request):
    adresse = lire_ip(request.META.get("REMOTE_ADDR", ""))
    if adresse is None:
        return "indeterminee"
    reseaux = settings.DISPO_PROXYS_IP
    if any(adresse in reseau for reseau in reseaux):
        chaine = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if len(chaine) <= 2048:
            for valeur in reversed(chaine.split(",")):
                relais = lire_ip(valeur.strip())
                if relais is None:
                    break
                if not any(relais in reseau for reseau in reseaux):
                    adresse = relais
                    break
    return str(adresse)


def empreinte(usage, valeur):
    return salted_hmac(f"planning.securite.{usage}", str(valeur), algorithm="sha256").hexdigest()


def cle_ip(usage, request):
    adresse = adresse_client(request)
    source = ip_network(f"{adresse}/64", strict=False) if ":" in adresse else adresse
    return cle_bornee(usage, source)


def cle_bornee(usage, valeur):
    # La rotation des IP ou des adresses e-mail ne multiplie pas les lignes sans borne.
    return f"{usage}:{empreinte(usage, valeur)[:4]}"


def purger_compteurs_securite():
    return CompteurSecurite.objects.filter(expire_le__lte=timezone.now()).delete()[0]


def lire_compteur(cle, maintenant):
    return CompteurSecurite.objects.filter(pk=cle, expire_le__gt=maintenant).first()


def enregistrer_tentative(cle, compteur, maintenant, seuil, fenetre, blocage=None):
    nombre = compteur.nombre + 1 if compteur else 1
    expiration = compteur.expire_le if compteur else maintenant + timedelta(seconds=fenetre)
    if blocage is not None and nombre == seuil:
        expiration = maintenant + timedelta(seconds=blocage)
    CompteurSecurite.objects.update_or_create(
        pk=cle, defaults={"nombre": nombre, "expire_le": expiration},
    )


def atteint(compteur, seuil):
    return compteur is not None and compteur.nombre >= seuil


def reserver_courriel(request, destinataire, auteur_id=None, *, maintenant):
    fenetre = settings.DISPO_COURRIEL_FENETRE
    if auteur_id is None:
        criteres = (
            (cle_bornee("courriel:adresse", destinataire),
             settings.DISPO_COURRIEL_SEUIL_DESTINATAIRE),
            (cle_ip("courriel:ip", request), settings.DISPO_COURRIEL_SEUIL_IP),
        )
    else:
        criteres = (
            (f"courriel:cible:{destinataire}", settings.DISPO_COURRIEL_SEUIL_DESTINATAIRE),
            (f"courriel:auteur:{auteur_id}", settings.DISPO_COURRIEL_SEUIL_ADMIN),
        )
    compteurs = [(cle, seuil, lire_compteur(cle, maintenant)) for cle, seuil in criteres]
    if any(atteint(compteur, seuil) for _, seuil, compteur in compteurs):
        return False
    for cle, seuil, compteur in compteurs:
        enregistrer_tentative(cle, compteur, maintenant, seuil, fenetre)
    return True
