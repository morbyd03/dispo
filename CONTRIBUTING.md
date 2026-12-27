# Contribuer à Dispo

Les contributions sont les bienvenues.

Dispo est développé en collaboration avec ChatGPT (OpenAI) et Codex,
sous la responsabilité humaine de son mainteneur.

## Proposer une amélioration

Les propositions peuvent concerner :

- Les fonctionnalités.
- L'ergonomie.
- La sécurité.
- Les performances.
- La documentation.
- Les tests automatisés.
- La compatibilité avec différents environnements.

## Développement

Travailler sur `developpement`, ou sur une branche `fonctionnalite/<lot>`
lorsque le chantier le justifie (voir ci-dessous).

Privilégier les modifications ciblées et documentées.

Ajouter des tests pour les nouvelles fonctionnalités
et les corrections importantes.

## Branches et synchronisation

| Branche | Rôle |
|---|---|
| `main` | Versions officielles stables. Branche par défaut. |
| `developpement` | Intégration courante. |
| `fonctionnalite/<lot>` | Branche temporaire d’un chantier qui demande une isolation ou plusieurs séances. Conservée ensuite comme branche historique. |

Règles :

- Synchroniser au début de chaque séance.
- Committer aux points de stabilité validés, en français.
- Pousser régulièrement, notamment en fin de séance et avant un
  changement de poste. Toujours pousser une branche nommée :
  `git push origin <branche>`.
- Intégrer un lot dans `developpement` après sa validation, et
  `developpement` dans `main` à la publication d’une version.
- Préserver la traçabilité : fusion ou avance rapide, sans squash
  systématique.
- Jamais de push forcé, de `push --all` ni de `push --mirror`. `main` et
  `developpement` sont protégées contre le push forcé et la suppression.
- Ne jamais envoyer de références privées, de données réelles, de
  secrets, de sauvegardes ni de configuration locale (`.env`,
  `docker-compose.override.yml`).
- En cas de développements parallèles, se coordonner avant de modifier
  le socle commun (thème, composants, gabarits et services partagés) ou
  d’ajouter une migration. Après chaque intégration, vérifier
  l’enchaînement des migrations avec `makemigrations --check`.

### Première installation sur un autre poste

```sh
git clone https://github.com/morbyd03/dispo.git ~/Projets/dispo
cd ~/Projets/dispo
git switch developpement
git config user.email <adresse noreply GitHub>
cp .env.example .env
```

Compléter `.env` sur ce poste uniquement, puis suivre le
[guide d’installation](docs/INSTALLATION.md) avec un administrateur fictif.

### Reprise d’une branche existante

```sh
git status
git fetch origin
git switch <branche>
git pull --ff-only
```

`git switch` crée la branche locale de suivi si elle n’existe que sur
GitHub. Si `git pull --ff-only` échoue, les historiques ont divergé :
s’arrêter et analyser, sans forcer.

### Fin de séance et changement de poste

1. `git status` : committer le point de stabilité atteint. Le travail
   non commité et les fichiers non suivis restent sur le poste.
2. `git push origin <branche>`.
3. `git status -sb` ne doit plus signaler de commit en avance.

### Données fictives

Les bases de développement ne passent jamais par Git. Sur un nouveau
poste, partir d’une base vide (installation), puis générer un jeu fictif
reproductible avec `generer_disponibilites_fictives` dans un conteneur
isolé. [Jeux fictifs B4](docs/LIVRAISON_MISSION_05_B4.md#générer-et-réutiliser-un-jeu)
Une base fictive peut aussi être transférée par
[sauvegarde et restauration](docs/SAUVEGARDES.md), sur un support privé.

### Sauvegarde du code et des données

- **Code** : Git et GitHub. Seuls les commits poussés sont sauvegardés ;
  le travail non commité, les fichiers non suivis et les références
  locales ne le sont pas.
- **Données applicatives** : base SQLite et photos du volume Docker,
  sauvegardées par `scripts/backup.sh` dans un dossier privé, jamais
  dans le dépôt. La configuration locale se conserve de la même façon,
  à part.

## Validation globale

Pendant le développement, exécuter les tests ciblés sur le changement.
Avant de clôturer une livraison, valider la suite Django standard et la
suite avec `config.settings_concurrence`. Cette seconde configuration
utilise le chemin `/data/test_concurrence.sqlite3` attendu par les
scénarios de concurrence. Entre deux validations de livraison, garder
les vérifications centrées sur les changements en cours.

Définir `IMAGE_DISPO_VALIDATION` avec l’image correspondant aux sources
à valider. Exécuter les suites dans un conteneur éphémère avec `/data`
en mémoire et des données fictives.

```sh
docker run --rm --pull never --network none --tmpfs /data:rw,mode=1777 \
    -e DJANGO_SECRET_KEY=cle-fictive-reservee-aux-tests-dispo \
    -e DISPO_DOMAIN=localhost --entrypoint sh "$IMAGE_DISPO_VALIDATION" \
    -c 'python manage.py collectstatic --noinput --verbosity 0 &&
        python manage.py test planning --noinput &&
        python manage.py test planning --settings=config.settings_concurrence --noinput'
```

Consigner séparément les réussites, les échecs et les tests ignorés.

Méthode de validation de toutes les missions (décidée le
27 décembre 2026) :

- pendant le développement, tests automatisés ciblés et, pour les
  interfaces, contrôles visuels sur ordinateur et smartphone émulé ;
- captures pertinentes de l’interface intégrée, dans les deux thèmes si
  pertinent, pour une revue visuelle rapide ;
- pas de multiplication des recettes humaines intermédiaires ;
- observations ergonomiques mineures regroupées pour l’harmonisation
  finale ;
- correction immédiate des anomalies bloquantes, métier ou susceptibles
  de compromettre les étapes suivantes ;
- suites globales et recette humaine complète réservées à la clôture de
  la mission ;
- recette physique intermédiaire uniquement pour un risque concret, non
  couvert par les tests automatisés et conditionnant la suite du
  développement ;
- points de contrôle Git et traçabilité documentaire maintenus.

## Confidentialité

Ne jamais publier :

- Des informations personnelles concernant les agents.
- Des disponibilités opérationnelles réelles.
- Des bases de données.
- Des sauvegardes.
- Des mots de passe ou des clés secrètes.
- Des fichiers de configuration privés.
- Des logos personnels sans autorisation.

Utiliser uniquement des données fictives pour les tests.

### Documents destinés au dépôt public

Le dépôt est public. Tout fichier suivi, toute capture et tout message de
commit deviennent publics au premier envoi, sans retour possible.

Ne pas inscrire :

- Les adresses du réseau local, les noms d’hôtes internes et les adresses
  privées des postes ou serveurs.
- Le système, les ports, les réseaux internes, la configuration du proxy
  et les essais DNS des serveurs d’hébergement.
- Les chemins personnels absolus (`/home/<utilisateur>/…`).
- L’emplacement et les noms précis des sauvegardes locales, y compris
  horodatages et suffixes aléatoires.
- Les secrets, jetons, mots de passe, le contenu de `.env` et des
  surcharges locales.
- Les données personnelles réelles.

Utiliser à la place :

- Des chemins relatifs au dépôt, ou `~/Projets/dispo` pour le dépôt de
  développement.
- `<sauvegardes-locales>/<étape>-<horodatage>` pour une sauvegarde.
- Les adresses réservées à la documentation : `192.0.2.0/24`,
  `198.51.100.0/24`, `203.0.113.0/24` (RFC 5737) et `2001:db8::/32`
  (RFC 3849).
- Les domaines réservés : `example.com`, `example.test`, `.invalid`
  (RFC 2606).
- Les numéros réservés par l’Arcep aux œuvres de fiction : racines
  01 99 00, 02 61 91, 03 53 01, 04 65 71, 05 36 49 et 06 39 98 (plan
  national de numérotation, décision n° 2025-2215). Pour un
  exemple international, la plage américaine 555-0100 à 555-0199.
- Des noms manifestement fictifs.

Ne sont pas confidentiels : les informations générales sur le centre, la
commune de première mise en service et le domaine public de préproduction.

Avant chaque envoi vers GitHub :

1. Rechercher ces informations dans les commits non publiés
   (`git log -p origin/<branche>..HEAD`) et dans leurs messages.
2. Relire les captures ajoutées : données fictives, aucune adresse
   privée dans une barre d’adresse ou une page d’erreur.
3. En cas de découverte, ne jamais réécrire l’historique déjà publié.
   Un historique non publié peut être neutralisé après accord du
   responsable, avec sauvegarde préalable et table de correspondance des
   SHA. Un secret publié est révoqué et remplacé, pas seulement retiré.

## Réutilisation

Réutiliser avant de créer, étendre avant de dupliquer. Vérifier les
composants, gabarits et services existants avant toute création, et
leurs consommateurs avant toute évolution.
[Bibliothèque commune et réutilisation](docs/ARCHITECTURE.md#bibliothèque-commune-et-réutilisation)

## Intelligence artificielle

L'utilisation d'outils d'assistance par intelligence
artificielle est autorisée.

Les contributions doivent néanmoins être comprises,
relues et testées par leur auteur humain.

## Licence

Les contributions destinées à intégrer Dispo sont
proposées sous la licence AGPL-3.0 du projet.
