"""Servir les ressources locales de la galerie comparative depuis le dépôt."""

import argparse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


GALERIE = Path(__file__).resolve().parent
DEPOT = GALERIE.parents[2]
RESSOURCES = (
    GALERIE,
    GALERIE.parent / "mission-04-sexies-b",
    DEPOT / "docs/audits/mission-05-c6",
    DEPOT / "app/planning/static/planning",
)


class RessourcesGalerie(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".md": "text/plain; charset=utf-8"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DEPOT, **kwargs)

    def end_headers(self):
        # Sans directive, le navigateur peut réutiliser un module ES périmé
        # même après rechargement : chaque ressource est donc revalidée.
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def send_head(self):
        chemin = Path(self.translate_path(self.path)).resolve()
        if not any(chemin.is_relative_to(racine) for racine in RESSOURCES):
            self.send_error(404)
            return None
        return super().send_head()


if __name__ == "__main__":
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--port", type=int, default=18481)
    port = arguments.parse_args().port
    with ThreadingHTTPServer(("127.0.0.1", port), RessourcesGalerie) as serveur:
        adresse = f"http://127.0.0.1:{serveur.server_port}/docs/design/mission-05-c6/"
        print(adresse, flush=True)
        serveur.serve_forever()
