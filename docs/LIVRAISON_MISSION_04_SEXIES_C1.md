# Mission 04 sexies C1 — Fondations graphiques de diSPo

## État à la clôture

- Branche `fonctionnalite/profils-agents`, HEAD `0fb991dd2ef1fcf2fffc6d825a4df41c95c5348f`. Arbre et index propres au départ. Empreinte du cahier des charges conforme.
- Références lues, décisions B-R01 à B-R10 reprises. Inventaire de l’audit A rapproché des gabarits et ressources actuels. 759 PNG d’audit présents au départ.
- Mission intégralement validée par le responsable le 8 décembre 2026. Mise en recette locale réussie. Aucun correctif nécessaire.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Inventaire et choix d’intégration

| Source | Rôle et choix C1 |
| --- | --- |
| `planning/base.html` | Structure authentifiée et navigation actuelle à 800 px. Le contenu utilise la largeur disponible. Les commandes et habilitations sont celles du gabarit existant. |
| `planning/_theme_head.html` | Entrée des styles et du thème pour le site connecté et les pages autonomes de connexion, récupération et disponibilités. Le gabarit d’erreur possédait un mécanisme distinct. |
| `theme.css` | Palette, variables historiques, bandeau, grades et statuts. Point d’entrée unique du socle. |
| `gestion_agents.css`, `profil.css` | Styles partagés des formulaires, tableaux, fiches, demandes et journal. Reprise des fondations en conservant les classes et crochets existants. |
| `annuaire.css`, `fiche_agent.css`, `qualifications_collectives.css`, `habilitations.css`, `referentiels.css` | Adaptations spécifiques, paliers de 520 à 1 200 px et règles pour pointeur grossier. Défilement interne et figement propres aux matrices. |
| Gabarits historiques | Styles intégrés pour planning, FullCalendar et copie, import/export, compte et récupération. FullCalendar et Django Admin ont leurs propres composants. |
| Ressources statiques | Logo configurable, galons SVG, glyphes, icônes de calendrier et de thème. Inter et Lucide proviennent de B08. Django résout les ressources via `static`, WhiteNoise les distribue après `collectstatic`. |
| Scripts | Le thème utilise `dispo-theme` dans le stockage local. Les scripts de recherche, navigation, matrices et sécurisation de la saisie restent indépendants. Le script de thème devient une ressource locale chargée avant les styles. |

## Intégration du socle

La palette, les dimensions C2 et les primitives sont en place dans
`planning/css/theme.css`. Le sélecteur commun conserve les choix
existants `light` et `dark`. Le mode système enlève la clé locale
et CSS suit le système, y compris sans JavaScript. Les variantes de
largeur sont raccordées aux conteneurs partagés. Inter, le sprite
Lucide et leurs licences sont copiés à l’identique depuis B08.
La validation technique initiale a détecté puis vérifié la
correction du tiroir mobile.
L’icône d’ouverture ou de fermeture suit `aria-expanded`.
Le parcours clavier contrôle l’ouverture, la fermeture avec Échap
et la restitution du focus.

## Réutilisation

### Variables et conventions CSS

Les gabarits autonomes incluent `planning/_theme_head.html`. Les
gabarits connectés héritent de `planning/base.html`. L’inclusion
charge le script d’amorçage local avant la feuille commune. Les
ressources d’exécution sont dans `app/planning/static/planning/`.
WhiteNoise sert la police, le sprite, les styles et le script via
le manifeste de `collectstatic`.

| Famille | Variables ou classes |
| --- | --- |
| Identité P2 | `--accent`, `--primary`, `--primary-hover`, `--primary-text`, `--primary-soft`. Le fond du bouton principal garde un rouge P2 compatible avec son texte blanc. L’accent sombre utilise le rouge clair P2. |
| Surfaces et texte | `--bg`, `--surface`, `--surface-alt`, `--surface-hover`, `--text`, `--text-muted`, `--border`, `--bordure-controle`, `--focus`. `--input-bg` conserve le contrat historique des champs. |
| Densité C2 | `--espace-1` à `--espace-6` par pas de 4 px à taille de texte usuelle, `--espace-page`, `--rayon-controle`, `--radius`, `--shadow`. Hauteur cible de 38 px sur PC et de 44 px minimum à 800 px ou à pointeur grossier pour les contrôles du socle. |
| Typographie | Inter 100–900, pile système de secours et tailles en rem. Corps 15 px, titres 24 px, sections 18 px et texte secondaire 13 px à 100 %. `dispo-chiffres` et les cellules de tableau utilisent des chiffres tabulaires. |
| Actions | `dispo-bouton` avec `dispo-bouton-principal`, `dispo-bouton-positif`, `dispo-bouton-danger` ou `dispo-bouton-neutre`. La base est secondaire. `dispo-bouton-icone` fixe la cible minimale d’une commande à icône. Utiliser l’attribut natif `disabled` pour un bouton indisponible. |
| Champs et surfaces | `dispo-champ`, `dispo-aide`, `dispo-erreur-champ`, `dispo-surface`, `dispo-separateur`. Associer libellés, aides et erreurs au champ par `for`, `aria-describedby` et `aria-invalid` selon le cas. |
| Messages et étiquettes | `dispo-message` ou `dispo-etiquette` avec `dispo-ton-succes`, `dispo-ton-info`, `dispo-ton-alerte` ou `dispo-ton-erreur`. Garder un texte explicite et un rôle d’annonce adapté au contexte. |
| Largeur et défilement | `dispo-page` pour toute la largeur utile, `dispo-lecture` pour le texte courant, `dispo-formulaire` pour une saisie individuelle, `dispo-operationnel` pour réduire les marges d’une surface de données, `dispo-defilement` pour un tableau qui dépasse. Les fiches gardent leur plafonnement et les matrices leur figement et leur cadre de défilement. |
| Superposition | `--niveau-menu-fond`, `--niveau-menu`, `--niveau-barre-mobile` et `--niveau-preproduction` conservent l’ordre existant. Les dialogues natifs restent dans la couche supérieure du navigateur. |

Les états administratifs conservent leurs classes et leur vocabulaire.
Ils peuvent employer une tonalité sémantique comme support visuel.
Les couleurs des déclarations restent issues de la configuration,
transmise par `--couleur-statut` ou par FullCalendar. Les futures
couleurs de couverture relèvent des missions opérationnelles.

### Icônes et apparence

`_icone.html` rend un symbole local avec une taille commune, un trait
hérité de la couleur du texte et les attributs décoratifs
`aria-hidden` et `focusable`. Utiliser un identifiant présent dans
le sprite. Donner le nom à l’action par son texte ou son
`aria-label`. Les fichiers et notices Inter et Lucide sont repris
octet pour octet de B08. [Composants tiers](../THIRD_PARTY_NOTICES.md)

```django
<button type="submit" class="dispo-bouton dispo-bouton-principal">
    {% include "planning/_icone.html" with nom="check" only %}
    Enregistrer
</button>

<main class="dispo-page">
    <article class="dispo-surface dispo-lecture">
        …
    </article>
    <div class="dispo-defilement" tabindex="0" role="region" aria-label="Résultats">
        …
    </div>
</main>
```

Le choix d’apparence reste propre à l’origine et à l’appareil.
`dispo-theme` contient `light` ou `dark`. Une valeur absente ou
inconnue active le système. En mode système, `color-scheme` et
`light-dark()` résolvent la palette avec la préférence courante, y
compris quand elle change pendant la consultation. Sans JavaScript,
la page suit le système et le réglage masqué est remplacé par le
libellé « Thème du système ». Un navigateur qui bloque le stockage
conserve le choix pour la page courante. L’événement de stockage
resynchronise les sélecteurs des autres onglets. Ce mécanisme
n’utilise aucune règle CSP supplémentaire.

Le sélecteur peut être repris dans le menu personnel avec
`{% include "planning/_bouton_theme.html" with identifiant="theme-compte" only %}`.
Choisir un identifiant unique dans la page. Le nom historique
`dispo-theme-toggle` désigne le sélecteur à son emplacement actuel.

### Compatibilités transitoires

Les classes partagées `interface-agents`, `bouton-agents`,
`carte-interface-agents`, `profil-message` et les conteneurs de
tableaux réutilisent les règles du socle. Les styles spécifiques
de fiche, de matrice, de compte, de référentiels et de calendrier
gardent leurs règles métier et responsive. L’interface Django Admin
utilise ses propres ressources. La palette du socle repose sur
`color-scheme` et `light-dark()`, à vérifier sur les versions de
navigateurs retenues pour la recette physique.

C2 raccordera la navigation et le menu personnel aux conventions
validées. C3 reprendra les panneaux, dialogues, onglets et filtres.
D harmonisera les pages et réduira les derniers styles locaux.
Les écrans opérationnels futurs reprennent les références 05, 06,
08 et 09 au moment de leur réalisation.

## Recette humaine du 8 décembre 2026

Le responsable valide la mission C1 avec **15 contrôles conformes
sur 15**, sans remarque ni anomalie. Aucun correctif nécessaire.

| Périmètre | Résultat | Contrôles |
| --- | --- | --- |
| Apparence générale sur PC | 6/6 | Palette et typographie, thèmes clair, sombre et système, persistance du thème et exploitation de la largeur. |
| Interfaces existantes | 5/5 | Annuaire et fiches, matrices de qualifications et de fonctions, matrices d’habilitations, demandes et journal, couleurs métier du planning et des disponibilités. |
| Smartphone physique | 4/4 | Thèmes clair et sombre, mode système, lisibilité et commandes tactiles, défilement des matrices et absence de débordement global. |

## Image standard et mise en recette locale

L’image standard construite avec le Dockerfile habituel sous le tag
`dispo-local-web:mission-04-sexies-c1` est active dans
`dispo-local-web-1` et associée au tag `latest`. Son ID est
`sha256:0ede6359c066777cb7a11b3ad3a4d8be4f3270c3ea52c6bc64465f6ebb5a213e`.
Le volume existant `dispo-local_dispo_data` a été préservé.

Sur cette image, la suite standard Django a recensé 1 011 tests,
dont 976 réussis et 35 ignorés, sans échec, en 65,565 s.
`check`, `collectstatic` et le contrôle des migrations ont réussi.

La sauvegarde préventive a été réalisée et vérifiée. Le contrôle
d’intégrité SQLite est conforme, avec 33 tables et 51 migrations.
L’archive des données complémentaires et les empreintes SHA256
ont été vérifiées et sont conformes.

## Validation technique initiale en environnement isolé

| Contrôle | Résultat |
| --- | --- |
| Python 3.13, dépendances verrouillées de l’image locale C4-bis | Construction isolée sous `dispo-local-web:mission-04-sexies-c1-validation`, avec les sources C1 dans `/validation`. |
| Django `collectstatic`, `check`, `makemigrations --check --dry-run` | Collecte réussie avec les six fichiers contrôlés, aucune anomalie remontée, aucune migration à générer. |
| Django ciblé | 4 réussites, dont trois pour le socle et une pour les habilitations et le CSRF du référentiel. |
| Django standard `test planning --verbosity 1 --failfast` | 1 011 recensés, 976 réussis, 35 ignorés, zéro échec. La passe finale a duré 65,987 s. |
| JavaScript | 27 réussites, dont trois nouveaux tests de thème, zéro échec ou test ignoré. |
| Firefox 161.0 sur serveur Gunicorn et WhiteNoise | 104 rendus sur 13 écrans, en clair et sombre, à 1440 × 900, 1920 × 1080, 390 × 844 et 320 × 740. Zéro débordement horizontal global, zéro erreur JavaScript, zéro requête HTTP externe. |
| Contrôles Firefox ciblés | Palette système en direct, préférence forcée et conservée au rechargement, police Inter chargée, icône SVG visible, focus et cible du sélecteur au clavier, tiroir mobile, largeur disponible des surfaces administratives à 1920, défilement interne des deux matrices à 320. Repli sans JavaScript en clair et sombre, connexion et matrice à 320. |
| Intégrité | `git diff --check` et `git diff --cached --check` conformes. 759 PNG d’audit inchangés par comparaison SHA256. Galerie B08 et références A et B inchangées. |

Le jeu fictif de l’audit A alimente la connexion, la page d’arrivée
de l’agent (disponibilités personnelles), l’annuaire, une fiche de
collègue, le profil et l’apparence, les pages d’ajout et suppression
de disponibilité, le planning, la matrice des qualifications, celle
des habilitations, la liste et le détail des demandes et le journal.

### Captures Firefox

- [Connexion sombre à 390](captures/mission-04-sexies-c1/connexion-390-dark.png) et [arrivée de l’agent en clair à 1440](captures/mission-04-sexies-c1/accueil-1440-light.png).
- [Annuaire sombre à 390](captures/mission-04-sexies-c1/annuaire-390-dark.png) et [fiche sombre à 1440](captures/mission-04-sexies-c1/fiche-1440-dark.png).
- [Qualifications en clair à 1920](captures/mission-04-sexies-c1/qualifications-1920-light.png), [habilitations sombres à 320](captures/mission-04-sexies-c1/habilitations-320-dark.png) et [demandes en clair à 1440](captures/mission-04-sexies-c1/demandes-1440-light.png).

### Reproduction des contrôles

L’image de validation réutilise l’environnement Python de
`dispo-local-web:mission-04-quinquies-c4bis-final`, vérifié par son
ID `sha256:a6a337c33a5f5266a0461c1d01c42e3cb03049154671f14af3e13b769604156d`.
Le contexte est `app/`. Le Dockerfile de validation tient en trois
instructions.

```dockerfile
FROM dispo-local-web:mission-04-quinquies-c4bis-final
COPY --chown=dispo:dispo . /validation
WORKDIR /validation
```

Construire avec `docker build --network none --pull=false -f` en
donnant ce Dockerfile, le tag `dispo-local-web:mission-04-sexies-c1-validation`
et le contexte `app`. Dans le conteneur de tests, utiliser
`--rm --network none`, les tmpfs `/data` et `/validation/staticfiles`
avec `mode=1777`, une clé exclusivement fictive et le domaine
`localhost`. Exécuter les commandes suivantes.

```bash
python manage.py collectstatic --noinput --verbosity 0
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test planning.test_socle_graphique \
  planning.test_referentiels_agents.ReferentielsAgentsTests.test_navigation_permissions_distinctes_et_csrf
python manage.py test planning --verbosity 1 --failfast
```

Pour Firefox, démarrer un conteneur éphémère avec les mêmes tmpfs,
publier `127.0.0.1:18462:8000`, utiliser
`DISPO_DOMAIN=localhost:18462`, `DJANGO_HTTPS=false`,
`DJANGO_DEBUG=false` et faire écrire la sortie dans
`/tmp/dispo-sexies-c1-serveur.log`. Appliquer les migrations dans
la base vide puis lancer `initialiser_dispo`, `collectstatic`,
le [peuplement fictif](audit/mission-04-sexies-a/scripts/peupler.py)
via `manage.py shell`, et Gunicorn. Depuis l’hôte, exécuter les
contrôles suivants avec Node.js 22 et Firefox.

```bash
node --experimental-test-isolation=none --test app/planning/tests_js/*.test.js
node docs/verification/mission-04-sexies-c1.mjs /tmp/dispo-sexies-c1-captures
node docs/verification/mission-04-sexies-c1.mjs --sans-js
```

### Périmètre et limites

- La suite SQLite sur fichier est restée hors de cette validation.
  Le diff applicatif concerne uniquement les gabarits, CSS et scripts
  d’apparence. Les modèles, transactions, protocoles de confirmation,
  écritures et contrôles d’accès sont conservés.
- Les contrôles techniques initiaux ont utilisé les dépendances de
  l’image C4-bis et les tailles Firefox simulées. La validation de
  l’image standard et la recette physique C1 sont consignées ci-dessus.
  La dernière recette sur téléphone physique du correctif B08 relève
  de la clôture de la galerie.
- HEAD et index identiques au relevé initial. Aucun commit, push,
  merge, déploiement ou accès à Morbox. Les travaux C2 restent à
  engager sur instruction du responsable.
- Pendant la validation isolée, la recette locale utilisait encore
  C4-bis. Les deux conteneurs temporaires ont été retirés. L’image de
  validation C1 a pour ID
  `sha256:49fd259cd6783984694b1747cbade2c56fe562aad9d7cdfc0fa6a11ca3d1aa53`.

### Vérification documentaire de la licence Inter

La licence statique et son original B08 sont identiques octet pour
octet. La ligne 21 se termine dans les deux fichiers par un espace
ASCII après `embedded,`, avant le saut de ligne. L’empreinte SHA256
commune est
`5b9321a4298cfeb6b34354164a1c3afc3db114569984c502b9b35d988fd58c57`.
[Licence statique](../app/planning/static/planning/vendor/inter/Inter-OFL.txt) ·
[Original B08](design/mission-04-sexies-b/ressources/Inter-OFL.txt)
