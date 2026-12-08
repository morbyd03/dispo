"""Lance la recette Firefox sur un serveur éphémère limité à la galerie."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from subprocess import run
from sys import argv
from threading import Thread


class Galerie(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


racine = Path(__file__).resolve().parents[1]
with ThreadingHTTPServer(("127.0.0.1", 0), partial(Galerie, directory=racine)) as serveur:
    thread = Thread(target=serveur.serve_forever)
    thread.start()
    try:
        origine = f"http://127.0.0.1:{serveur.server_port}/"
        resultat = run(["node", str(racine / "verification" / "firefox.mjs"), origine, *argv[1:]], check=False)
    finally:
        serveur.shutdown()
        thread.join()
    raise SystemExit(resultat.returncode)
