"""Réception bornée du seul formulaire CSV, avant la lecture du POST par CSRF."""
import logging

from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.db import OperationalError
from django.core.files.uploadhandler import FileUploadHandler
from django.http import HttpResponse, UnreadablePostError
from django.http.multipartparser import MultiPartParserError
from django.views.debug import ExceptionReporter

from .services.import_agents import TAILLE_MAXIMALE


TAILLE_REQUETE = TAILLE_MAXIMALE + 64 * 1024


class RefusReception(Exception):
    def __init__(self, message, statut=400):
        super().__init__(message)
        self.statut = statut


class FluxMultipart:
    def __init__(self, source):
        self.source = source
        self.taille = 0
        self.fin = b""

    def read(self, taille=-1):
        return self._lire(self.source.read, taille)

    def readline(self, taille=-1):
        return self._lire(self.source.readline, taille)

    def _lire(self, lecture, taille):
        restant = TAILLE_REQUETE - self.taille + 1
        donnees = lecture(restant if taille < 0 else min(taille, restant))
        self.taille += len(donnees)
        if self.taille > TAILLE_REQUETE:
            raise RefusReception("Le corps du téléversement est trop volumineux.", 413)
        self.fin = (self.fin + donnees)[-256:]
        return donnees


class ControleFichierCSV(FileUploadHandler):
    recu = False

    def new_file(self, field_name, *args, **kwargs):
        if self.recu or field_name != "fichier":
            raise RefusReception("Un seul fichier CSV est attendu.")
        self.recu = True

    def receive_data_chunk(self, raw_data, start):
        if start + len(raw_data) > TAILLE_MAXIMALE:
            raise RefusReception("Le fichier CSV dépasse 2 Mio.", 413)
        return raw_data

    def file_complete(self, file_size):
        return None


class RapportImport(ExceptionReporter):
    # Le rapport Django ordinaire peut inclure les variables d'une bibliothèque
    # appelée, request.FILES et le message d'exception lui-même.
    def get_traceback_text(self):
        return "Erreur interne pendant un import ou un export des agents."

    def get_traceback_html(self):
        return "<p>Erreur interne pendant un import ou un export des agents.</p>"


class ReceptionImportMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):
        if view_func.__module__ != "planning.import_export_agents":
            return None
        request.exception_reporter_class = RapportImport
        if view_func.__name__ != "import_agents" or request.method != "POST":
            return None
        try:
            self.recevoir(request)
        except RefusReception as erreur:
            return HttpResponse(str(erreur), status=erreur.statut, content_type="text/plain; charset=utf-8")
        except (MultiPartParserError, SuspiciousOperation, UnreadablePostError):
            return HttpResponse("Téléversement multipart invalide.", status=400)
        return None

    def process_exception(self, request, exception):
        if getattr(request, "exception_reporter_class", None) is not RapportImport:
            return None
        if isinstance(exception, PermissionDenied):
            return None
        if isinstance(exception, OperationalError):
            from .import_export_agents import erreur_transaction_import
            return erreur_transaction_import()
        logging.getLogger(__name__).error(
            "Erreur interne import/export (%s, %s)",
            request.resolver_match.url_name, type(exception).__name__,
        )
        return HttpResponse("Erreur interne pendant le traitement du CSV.", status=500,
                            headers={"Cache-Control": "no-store"})

    @staticmethod
    def recevoir(request):
        if request.content_type != "multipart/form-data":
            raise RefusReception("Un formulaire multipart avec un fichier CSV est attendu.")
        longueur = request.META.get("CONTENT_LENGTH", "")
        if longueur:
            try:
                annonce = int(longueur)
            except ValueError:
                raise RefusReception("Longueur de requête invalide.") from None
            if annonce < 0:
                raise RefusReception("Longueur de requête invalide.")
            if annonce > TAILLE_REQUETE:
                raise RefusReception("Le corps du téléversement est trop volumineux.", 413)
        # Gunicorn fournit un flux délimité par le serveur, même en transfert
        # segmenté. Ne jamais lire au-delà du corps sur un flux WSGI ordinaire.
        if request.META.get("wsgi.input_terminated"):
            source = request.META["wsgi.input"]
            if not longueur:
                request.META["CONTENT_LENGTH"] = str(TAILLE_REQUETE)
        else:
            source = request._stream
        flux = FluxMultipart(source)
        request._stream = flux
        request.upload_handlers.insert(0, ControleFichierCSV(request))
        fichiers = request.FILES
        while flux.read(65536):
            pass
        frontiere = request.content_params.get("boundary", "").encode("ascii", "replace")
        if not flux.fin.rstrip(b"\r\n").endswith(b"--" + frontiere + b"--"):
            raise RefusReception("Fin du formulaire multipart manquante.")
        if list(fichiers) != ["fichier"] or len(fichiers.getlist("fichier")) != 1:
            raise RefusReception("Un seul fichier CSV est attendu.")
