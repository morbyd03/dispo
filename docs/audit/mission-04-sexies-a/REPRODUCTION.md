# Reproduire les contrôles d’audit

La consultation des résultats se fait indépendamment de ce protocole. Les commandes suivantes concernent uniquement une reproduction sur AsthePC depuis la racine du dépôt. Elles demandent Docker, Firefox 161.0 ou compatible WebDriver BiDi, Python 3 et Node.js 22 avec WebSocket natif. Toute sortie du sandbox nécessaire à Docker suit l’autorisation ponctuelle de l’installation. [Consulter les livrables](CONSULTATION.md)

## Environnement de revue

Le script `serveur.sh` compare l’identité locale du tag imposé à l’empreinte déclarée, interdit tout téléchargement d’image, puis publie uniquement un port de boucle locale. Il n’utilise ni Compose, ni `.env`, ni montage hôte en écriture. Les données et scripts transmis au conteneur sont en mémoire temporaire. Application des migrations emballées sur base fictive, collecte des ressources et contrôle Django précèdent le lancement de Gunicorn. Les comptes ont des identifiants fictifs. Aucun service de courriel distant n’intervient.

```bash
cd ~/Projets/dispo
bash docs/audit/mission-04-sexies-a/scripts/verifier-reference.sh
bash docs/audit/mission-04-sexies-a/scripts/serveur.sh > /tmp/dispo-sexies-a-serveur.log 2>&1
```

Le dernier processus doit rester ouvert pendant les captures. Sur une deuxième fenêtre de terminal, vérifier que `http://localhost:18460/connexion/` répond, puis lancer les lots suivants depuis la racine du dépôt. Les écrire dans un répertoire d’audit vierge ou conserver une copie des résultats livrés avant de reproduire. Le nombre de captures dépend des états observés dans la version de Firefox et du contexte initial.

```bash
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=compte
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=navigation
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=gestion
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=matrices
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=decision
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=django
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=reprises
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=approfondissement
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs sans-js
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=etats
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=validation
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=concurrence
node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=groupes-django
```

Le lot d’approfondissement lit uniquement les fichiers du transport simulé de vérification d’adresse dans le conteneur d’audit. Les codes et liens valides restent hors du livrable. L’option `compte=agent` ou `compte=tech`, par exemple, cible un groupe de captures initiales. Un lot qui modifie un dossier, crée un groupe ou produit un nouveau lien doit être rejoué sur le jeu fictif neuf s’il nécessite l’état initial.

Démarrer séparément les variantes suivantes sur le port 18461. Arrêter la première variante avant de lancer la seconde.

```bash
bash docs/audit/mission-04-sexies-a/scripts/serveur.sh preproduction > /tmp/dispo-sexies-a-bandeau.log 2>&1
```

```bash
SEXIES_PORT=18461 SEXIES_JOURNAL_SERVEUR=/tmp/dispo-sexies-a-bandeau.log node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=bandeau
docker stop dispo-sexies-a-bandeau
bash docs/audit/mission-04-sexies-a/scripts/serveur.sh incidents > /tmp/dispo-sexies-a-incidents.log 2>&1
```

```bash
SEXIES_PORT=18461 SEXIES_JOURNAL_SERVEUR=/tmp/dispo-sexies-a-incidents.log node docs/audit/mission-04-sexies-a/scripts/capturer.mjs parcours lot=incidents
docker stop dispo-sexies-a-incidents
docker stop dispo-sexies-a-audit
```

Les deux fichiers `audit_settings.py` et `audit_urls.py` sont transmis en mémoire. Seul le mode `incidents` les charge. Ils provoquent une exception dans une route réservée à l’audit et appellent la réponse 503 existante. Ils ne sont jamais intégrés aux URL du projet.

## Reconstruction et vérification de la galerie

`publier.py` agrège sources d’inventaire et résultats de mesures, vérifie les liens et dimensions PNG, déduplique les binaires identiques et reconstitue inventaires, contrôles et données chargées par la galerie. Un PNG orphelin signale par exemple un état capturé lors d’une campagne différente. La table `donnees/captures-partagees.json` conserve le rattachement initial des doublons.

```bash
python3 docs/audit/mission-04-sexies-a/scripts/publier.py
node docs/audit/mission-04-sexies-a/scripts/verifier-galerie.mjs
```

Pour le test HTTP, démarrer le serveur de [consultation locale](CONSULTATION.md), puis lancer depuis une autre fenêtre

```bash
node docs/audit/mission-04-sexies-a/scripts/verifier-galerie.mjs http
```

## Suites existantes

```bash
docker run --rm --name dispo-sexies-a-tests --pull never --network none \
  --tmpfs /data:rw,mode=1777 \
  -e DJANGO_SECRET_KEY=cle-exclusivement-fictive-diSPo-sexies-a-tests \
  -e DISPO_DOMAIN=localhost --entrypoint sh \
  dispo-local-web:mission-04-quinquies-c4bis-final \
  -ec 'python manage.py collectstatic --noinput --verbosity 0 && python manage.py test planning --verbosity 1 --failfast'

node --experimental-test-isolation=none --test app/planning/tests_js/*.test.js
```

Comparer `reference-avant.txt` et `reference-apres.txt` avec `diff -u` après arrêt des conteneurs d’audit. Les chemins déclarés par `fichiers.tsv` permettent de contrôler ensuite l’export de la galerie. Ce protocole ne lit pas la base de recette.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
