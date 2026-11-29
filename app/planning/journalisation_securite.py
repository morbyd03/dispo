import logging
import re
from urllib.parse import unquote

from gunicorn.glogging import Logger


LIEN_RECUPERATION = re.compile(r"/reinitialisation/[^/\s?]+/[^/\s?]+")


class MasquerLiensRecuperation(logging.Filter):
    def filter(self, record):
        requete = getattr(record, "request", None)
        chemin = getattr(requete, "path", "")
        if LIEN_RECUPERATION.search(chemin) or LIEN_RECUPERATION.search(unquote(record.getMessage())):
            record.msg = "Requête de récupération du mot de passe. Statut HTTP %s."
            record.args = (getattr(record, "status_code", "non renseigné"),)
            record.exc_info = record.exc_text = record.stack_info = None
            if hasattr(record, "request"):
                del record.request
        return True


class JournalGunicorn(Logger):
    def setup(self, cfg):
        super().setup(cfg)
        filtre = MasquerLiensRecuperation()
        self.access_log.addFilter(filtre)
        self.error_log.addFilter(filtre)
