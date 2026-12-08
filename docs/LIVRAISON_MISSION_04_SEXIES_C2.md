# Mission 04 sexies C2 — Structure et navigation de diSPo

## État à la clôture

- Branche `fonctionnalite/profils-agents`, HEAD `cc82ecbb1fbbb48c48be8d002dba0a3eb840834d`. Arbre et index propres au départ. Empreinte de mission conforme.
- Références lues. Les routes et droits actuels ont été comparés aux conventions B08 et au constat de double surlignage de l’audit A.
- Mission intégralement validée par le responsable le 8 décembre 2026. Mise en recette locale réussie. Aucun correctif nécessaire.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Inventaire initial

| Accès | Garde côté serveur et structure retenue |
| --- | --- |
| Disponibilités et copie | Profil opérationnel. La racine existe déjà et correspond à Mes disponibilités. |
| Planning collectif | Profil opérationnel ou statut administratif autorisé par le contrôle existant. |
| Annuaire et gestion individuelle | Annuaire selon le périmètre opérationnel ou les droits de lecture du catalogue. Création et actions vérifiées individuellement. Les actions de gestion partent de l’annuaire et de la fiche existante. |
| Mon profil, demandes personnelles, sécurité | Compte connecté. Demandes personnelles si profil ou historique visible. Sécurité du compte dans la rubrique existante. |
| Demandes à traiter | Natures et opérations dérivées des droits effectifs. Compteur existant des dossiers en attente dans ce périmètre. |
| Référentiels | Habilitation propre à chaque catalogue. Point d’entrée vers le premier catalogue accessible et accès aux autres via des onglets. |
| Matrices de fonctions et qualifications | Habilitations de gestion par domaine. Onglets existants conservés. |
| Habilitations | Administration Dispo, avec les gardes des vues et onglets existants. |
| Import, export et journal | Habilitations distinctes et prérequis effectifs. Les destinations existantes restent accessibles directement. |
| Menu | Nouvelle page authentifiée de navigation sans écriture métier. |

Le catalogue de navigation associe un nom de route Django exact à un
groupe. Le menu PC, la barre et la page Menu reçoivent des projections
des mêmes destinations autorisées. Le contexte de fiche issu d’une
matrice est conservé à partir du retour déjà contrôlé par le serveur.

## Intégration

La structure commune et le catalogue sont raccordés aux vues existantes.
La barre transitoire propose **Planning / Mes dispos / Menu** selon les
droits. Pour les comptes sans planning ni disponibilités, elle propose
Menu. La page Menu présente les familles Centre et Gestion accessibles.
Les compteurs existants alimentent les signaux de demande en attente sur
le lien de gestion, dans l’en-tête et sur Menu. La consultation conserve
le signal tant que le compteur le justifie.

Le mode compact et l’apparence utilisent deux préférences locales
indépendantes. Le menu personnel utilise un élément natif `details`
et le sélecteur C1. Les retours de fiche validés par les vues alimentent
le fil d’Ariane et le retour mobile. Les formulaires autonomes de
disponibilité utilisent la structure commune. La copie en iframe garde
son gabarit intégré. Les gardes de saisie existantes s’appliquent aux
nouveaux liens de navigation.

Premier jalon de tests. `collectstatic`, `check`, migrations à blanc
et 10 tests ciblés conformes, dont la mesure SQL existante à 15 et 100
agents. Les 27 tests JavaScript applicatifs ont réussi. La première
suite globale a détecté un nom de variable de gabarit commun à un
identifiant de confirmation et au thème. Le menu personnel utilise
désormais l’identifiant par défaut du sélecteur. La suite globale et
Firefox ont ensuite été rejoués avec succès.

Deuxième jalon. 1 016 tests Django recensés, 981 réussis et 35
ignorés. Firefox 161.0 a validé 120 rendus aux quatre formats et deux
thèmes. Les contrôles ciblés ont vérifié le paysage 844 × 390, le zoom
de texte à 125 % à hauteur réduite, la persistance des préférences,
le retour du focus, le refus de quitter un formulaire modifié et le
parcours sans JavaScript. Un dernier ajustement fait revenir
l’édition d’un référentiel vers son propre catalogue et reprend les
liens de retour déjà fournis par les vues d’habilitation.

## Réutilisation

- `planning/navigation.py` regroupe le catalogue, les familles, les
  routes secondaires et l’ordre de la barre mobile. Le processeur de
  contexte lui transmet les habilitations effectives déjà chargées,
  les droits de gestion disponibles et le compteur existant. Les
  entrées sont construites une fois par rendu. Pour un compte sans
  profil, une recherche d’existence vérifie l’accès à l’historique
  personnel. Les liens ne remplacent aucun contrôle des vues.
- `planning/templatetags/navigation_dispo.py` résout le parcours actif
  et le fil d’Ariane à partir du nom Django exact et des retours
  contextuels produits par les vues. Les onglets de référentiels,
  matrices et habilitations ont leur propre sélection. Le détail
  administratif d’une demande active **Demandes à traiter**, le
  parcours personnel **Mon profil**. Sur les écrans hors des onglets
  opérationnels, la barre mobile active **Menu**. La page Menu est
  accessible sur ordinateur par son URL et ne sélectionne aucun lien
  latéral.
- `base.html` compose les régions communes. `_navigation.html` et
  `_lien_navigation.html` partagent le rendu des liens, `_marque.html`
  utilise le logo configurable ou le repli générique de C1, et
  `_menu_personnel.html` rend le profil, l’historique accessible, la
  sécurité, l’apparence et la déconnexion POST avec CSRF. Les
  préférences de notifications attendent leur mission dédiée.
- `navigation.css` utilise les couleurs, dimensions interactives et
  niveaux de C1. La barre réserve sa hauteur dans le document et
  les commandes de lot sont positionnées au-dessus. Le code tient
  compte des zones sûres et préserve le mode mobile en paysage.
  L’état ouvert de la navigation latérale est le repli sans
  JavaScript. Le menu personnel reste une commande native et la
  barre continue d’utiliser des liens HTML.
- Les futures vues **Accueil** et **Couverture** pourront être
  ajoutées à la famille Quotidien et à `BARRE_MOBILE` avec leurs
  conditions de visibilité. La racine actuelle reste accessible
  par **Mes dispos**. Les commandes de gestion d’agents restent
  dans l’annuaire et les fiches. Aucun nouveau tableau de bord
  de gestion ou de couverture n’est introduit.

La revue des captures a repéré un retour redondant sur l’annuaire.
Le fil d’Ariane ignore désormais le paramètre de retour qui sert à
construire les liens vers les fiches dans cette page. Des assertions
Django et Firefox couvrent cette distinction.

## Recette humaine du 8 décembre 2026

Le responsable valide la mission C2 avec **19 contrôles conformes
sur 19**, sans remarque ni anomalie. Aucun correctif nécessaire.

| Périmètre | Résultat | Contrôles |
| --- | --- | --- |
| Navigation sur PC | 6/6 | Menus par familles, menu latéral ouvert et rétracté, persistance du mode compact après actualisation, fil d’Ariane et retours contextuels, une seule entrée principale active, menu personnel et sélection du thème. |
| Navigation sur smartphone physique | 7/7 | Barre inférieure permanente, page Menu et accès administratifs, en-tête contextuel et menu personnel, portrait et paysage, saisie et boutons accessibles avec le clavier virtuel, barre de validation accessible avec un lot préparé, aucune superposition gênante ni débordement global. |
| Permissions et protections | 6/6 | Menus autorisés pour l’agent simple et le compte à habilitations limitées, distinction entre Mes demandes et Demandes à traiter, signal des demandes en attente selon les droits, saisie conservée si le départ est refusé, déconnexion et reconnexion fonctionnelles. |

La composition transitoire **Planning / Mes dispos / Menu** est
acceptée. **Accueil** et **Couverture** rejoindront la barre lors
de leurs missions respectives.

## Image standard et mise en recette locale

L’image standard construite avec le Dockerfile habituel sous le
tag `dispo-local-web:mission-04-sexies-c2` est associée à
`dispo-local-web:latest`. L’inspection en lecture seule confirme que
les deux tags et le conteneur actif `dispo-local-web-1` correspondent
à l’ID `sha256:57655cec489b9ab35d67b0833eade17ad2ac96d50581fccdd5cd0216a1dc8906`.
Le conteneur est en cours d’exécution avec ces deux montages.

| Destination | Montage | Mode |
| --- | --- | --- |
| `/data` | Volume existant `dispo-local_dispo_data` | Lecture et écriture |
| `/branding` | Montage de type bind | Lecture seule |

La validation de l’image standard compte 1 016 tests Django recensés,
981 réussis et 35 ignorés, sans échec, en 66,926 s.
`check`, `collectstatic` et le contrôle des migrations ont réussi.

La sauvegarde préventive a été réalisée et vérifiée dans
`<sauvegardes-locales>/avant-sexies-c2-<horodatage>`. Intégrité
SQLite conforme, 33 tables et 51 migrations. L’archive des données
complémentaires et les empreintes SHA256 sont conformes.

## Reproduction de la validation isolée

Sur AsthePC, le Dockerfile de validation prend pour base
`dispo-local-web:mission-04-sexies-c1`, d’ID
`sha256:0ede6359c066777cb7a11b3ad3a4d8be4f3270c3ea52c6bc64465f6ebb5a213e`.
La construction avec `app/` comme contexte, `--network none` et
`--pull=false` produit le tag local
`dispo-local-web:mission-04-sexies-c2-validation`.

```dockerfile
FROM dispo-local-web:mission-04-sexies-c1
COPY --chown=dispo:dispo . /validation
WORKDIR /validation
```

Le conteneur Django utilise un réseau désactivé et des tmpfs
`/data` et `/validation/staticfiles` en mode 1777, avec une clé fictive.

```bash
python manage.py collectstatic --noinput --verbosity 0
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test planning.test_navigation planning.test_requetes_habilitations \
  planning.test_referentiels_agents.ReferentielsAgentsTests.test_navigation_permissions_distinctes_et_csrf
python manage.py test planning --verbosity 1 --failfast
```

Le conteneur navigateur utilise les mêmes tmpfs. Gunicorn écoute
sur le port 8000, publié sur `127.0.0.1:18463`, avec
`DISPO_DOMAIN=localhost:18463`, `DJANGO_HTTPS=false` et
`DJANGO_DEBUG=false`. Après les migrations sur base vide,
l’initialisation et la collecte des fichiers, le
[peuplement de l’audit A](audit/mission-04-sexies-a/scripts/peupler.py)
alimente le scénario fictif via `manage.py shell`. Rediriger la
sortie du conteneur vers `/tmp/dispo-sexies-c2-serveur.log`.
Depuis l’hôte, exécuter avec Node.js 22 et Firefox.

```bash
node --experimental-test-isolation=none --test app/planning/tests_js/*.test.js
node docs/verification/mission-04-sexies-c2.mjs /tmp/dispo-sexies-c2-captures
node docs/verification/mission-04-sexies-c2.mjs --sans-js
```

## Résultats de la validation technique isolée

| Vérification | Résultat |
| --- | --- |
| Django `collectstatic`, `check`, migrations à blanc | Ressources collectées et servies par WhiteNoise. Aucun problème Django ni migration à générer. |
| Django ciblé | 10 réussites. Visibilité selon les habilitations, accès directs refusés, états actifs, retours contextuels, copie autonome et intégrée, POST de déconnexion avec CSRF. Les plafonds SQL existants à 15 et 100 agents restent respectés. |
| Django standard | 1 016 tests recensés, 981 réussis, 35 ignorés, zéro échec en 66,572 s. |
| JavaScript applicatif | 27 réussites, zéro échec ou test ignoré. |
| Firefox 161.0 | 120 rendus sur 15 scénarios à 1440 × 900, 1920 × 1080, 390 × 844 et 320 × 740, en clair et sombre. Zéro débordement horizontal global, zéro erreur JavaScript, zéro requête HTTP externe. |
| Firefox ciblé | À 844 × 390 en paysage, la barre mobile reste visible. À 390 × 430 et 125 % de taille de texte, le bouton du formulaire reste accessible. Persistance du mode compact et du thème, Échap et retour du focus, maintien de la saisie après refus de quitter, repères actifs, signal visible en mode compact, lot au-dessus de la barre mobile, défilement interne des matrices, parcours Menu et sécurité sans JavaScript. |

### Captures représentatives

- [Annuaire à 1440 en clair](captures/mission-04-sexies-c2/annuaire-1440-light.png) et [détail administratif d’une demande à 1440 en sombre](captures/mission-04-sexies-c2/demandes-1440-dark.png).
- [Arrivée de l’agent à 390 en clair](captures/mission-04-sexies-c2/accueil-390-light.png) et [Menu d’un gestionnaire à 390 en sombre](captures/mission-04-sexies-c2/menu_gestion-390-dark.png).
- [Qualifications à 1920 en clair](captures/mission-04-sexies-c2/qualifications-1920-light.png) et [habilitations à 320 en sombre](captures/mission-04-sexies-c2/habilitations-320-dark.png).

### Limites et intégrité

- Les dimensions Firefox sont simulées. Les contrôles sur smartphone
  physique, dont le clavier virtuel et l’accès à la barre de validation,
  sont consignés dans la recette humaine.
- La suite SQLite sur fichier est restée hors périmètre. Les modèles,
  transactions et protections de concurrence côté serveur sont
  inchangés. Les modifications de protection portent sur la
  navigation et la saisie dans le navigateur.
- Le HEAD et l’index sont restés identiques au relevé initial.
  `git diff --check` et `git diff --cached --check` sont conformes.
  Les 759 captures de l’audit A sont identiques par contrôle SHA256.
  A, B08 et le rapport de clôture C1 sont préservés.
- Pendant la validation isolée, `latest` et le conteneur actif
  utilisaient encore C1. Les deux conteneurs de validation C2
  ont été retirés. L’image isolée avait pour ID
  `sha256:870ed2123856fc526c7a351304a419de438f930e99840dcc04cd9644508ade79`.
  L’image standard active est détaillée dans la section de mise en recette.

## Point de reprise

La branche `fonctionnalite/profils-agents` reste au HEAD
`cc82ecbb1fbbb48c48be8d002dba0a3eb840834d`. Les fichiers C2
validés sont dans l’arbre de travail, avec un index vide. La clôture
documentaire est terminée. Une éventuelle préparation Git de C2
relève d’une autorisation distincte. C3 reste à engager sur demande
explicite du responsable.
