"""Raccordement des scénarios historiques au service et au POST signé."""
from datetime import datetime, time, timedelta
from unittest.mock import patch

from django.urls import reverse
from django.utils import timezone

from .services.ecritures_disponibilites import confirmer_disponibilites, preparer_disponibilites


def copier_journee(profil, date_source, dates_destination, substitutions=None, *, accuse_decalage=True):
    """Copie confirmée comme par l'agent ; l'accusé de décalage (Q4) est testé à part."""
    commande = {
        "type": "copier", "sources": [date_source.isoformat()],
        "ancres": [d.isoformat() for d in dates_destination], "substitutions": substitutions or {},
    }
    reference = timezone.make_aware(datetime.combine(min(dates_destination) - timedelta(days=1), time.min))
    with patch("django.utils.timezone.now", return_value=reference):
        apercu = preparer_disponibilites(auteur_id=profil.utilisateur_id, profil_id=profil.pk, commande=commande)
        resultat = confirmer_disponibilites(
            auteur_id=profil.utilisateur_id, preuve=apercu.preuve, accuse_decalage=accuse_decalage,
        )
    return {**resultat, "creneaux_source": len(apercu.plan.apercus_jours[0].apres)}


def confirmer_vue(client, reponse):
    """Confirme comme l'interface : l'accusé de décalage n'est coché que lorsque l'aperçu le demande."""
    donnees = {"preuve": reponse.context["preuve"]}
    if reponse.context.get("decalages"):
        donnees["accuse_decalage"] = "1"
    return client.post(reverse("confirmer_disponibilite"), donnees, secure=True)
