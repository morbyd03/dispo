import logging
import re
from io import BytesIO
from os import fsync
from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver
from PIL import Image, ImageOps, UnidentifiedImageError

from ..models import ProfilAgent
from .agents import charger_auteur, normaliser_telephone
from .journal import journaliser


logger = logging.getLogger(__name__)

FORMATS_PHOTO = ("JPEG", "PNG", "WEBP")
TAILLE_MAX_PHOTO = 10 * 1024 * 1024
PIXELS_MAX_PHOTO = 25_000_000


def charger_profil_personnel(auteur_id):
    auteur = charger_auteur(auteur_id)
    profil = ProfilAgent.objects.filter(utilisateur=auteur).first()
    if profil is None:
        raise PermissionDenied("Aucun profil opérationnel associé.")
    return auteur, profil


@transaction.atomic
def modifier_telephone(auteur_id, telephone):
    auteur, profil = charger_profil_personnel(auteur_id)
    telephone = normaliser_telephone(telephone)
    if profil.telephone != telephone:
        profil.telephone = telephone
        profil.save(update_fields=["telephone"])
        journaliser(auteur=auteur, action="profil.telephone", objet=profil)


def encoder_photo(fichier):
    if fichier.size > TAILLE_MAX_PHOTO:
        raise ValidationError("La photo doit peser au plus 10 Mo.")

    try:
        # Seuls les décodeurs explicitement autorisés sont sollicités.
        with Image.open(fichier, formats=FORMATS_PHOTO) as image:
            if image.width * image.height > PIXELS_MAX_PHOTO:
                raise ValidationError("La photo contient trop de pixels.")
            if getattr(image, "is_animated", False):
                raise ValidationError("Choisissez une photo fixe.")
            image.verify()

        fichier.seek(0)
        with Image.open(fichier, formats=FORMATS_PHOTO) as image:
            image.load()
            image = ImageOps.exif_transpose(image).convert("RGB")
            image.thumbnail((256, 256), Image.Resampling.LANCZOS)
            # Une image vierge évite de transmettre les métadonnées du décodeur.
            sortie = Image.new("RGB", image.size)
            sortie.paste(image)
            donnees = BytesIO()
            sortie.save(donnees, "JPEG", quality=88)
            return donnees.getvalue()
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError,
            Image.DecompressionBombError) as erreur:
        raise ValidationError("Choisissez une photo JPEG, PNG ou WebP valide.") from erreur


def chemin_photo(nom):
    if not re.fullmatch(r"[a-f0-9]{32}\.jpg", nom):
        return None
    return Path(settings.DISPO_PHOTOS_DIR) / nom


def supprimer_fichier(chemin):
    try:
        chemin.unlink(missing_ok=True)
    except OSError:
        # Le fichier ne sera plus servi. Le rapprochement hors ligne peut le retirer.
        logger.warning("Nettoyage d’une photo de profil à terminer hors ligne.")


def modifier_photo(auteur_id, fichier=None):
    donnees = encoder_photo(fichier) if fichier is not None else None
    nouvelle = None
    ancienne = None
    try:
        # Le service possède la transaction afin de nettoyer un échec au COMMIT.
        with transaction.atomic(durable=True):
            auteur, profil = charger_profil_personnel(auteur_id)
            ancienne = chemin_photo(profil.photo)
            if donnees is None and not profil.photo:
                return
            if donnees is not None:
                nom = f"{uuid4().hex}.jpg"
                chemin = chemin_photo(nom)
                chemin.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                with chemin.open("xb") as destination:
                    nouvelle = chemin
                    destination.write(donnees)
                    destination.flush()
                    fsync(destination.fileno())
            else:
                nom = ""

            action = "supprimer" if not nom else "remplacer" if profil.photo else "ajouter"
            profil.photo = nom
            profil.save(update_fields=["photo"])
            journaliser(auteur=auteur, action=f"profil.photo.{action}", objet=profil)
    except BaseException:
        if nouvelle is not None:
            supprimer_fichier(nouvelle)
        raise
    if ancienne is not None:
        supprimer_fichier(ancienne)


@receiver(post_delete, sender=ProfilAgent)
def nettoyer_photo_profil_supprime(sender, instance, using, **kwargs):
    chemin = chemin_photo(instance.photo)
    if chemin is not None:
        transaction.on_commit(lambda: supprimer_fichier(chemin), using=using)
