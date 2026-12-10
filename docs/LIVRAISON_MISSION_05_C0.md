# Mission 05 · C0 · Copie de recette à partir d’une sauvegarde

C0 est définitivement validé par le responsable et ChatGPT. La clôture
attend l’autorisation de commit. Le point de départ est le commit
`3aff34283d110e6157285f8ff1a5cc3702734251`, sur
`fonctionnalite/profils-agents`. Le moteur et les interfaces restent ceux
des lots précédents. [Générateur B4 autonome](LIVRAISON_MISSION_05_B4.md)

## Utilisation

Préparer ou choisir une sauvegarde **fictive et autonome** de l’instance
locale, conforme à [la procédure de sauvegarde](SAUVEGARDES.md). Après
vérification du manifeste de sauvegarde, utiliser le fichier `db.sqlite3`
de la sauvegarde, sans journal SQLite annexe. Le fichier configuré comme
base courante est refusé. La commande exige aussi `DISPO_B4_ISOLE=1`.
Chaque génération crée son propre dossier, dont le parent doit exister.
L’aperçu affiche des volumes sans produire de base de destination.

Le fuseau par défaut est celui des paramètres Django dans l’environnement
de recette. Si la recette est lancée dans un conteneur séparé, indiquer
explicitement le fuseau de l’instance avec `--fuseau`. La date de
référence est la date locale du jour. La période par défaut commence six
mois civils avant et se termine douze mois civils après, date de fin
exclue. Si le mois cible contient moins de jours, la borne est ramenée à
son dernier jour. Pour reproduire un jeu, fixer `--reference AAAA-MM-JJ`
et `--graine` ainsi que le fuseau. `--debut` et `--fin` remplacent
les bornes par défaut. La période est limitée à 2 000 jours comme en B4.

Exemple depuis la racine du dépôt. Remplacer le chemin de sauvegarde et,
le cas échéant, le fuseau. Le conteneur utilise l’image locale O02 et
reçoit une copie du fichier `db.sqlite3` de la sauvegarde dans un espace
temporaire. La commande
d’exemple effectue l’aperçu puis génère le jeu. Pour consulter seulement
l’aperçu, arrêter la procédure après la première commande Django et
retirer la redirection vers l’archive.

```bash
set -o pipefail
sauvegarde="/chemin/vers/sauvegarde-verifiee"
sortie=$(mktemp -d /tmp/dispo-c0-export.XXXXXX)
tar -C app --exclude=staticfiles --exclude=__pycache__ -cf - \
    manage.py superviser_web.py config planning -C "$sauvegarde" db.sqlite3 |
docker run --pull never --rm -i --network none \
    --tmpfs /data:rw,mode=1777 --tmpfs /validation:rw,mode=1777 \
    -e DISPO_B4_ISOLE=1 -e DJANGO_SECRET_KEY=cle-fictive-c0 -e DISPO_DOMAIN=localhost \
    --entrypoint sh dispo-local-web:mission-05-b2b3-o02 -ec '
    tar --no-same-owner -xf - -C /validation
    cd /validation
    python manage.py regenerer_disponibilites_fictives --source ./db.sqlite3 \
        --fuseau Europe/Paris --graine 502026 --apercu >&2
    python manage.py regenerer_disponibilites_fictives --source ./db.sqlite3 \
        --fuseau Europe/Paris --graine 502026 --dossier /data/c0 \
        --remplacer-disponibilites >&2
    tar -C /data -czf - c0
' > "$sortie/c0.tar.gz"
```

L’archive contient `c0/db.sqlite3` et le manifeste agrégé
`c0/jeu-c0.json`. Garder l’archive dans un dossier privé. La copie
contient les mêmes moyens d’authentification que la sauvegarde. Les
fichiers de photos sont hors de SQLite. Conserver l’archive des photos
de la sauvegarde si la recette utilise aussi les images associées aux
profils. Les réglages d’instance stockés hors SQLite suivent la procédure
de mise en recette habituelle.

## Données préservées et données renouvelées

L’API de sauvegarde SQLite copie la source, ouverte en lecture seule
avec le mode immuable prévu pour une sauvegarde stable et autonome.
La commande refuse les fichiers journal annexes et exige une base à la
migration planning 0035. L’opération de remplacement s’exécute dans
une transaction sur la destination. Elle conserve tous les comptes,
identifiants, mots de passe, profils, habilitations, référentiels,
paramètres et journaux, ainsi que les données étrangères aux
disponibilités. Les données physiques de la source ne changent pas.

Les motifs B4 s’appliquent aux profils opérationnels existants, actifs
en premier puis par identifiant stable de profil. Les profils désactivés
peuvent conserver des données fictives dans la copie et leur statut de
compte demeure intact. Pour les petits effectifs, le nombre de profils
limite la variété entre agents. Le pilote assure les motifs de référence,
et les autres profils apportent les nuits, les multijours et les
variations d’occupation sur la semaine et le week-end. La commande
réutilise un statut actif mobilisable et un statut actif non mobilisable
dans l’ordre configuré. Elle refuse une sauvegarde qui ne fournit pas
les deux catégories. Les statuts archivés restent en place sans nouvelle
utilisation. Le déclencheur SQL conserve la preuve d’usage historique et
peut marquer comme utilisé un statut actif utilisé pour la première fois.

Les anciennes lignes de disponibilité sont remplacées. Les reçus
d’opérations sont supprimés dans la copie, car leur résultat décrit
l’ancien jeu. Le service vérifie un reçu avant de vérifier l’époque.
Renouveler l’époque seul laisserait donc restituer un ancien reçu.
La combinaison de ces deux opérations empêche le rejeu de toute ancienne
preuve, appliquée ou ouverte. Les confirmations en attente de changement
de statut de compte sont invalidées, car leur aperçu peut dépendre des
disponibilités futures. Les autres brouillons et le journal historique
sont conservés. Le renouvellement technique de l’époque varie entre
deux générations, tandis que le manifeste compare uniquement
l’empreinte logique des disponibilités générées.

## Vérifications

**25 tests ciblés sur SQLite fichier**, 25 réussis, aucun échec ni test
ignoré, en **17,689 s**. La suite couvre C0, le générateur B4 autonome et
le service B2/B3. La recette C0 a comparé les tables hors périmètre,
notamment les comptes et leurs empreintes, les attributions et le journal,
sans en afficher le contenu. Elle a contrôlé l’empreinte de la source,
la reproductibilité des créneaux, l’absence d’usage des statuts archivés,
l’intégrité SQLite et les clés étrangères. Elle a vérifié le rejet de
deux anciennes preuves, dont une opération précédemment appliquée, puis
la confirmation et le rejeu d’une nouvelle opération.

`check` et `makemigrations --check --dry-run` sont conformes. La recette
utilise l’image O02 dans un conteneur temporaire sans réseau et sans
montage de la base active. Les suites exhaustives ne sont pas reprises
pour ce chantier utilitaire.

## Validation indépendante et jeu maître

La sauvegarde originale se trouve dans
`<sauvegardes-locales>/avant-c0-<horodatage>`. La base SQLite
de 588 Kio, l’archive des photos et le manifeste SHA256 ont été vérifiés.
Le dossier contient aussi la surcharge locale originale
`docker-compose.override.yml`.

Le jeu maître est conservé dans
`<sauvegardes-locales>/recette-c0-<horodatage>`.
Il compte 15 agents actifs et 4 261 créneaux, avec la graine 502026,
la référence du 10 décembre 2026 et la période du 10 juin 2026 au
10 décembre 2027 exclu en Europe/Paris. Son empreinte logique correspond
à l’aperçu,
`04888f628345c53e1bbf83ffeccc5bdbe0e0078939a515a43746bb1fc3595125`.
Le SHA256 du fichier SQLite maître est
`b6a3a81e326778d48e1e67db15919d0d2629a1119cfe27b03d8180ac52c07ddd`.

Sur les 35 tables présentes dans chaque base, 32 sont strictement
identiques. `planning_disponibilite` passe de 8 à 4 261 lignes,
`planning_epoquedisponibilites` porte une nouvelle époque et
`planning_recudisponibilite` passe de 4 à 0 ligne. Les 16 comptes avec
leurs empreintes de mots de passe, les 15 profils, les habilitations,
les référentiels et les 199 entrées de journal sont préservés.
Les 53 migrations, l’intégrité SQLite et les clés étrangères sont conformes.

La recette humaine est validée à **4/4**, sans anomalie ni observation.

| Scénario | Résultat |
| --- | --- |
| H01 · Déconnexion et reconnexion avec le mot de passe habituel | Validé |
| H02 · Consultation des disponibilités générées | Validé |
| H03 · Consultation des disponibilités d’un autre agent | Validé |
| H04 · Connexion avec un autre compte existant et vérification de ses droits | Validé |

## Environnement local de référence

Le basculement a réussi le 10 décembre 2026 à 11:36:24. Le conteneur
utilise l’image `dispo-local-web:mission-05-b2b3-o02`
(`sha256:8ddb7e882e41d664b20861113c0fb22525604a537234b4a16846c8ca04f0d8e4`).
Le contrôle a relevé HTTP 302, Gunicorn opérationnel, Django conforme et
aucune migration à appliquer. Les adresses locales et réseau sont
inchangées.

`/data` est monté en lecture-écriture depuis **`dispo-local-recette-c0`**.
`/branding` conserve son montage en lecture seule. La surcharge locale,
ignorée par Git, déclare le volume externe sous la clé habituelle.

```yaml
volumes:
  dispo_data:
    name: dispo-local-recette-c0
    external: true
```

Le volume original **`dispo-local_dispo_data`** est intégralement conservé.
L’avertissement Compose à son sujet est attendu. Pour toute sauvegarde ou
recette ultérieure, relever le montage effectif sur `/data` du conteneur
`web` avant de sélectionner la base.

### Retour arrière local

À exécuter depuis la racine du dépôt si un retour arrière est autorisé.
Mettre de côté la surcharge C0 actuelle, restaurer la surcharge originale
sauvegardée, puis recréer uniquement le service `web` avec l’image
locale. Cette procédure rebascule sur le volume original conservé. Les
écritures faites sur C0 restent dans le volume C0.

```bash
archive_originale="<sauvegardes-locales>/avant-c0-<horodatage>"
surcharge_c0=$(mktemp /tmp/dispo-surcharge-c0.XXXXXX) &&
cp -- docker-compose.override.yml "$surcharge_c0" &&
cp -- "$archive_originale/docker-compose.override.yml" docker-compose.override.yml &&
docker compose -p dispo-local up -d --no-deps --force-recreate --no-build --pull never web
```

Vérifier ensuite que `/data` pointe sur `dispo-local_dispo_data` en
lecture-écriture et que le service répond à son adresse habituelle.
Conserver les deux volumes, les sauvegardes et l’image locale.

```bash
conteneur=$(docker compose -p dispo-local ps -q web)
docker inspect --format '{{range .Mounts}}{{if eq .Destination "/data"}}{{.Name}} {{.RW}}{{end}}{{end}}' "$conteneur"
```

C1 est le prochain sous-lot. Son ouverture attend une autorisation explicite.

## Fichiers

- Commande `app/planning/management/commands/regenerer_disponibilites_fictives.py`.
- Motifs communs dans `app/planning/recette/jeu_disponibilites.py`.
- Tests ciblés dans `app/planning/test_recette_disponibilites.py`.
- Ce rapport, la passation et la feuille de route.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
