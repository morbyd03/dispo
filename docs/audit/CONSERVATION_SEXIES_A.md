# Conservation de l’audit 04 sexies A

L’audit d’origine reste dans `docs/audit/mission-04-sexies-a/`. Le lot destiné à Git comprend les rapports, conclusions, inventaires, mesures, interface de consultation et outils de reproduction. Les **759 captures PNG** restent dans l’archive externe complète `sexies-a-audit-complet.tar.gz`. La règle Git vise uniquement les PNG sous `docs/audit/mission-04-sexies-a/captures/`. Les captures déjà présentes dans le dossier de travail y restent.

## Consulter les conclusions

Le [rapport de synthèse](mission-04-sexies-a/RAPPORT.md), les [limites](mission-04-sexies-a/LIMITES.md) et les [composants](mission-04-sexies-a/COMPOSANTS.md) sont lisibles directement. Utiliser les [observations](mission-04-sexies-a/observations.tsv), l’[inventaire des interfaces](mission-04-sexies-a/interfaces.tsv) et la [grille de revue](mission-04-sexies-a/grille.tsv) pour rechercher des constats ou retrouver leurs références de preuve.

La galerie charge les fiches et les filtres à partir du catalogue JavaScript local dans `donnees/catalogue.js`. Les miniatures, la visionneuse et les liens vers les pages entières utilisent les chemins relatifs `captures/<identifiant>/<fichier>.png`, également repris dans les inventaires. En l’absence du dossier externe, utiliser les rapports et les TSV pour les conclusions. Les emplacements d’image de la galerie retrouvent leur contenu après restauration.

## Restaurer la galerie complète dans une copie de consultation

Depuis la racine du dépôt, saisir le chemin de l’archive fournie par le responsable. Lorsque le lot de sauvegarde complet est disponible, ses huit fichiers peuvent également être vérifiés depuis le répertoire du manifeste avec `sha256sum --strict --check SHA256SUMS`.

Ce bloc vérifie l’empreinte de l’archive A, crée une copie temporaire de l’audit et restaure uniquement les PNG dans cette copie. L’option `--keep-old-files` refuse de remplacer un fichier présent. Utiliser Bash et GNU tar.

```bash
read -r -p 'Chemin de sexies-a-audit-complet.tar.gz : ' archive_a
dossier_audit='docs/audit/mission-04-sexies-a'
if printf '%s  %s\n' \
    '617ed7908c3892636f43021ee3fad7df55d7ea40c9691e987cbce33fbbc22a40' \
    "$archive_a" | sha256sum --strict --check - &&
    consultation_audit=$(mktemp -d)
then
    tar --exclude="$dossier_audit/captures" -cf - "$dossier_audit" |
        tar --keep-old-files -xf - -C "$consultation_audit" &&
    tar --keep-old-files --wildcards --wildcards-match-slash -xzf "$archive_a" \
        -C "$consultation_audit" "$dossier_audit/captures/*.png"
fi
```

Dans le même terminal, comparer l’ensemble restauré aux tailles et aux empreintes de `fichiers.tsv` avant la consultation.

```bash
python3 - "${consultation_audit:?Copie de consultation absente}/$dossier_audit" <<'PY'
import csv
import hashlib
from pathlib import Path
import sys

racine = Path(sys.argv[1])
with (racine / "fichiers.tsv").open(encoding="utf-8", newline="") as flux:
    lignes = list(csv.DictReader(flux, delimiter="\t"))
captures = {ligne["Chemin relatif"]: ligne for ligne in lignes
            if ligne["Chemin relatif"].startswith("captures/")}
presents = {p.relative_to(racine).as_posix() for p in (racine / "captures").rglob("*.png")}
if len(captures) != 759 or presents != captures.keys():
    sys.exit("L’ensemble des captures ne correspond pas à l’inventaire.")
for chemin, ligne in captures.items():
    contenu = (racine / chemin).read_bytes()
    if len(contenu) != int(ligne["Octets"]) or hashlib.sha256(contenu).hexdigest() != ligne["SHA-256"]:
        sys.exit(f"Capture non conforme : {chemin}")
print("759 captures conformes.")
PY
```

Après concordance, ouvrir `$consultation_audit/$dossier_audit/index.html` dans Firefox, ou servir ce même dossier avec le serveur HTTP local. Rechercher une observation, ouvrir sa preuve et vérifier aussi un lien **Page entière**. La consultation ne nécessite aucun accès à la base, à Docker ou à une instance de diSPo. Les anciens guides de l’audit restent conservés comme pièces d’origine.

## Inventaire pour la préparation Git

L’[inventaire original](mission-04-sexies-a/fichiers.tsv) conserve tous les chemins et toutes les empreintes des fichiers qu’il recense, y compris les preuves externes. Pour lister les nouveaux fichiers admissibles au lot A et B avant leur ajout, utiliser depuis la racine du dépôt :

```bash
git ls-files --others --exclude-standard -- \
    docs/audit/mission-04-sexies-a docs/audit/CONSERVATION_SEXIES_A.md \
    docs/design/mission-04-sexies-b
```

Le relevé inclut les sources, ressources, licences, tests et captures de B08. Les cahiers des charges locaux, la sauvegarde et la passation historique restent conservés à part.

Travaux préparés avec la collaboration de ChatGPT (OpenAI) et Codex.
