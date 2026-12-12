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

Créer une branche dédiée à chaque évolution.

Privilégier les modifications ciblées et documentées.

Ajouter des tests pour les nouvelles fonctionnalités
et les corrections importantes.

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

## Intelligence artificielle

L'utilisation d'outils d'assistance par intelligence
artificielle est autorisée.

Les contributions doivent néanmoins être comprises,
relues et testées par leur auteur humain.

## Licence

Les contributions destinées à intégrer Dispo sont
proposées sous la licence AGPL-3.0 du projet.
