# Mission 04 sexies C3 — Composants communs et ergonomie

## Clôture de C3 et du correctif R01

Le responsable a validé C3 à **52/52** et accepté le correctif
C3-R01. Le bilan humain cumulé est de **67 contrôles conformes
sur 68 prévus**, avec un contrôle non testé humainement, aucun
échec et aucune remarque restante.

| Recette humaine ciblée de R01 | Résultat |
| --- | --- |
| Ordinateur | 8/8 |
| Smartphone physique | 7/7 |
| Réduction des animations | Non testée humainement. Contrôle automatique réussi dans Firefox. |

### Image standard finale et recette locale

Le conteneur `dispo-local-web-1` est en cours d’exécution sur
`dispo-local-web:mission-04-sexies-c3-final`. Le relevé Docker en
lecture seule confirme que l’image active et `dispo-local-web:latest`
ont le même ID
`sha256:77ba646170bd1be57cd3d6b808611775d1c998e01b882460f399e905a4e8f355`.
Le volume nommé `dispo-local_dispo_data` est monté sur `/data`
en lecture et écriture. Le répertoire local `branding` est monté
sur `/branding` en lecture seule.

| Validation de l’image finale | Résultat |
| --- | --- |
| Django standard | 1 020 tests recensés, 985 réussis, 35 ignorés, aucun échec. |
| JavaScript | 31/31. |
| Django `check`, `collectstatic`, contrôle des migrations | Conformes. |

La suite SQLite sur fichier (1 019 réussites, un test ignoré sur
1 020), la réversibilité de la migration `0034` et les contrôles
de conservation des données réalisés avant R01 restent acquis.
Ces résultats sont repris dans cette clôture documentaire.

La prochaine mission est **04 sexies D**, consacrée à l’harmonisation
générale des interfaces existantes. Elle reste à engager sur
instruction du responsable.

## État au démarrage

Branche `fonctionnalite/profils-agents`, HEAD
`dbaa5819d43518965d965547d35a9985f08c0c44`. Arbre et index propres au
départ, empreinte du cahier des charges conforme. C1 et C2 constituent
les références applicatives. Les rapports de clôture, conventions B08,
composants concernés de la galerie et constats de l’audit A ont été lus.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

| Jalon | Sources existantes et intégration |
| --- | --- |
| C3.1 | Primitives C1, formulaires Django, protections de saisie C2, panneaux de fiche et dialogues natifs. Raccordement représentatif à l’annuaire et aux référentiels. |
| C3.2 | Recherche différée, fragments autorisés, filtres et tris métier, messages Django et onglets par liens. Mutualisation des états et commandes de consultation. |
| C3.3 | Lots et filtres des matrices existantes, stockage de session des opérations préparées, ordre officiel du serveur. Ajout d’une préférence d’affichage par compte indépendante des lots. |

Les validations techniques ont utilisé des données fictives et une image
dédiée. Aucun accès aux données ni aux sauvegardes de la recette C2.

## C3.1 · Actions, formulaires, panneaux et dialogues

Le panneau latéral d’ajout de l’annuaire et les confirmations simples
des référentiels réutilisent les formulaires et URL Django en place.
L’ouverture native bloque les interactions avec l’arrière-plan. Le
script garde les erreurs affichées, le focus et le contrôle de départ,
et empêche un deuxième envoi pendant la requête. Le téléphone dans la
fiche et l’édition des référentiels utilisent les champs partagés.
Les documents HTML autonomes restent accessibles sans JavaScript.
Les aperçus et confirmations complexes conservent leurs parcours.
Les résultats de la campagne isolée figurent dans ce rapport.

## C3.2 · Consultation, messages, onglets et filtres

Les vues raccordées partagent les messages sémantiques, le toast
refermable réservé aux succès simples, les onglets par liens et les
états vide ou filtré. L’annuaire et les matrices réutilisent le
chargement différé et affichent les filtres actifs avec retrait
individuel. La recherche des référentiels réutilise la clé de recherche
SQLite insensible aux accents et à la casse. Les matricules restent
des chaînes et les grades gardent le tri configuré. Le premier rendu
serveur et l’envoi manuel des filtres restent disponibles sans script.

## C3.3 · Matrices et préférences

Les poignées déplacent les nœuds complets du tableau, sur les cinq
matrices et dans les groupes officiels. Les identifiants de cellules,
les signatures de lot et les colonnes d’identification restent en
place. Les flèches et le panneau Réorganiser servent d’alternatives au
geste direct. Les fichiers de la mission contiennent l’API de
préférence et la migration `0034_preference_ordre_matrice`.
La campagne isolée doit vérifier Django, la migration réversible,
SQLite sur fichier et les parcours Firefox.

Premier relevé de validation. 23 tests ciblés Django, 985 réussites
sur 1 020 dans la suite globale standard et 29 tests JavaScript
réussis. La migration 0033 → 0034 → 0033 → 0034 a conservé l’intégrité
SQLite, les clés étrangères et l’empreinte métier sur la base fictive
de l’audit. Le repli sans JavaScript a été vérifié dans Firefox.
La première passe du panneau a mis en évidence le cas d’une erreur
générale sans champ invalide. Le panneau donne désormais le focus à
ce message. La campagne Firefox complète reste à rejouer.

Deuxième relevé. Firefox 161.0 a validé 64 rendus aux formats imposés,
les dialogues et la saisie après erreur, le tri et le retrait d’un
filtre, les catégories au clavier, une colonne au toucher simulé,
un lot conservé, deux contextes du même compte et l’isolation avec
un autre compte. La suite sur SQLite sur fichier a donné 1 019
réussites et un test ignoré sur 1 020. La dernière passe vérifie
également le traitement explicite d’une panne de sauvegarde.

## Composants et contrats

| Composant | Sources et emploi |
| --- | --- |
| Champs et actions | `planning/composants/champ.html`, `widget.html`, `erreurs_formulaire.html` et `actions_formulaire.html`. Le rendu prend un champ Django lié, rend les erreurs et aides près du contrôle et conserve les champs cachés et le CSRF dans le formulaire appelant. |
| Panneau et confirmation | `dialogue_distant.html` et `dialogues.js`. Les liens de l’annuaire et du catalogue pointent vers des pages autonomes. Le dialogue utilise les mêmes vues pour charger et envoyer le formulaire. Après un succès, le navigateur suit la destination prévue où le serveur affiche son message Django. Les erreurs restent dans le panneau avec la saisie et le focus. |
| Messages et états | `message.html`, `etat_liste.html` et `messages.js`. L’appel choisit explicitement les succès simples qui peuvent disparaître. Les autres messages restent dans le document avec un libellé et leur statut d’annonce. Les gestionnaires d’erreurs continuent d’utiliser leur gabarit commun C1. |
| Recherche, tri et filtres | `recherche_dynamique.js`, formulaires GET et fragments existants. La frappe est temporisée, les requêtes obsolètes sont annulées et l’URL reste la référence du contexte. Dans les matrices, le statut signale les sélections temporairement hors filtre. Les lots restent gérés par leurs scripts d’origine. |
| Profil F1 et pages F3 | Le téléphone dans la fiche utilise le champ et les actions communs. Les imports, décisions groupées et aperçus de lots conservent leurs étapes et protections. |
| Matrices | `ordre_matrices.js`, `matrices_dispo.py` et les inclusions de tableau. Les identifiants de groupe et de colonne relient en-têtes, cellules et groupes HTML. Le déplacement conserve les mêmes nœuds, ce qui préserve boutons, états, dates, saisies et signatures. Les barres de lot s’affichent dès la première modification dans les interfaces JavaScript. Le formulaire de secours reste disponible sans script. |

Un lien `data-ouvrir-dialogue="panneau"` ou
`data-ouvrir-dialogue="confirmation"` doit pointer vers la vraie page
du formulaire. Inclure `planning/composants/dialogue_distant.html` sur
la page appelante. Le formulaire source expose
`data-formulaire-dialogue`, sa véritable action de POST et sa
destination après validation dans `data-apres-dialogue`. Une URL de
secours et les protections du serveur restent nécessaires.

```django
{% url 'ajouter_agent' as url_ajout %}
<a href="{{ url_ajout }}" class="dispo-bouton dispo-bouton-principal"
   data-ouvrir-dialogue="panneau">Ajouter un agent</a>
{% include "planning/composants/dialogue_distant.html" %}
```

## Préférences et concurrence

La migration `0034_preference_ordre_matrice` ajoute une table de
préférence. La clé unique associe le compte authentifié et l’une des
cinq matrices, fonctions, qualifications, profils attribués,
habilitations individuelles ou gestion des profils. Le JSON contient
des identifiants stables de groupes et de colonnes. Les noms affichés
restent dans les gabarits et les référentiels. Les filtres appliqués
à l’écran ne changent pas le périmètre de l’ordre personnel.

L’API `/preferences/matrices/<mode>/` vérifie les habilitations
effectives, le mode, le CSRF des envois, le format JSON, la taille et
l’appartenance de chaque colonne à son groupe. L’auteur vient
exclusivement de la session. Le catalogue sert de référence pour
écarter les éléments supprimés ou devenus indisponibles et ajouter les
nouvelles colonnes dans leur ordre officiel relatif. La restauration
enregistre une préférence vide pour cette seule matrice.

Un envoi porte la révision relue. SQLite contrôle et remplace la
préférence dans une transaction. Si un autre appareil a enregistré
depuis cette lecture, le serveur renvoie un conflit HTTP 409. Le
navigateur conserve l’ordre affiché et propose de relire la version
enregistrée. En cas de panne, l’ordre déjà affiché reste utilisable
et le message propose une reprise sans annoncer de succès. Le
navigateur lit l’ordre sur ouverture ou au retour de focus quand
aucune personnalisation locale n’attend un enregistrement. L’ordre
officiel reste le repli si la lecture échoue au chargement. Les
préférences de thème et de menu restent locales à l’appareil.

## Grille de recette humaine initiale

1. Sur PC et smartphone physique, ouvrir le panneau Ajouter depuis
   l’annuaire avec un compte habilité. Provoquer une erreur, vérifier
   la saisie et le focus, refuser de fermer puis enregistrer. Vérifier
   qu’un compte sans ce droit conserve son annuaire de consultation.
2. Ouvrir une confirmation du catalogue, annuler, puis vérifier un
   scénario fictif confirmé avec les contrôles métier habituels.
   Tester Échap, le retour du focus, le clavier virtuel, le paysage
   et le comportement de la page autonome sans JavaScript.
3. Rechercher un nom accentué, un matricule avec zéros initiaux et un
   libellé de référentiel. Trier par grade, retirer un filtre et
   revenir à une liste depuis une fiche. Vérifier la distinction entre
   message d’erreur, résultat vide et succès temporaire.
4. Préparer un lot et réorganiser une colonne puis une catégorie au
   doigt, à la souris ou avec les flèches. Vérifier les dates, les
   libellés, les droits hérités, le figement et la barre de validation
   au-dessus de la navigation. Rejouer depuis un second appareil et
   avec un autre compte, puis restaurer l’ordre officiel.
5. Contrôler le clavier virtuel, les zones sûres, l’agrandissement et
   le confort du glissement prolongé sur le matériel réel.

## Procédure initiale de mise en recette

Construire l’image avec le Dockerfile standard sous un tag C3
distinct et vérifier sa suite Django ainsi que l’image C2 de retour
arrière. Sauvegarder la base et les données complémentaires de la
recette selon la procédure existante. Répéter la migration sur une
copie isolée avant l’intervention prévue sur le conteneur de recette.
Après autorisation de mise en recette, appliquer `0034` avec
l’image C3 et contrôler la collecte statique, les accès et la suite de
recette. Un retour à `0033` retire les ordres personnalisés de C3.
Préserver la sauvegarde et le tag C2 pour le retour arrière.
[Procédure de sauvegarde](SAUVEGARDES.md)

## Généralisation prévue en D

Étendre les structures communes aux formulaires, catalogues,
messages et pages administratives restants. Les classes et
formulaires historiques qui portent encore des contrats de
navigation ou de confirmation restent en place. Les comportements
métier des calendriers, des confirmations complexes et des traitements
collectifs restent inchangés.

## Reproduction en environnement isolé

La recette technique utilise `dispo-local-web:mission-04-sexies-c3-validation`,
construite depuis l’image standard C2 et le contexte `app/`. Le tag
C2 a été vérifié avant construction. Docker hors réseau et sans
extraction distante utilise ces instructions.

```dockerfile
FROM dispo-local-web:mission-04-sexies-c2
COPY --chown=dispo:dispo . /validation
WORKDIR /validation
```

Utiliser des conteneurs éphémères avec `/data` et
`/validation/staticfiles` en tmpfs (mode 1777). Les suites Django
utilisent `--network none`, une clé fictive et le domaine localhost.

```bash
python manage.py collectstatic --noinput --verbosity 0
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test planning.test_preferences_matrices planning.test_interfaces_agents planning.test_requetes_habilitations
python manage.py test planning --verbosity 1 --failfast
python manage.py test planning --settings=config.settings_concurrence --verbosity 1 --failfast
```

Pour Firefox, publier uniquement `127.0.0.1:18464:8000` et utiliser
`DISPO_DOMAIN=localhost:18464`, `DJANGO_HTTPS=false`,
`DJANGO_DEBUG=false` et le backend de courriels console. Dans la base
temporaire, appliquer les migrations puis ramener `planning` à 0033,
exécuter `initialiser_dispo` et charger le
[jeu fictif de l’audit A](audit/mission-04-sexies-a/scripts/peupler.py)
via `manage.py shell`. Exécuter de la même façon le
[contrôle de migration](verification/migration-sexies-c3.py)
avant de servir avec Gunicorn et WhiteNoise. Le contrôle écrit une
préférence fictive entre l’aller et le retour, puis vérifie la
disparition de sa table, les clés étrangères et l’empreinte métier.
Rediriger la sortie du serveur vers `/tmp/dispo-sexies-c3-serveur.log`.

```bash
node --experimental-test-isolation=none --test app/planning/tests_js/*.test.js
node docs/verification/mission-04-sexies-c3.mjs /tmp/dispo-sexies-c3-captures
node docs/verification/mission-04-sexies-c3.mjs --sans-js
```

## Captures Firefox

- [Panneau d’ajout à 390 en sombre](captures/mission-04-sexies-c3/panneau-ajout-390-sombre.png) et [erreur avec saisie conservée](captures/mission-04-sexies-c3/panneau-erreur-390-sombre.png).
- [Confirmation simple à 1440 en sombre](captures/mission-04-sexies-c3/confirmation-1440-sombre.png).
- [Qualifications avec lot à 1440 en clair](captures/mission-04-sexies-c3/matrice-lot-1440-clair.png) et [matrice après déplacement tactile](captures/mission-04-sexies-c3/matrice-tactile.png).
- [Habilitations à 320 en sombre](captures/mission-04-sexies-c3/habilitations-320-sombre.png) et [qualifications à 1920 en clair](captures/mission-04-sexies-c3/qualifications-1920-clair.png).

## Résultats finaux

| Vérification | Résultat |
| --- | --- |
| Django `check`, `collectstatic`, migrations à blanc | Conformes. Une seule migration C3, déjà présente dans les sources. |
| Django ciblé | 23 réussites. Préférences, habilitations, CSRF, identifiants invalides, conflits de révision, restauration, recherche accentuée, interfaces agents et plafonds SQL. |
| Django standard | 1 020 tests recensés, 985 réussis, 35 ignorés, zéro échec en 68,174 s. |
| Django sur SQLite sur fichier | 1 020 tests recensés, 1 019 réussis, 1 ignoré, zéro échec en 90,434 s. |
| Migration sur SQLite fictive | Aller, retour et réapplication conformes. Préférence créée et retirée au retour. Intégrité SQLite, clés étrangères et empreinte métier vérifiées. |
| JavaScript | 29 réussites, zéro échec ou test ignoré. |
| Firefox 161.0 | 64 rendus sur huit scénarios à 1440 × 900, 1920 × 1080, 390 × 844 et 320 × 740 en clair et sombre. Zéro débordement horizontal global, zéro erreur JavaScript et zéro requête HTTP externe. |
| Firefox ciblé | Focus et Échap, conservation du formulaire après erreur, toast, tri et filtres, catégorie au clavier, colonne au toucher à 390, déplacement avec lot, deux contextes du même compte, isolation d’un autre compte, panne de sauvegarde simulée suivie d’une restauration réussie. Paysage 844 × 390 à 125 % et consultation avec JavaScript désactivé. |

Ces résultats proviennent de Firefox avec dimensions simulées. Les
résultats de la recette sur PC et smartphone physique figurent dans
la clôture ci-dessous.

Les relevés Docker avant et après validation correspondent pour le
conteneur de recette, son démarrage, l’ID d’image C2, `latest` et le
volume nommé. L’image de validation C3 est identifiée par
`sha256:92d15a018516d910dc6a78a58480fa51aa4887da51de95f272fc285834465a5d`.
Le HEAD et l’index correspondent au relevé initial. Les 759 PNG
d’audit ont conservé leurs empreintes. B08, C1, C2 et les sauvegardes
sont préservés.

Les conteneurs temporaires ont été retirés. C3 est livrée
techniquement dans l’arbre de travail, avec l’index vide. Aucun
commit, push, merge, déploiement ou accès à Morbox. Sexies D reste
à engager sur instruction du responsable.


## Mise en recette et validation humaine initiale de C3

La recette humaine initiale est conforme sur
**52 contrôles sur 52**. Aucun défaut fonctionnel relevé.

| Périmètre | Contrôles conformes |
| --- | --- |
| PC | 28/28 |
| Smartphone physique | 18/18 |
| Habilitations et isolation | 6/6 |

L’image standard initiale `dispo-local-web:mission-04-sexies-c3`
a servi à la première mise en recette locale. Son ID est
`sha256:a12bd09c3f22496b88df993a5958a4b45282d4a7771919e501f1c1a865300faf`.
Elle a obtenu 985 réussites et 35 tests ignorés sur Django standard,
et 1 019 réussites et un test ignoré sur SQLite sur fichier.
Les contrôles JavaScript et Firefox de C3 comptent respectivement
29 réussites et 64 rendus conformes.

Le responsable a validé l’application, le retour arrière et la
réapplication de la migration `0034` sur une copie de la base de
recette, puis son application sur la base active. Les données et
structures préexistantes, l’intégrité SQLite et les clés étrangères
ont été vérifiées. Aucune attribution automatique de droits.
La sauvegarde préalable se trouve dans
`<sauvegardes-locales>/avant-sexies-c3-<horodatage>`.

## Correctif C3-R01 · Retour visuel de réorganisation

Le responsable a demandé de rendre le déplacement visible pendant
le geste. À partir du seuil de déplacement existant, un aperçu
translucide reprend le libellé et le type de l’élément, colonne ou
catégorie. L’en-tête source reste identifiable. Un trait affiche le
bord d’insertion réellement utilisé pour la destination courante.
Le même calcul sert à la prévisualisation et au dépôt, après prise
en compte du défilement horizontal. Au dépôt, seuls les en-têtes
voisins visibles qui changent de position bénéficient d’une
transition de 120 ms. Cette transition est supprimée quand la
préférence système de mouvement réduit est active.

Le calque est décoratif et ignore le pointeur. Il contient du texte
et un trait, sans dupliquer les contrôles du tableau. Le nettoyage
s’applique au dépôt, à Échap, à l’interruption, à la perte de
capture, au renouvellement du fragment et au changement de page.
Les modèles, migrations, règles de lot et API de préférences
restent ceux de C3.

| Fichier | Modification |
| --- | --- |
| `app/planning/static/planning/js/ordre_matrices.js` | Aperçu, repère commun au calcul du dépôt, transition et nettoyage. |
| `app/planning/static/planning/css/qualifications_collectives.css` | Styles de l’aperçu, du repère et de la source, avec les couleurs des thèmes existants. |
| `app/planning/tests_js/ordre_matrices.test.js` | Bords d’insertion et recalcul des cibles pendant le défilement. |
| [Scénario Firefox R01](verification/mission-04-sexies-c3-r01.mjs) | Contrôles de rendu et de geste sur les données fictives. |

### Validation technique de C3-R01

| Vérification | Résultat |
| --- | --- |
| Django `check`, `collectstatic`, `makemigrations --check --dry-run` | Conformes. Aucun changement de migration. |
| Django ciblé | 61 réussites en 5,673 s. Qualifications et fonctions collectives, matrices d’habilitations et préférences. |
| JavaScript complet | 31 réussites, zéro échec ou test ignoré. |
| Firefox 161.0 | 30 rendus conformes sur les cinq matrices à 1440 × 900, 390 × 844 et 320 × 740, en clair et sombre. Aucun débordement horizontal global, aucune erreur JavaScript ni requête HTTP externe. |
| Gestes Firefox | Aperçu et repère après le seuil de déplacement, dépôt d’une colonne et d’une catégorie à la souris, dépôt d’une colonne au toucher simulé, défilement automatique, lot préservé et réorganisation au clavier. Nettoyage vérifié après le dépôt, Échap, le signal de renouvellement du fragment et la perte effective de capture. Avec la préférence de mouvement réduit, aperçu et repère présents, aucune transition des en-têtes. |

Les suites Django globales standard et SQLite sur fichier ainsi que
la campagne Firefox exhaustive de C3 ont été validées avant R01.
Le correctif se limite au retour visuel du geste et à son nettoyage.
La validation R01 couvre les tests ciblés de matrices et préférences,
la suite JavaScript complète et les interactions touchées dans Firefox.

L’instance isolée a utilisé le tag
`dispo-local-web:mission-04-sexies-c3-r01-validation`, avec données
fictives et stockage temporaire. Pour rejouer les contrôles Firefox,
reprendre la configuration C3 avec le port local 18465 et le
journal `/tmp/dispo-sexies-c3-r01-serveur.log`, puis exécuter
`node docs/verification/mission-04-sexies-c3-r01.mjs /tmp/dispo-sexies-c3-r01-captures`
et le même script avec `--reduire`.
Les conteneurs temporaires ont été retirés. Les relevés avant et
après concordent pour le conteneur de recette, l’ID d’image C3, son
démarrage, le tag `latest` et les montages. Les sauvegardes, B08
et les 759 captures de l’audit A sont préservées. Le correctif se
trouve dans l’arbre de travail, sur le HEAD de référence avec
l’index vide.

### Captures pendant le déplacement

- [Colonne à la souris en clair, 1440 × 900](captures/mission-04-sexies-c3-r01/colonne-souris-1440-clair.png)
- [Catégorie à la souris en sombre, 1440 × 900](captures/mission-04-sexies-c3-r01/categorie-souris-1440-sombre.png)
- [Colonne au toucher simulé en sombre, 390 × 844](captures/mission-04-sexies-c3-r01/colonne-tactile-390-sombre.png)

### Scénarios de recette humaine ciblée de C3-R01

1. Sur PC, déplacer une colonne au sein de sa catégorie et déplacer
   une catégorie entière. Dans les deux thèmes, vérifier le libellé,
   la transparence, le suivi du pointeur et la concordance entre le
   trait d’insertion et l’ordre obtenu après le dépôt.
2. Sur smartphone physique, répéter les gestes en clair et en
   sombre. Maintenir le doigt près de chaque bord défilable de la
   matrice et contrôler que le repère suit la destination pendant
   le défilement, que les en-têtes restent lisibles et que la
   navigation inférieure demeure accessible.
3. Préparer un lot avant un déplacement et vérifier que son contenu
   et sa barre de validation sont conservés. Appuyer sur Échap
   pendant un autre geste sur PC et vérifier la disparition du retour
   visuel ainsi que la conservation de l’ordre.
4. Vérifier la réorganisation au clavier, puis activer le mouvement
   réduit sur l’appareil. L’aperçu et le trait restent visibles
   pendant le geste. Au dépôt, les en-têtes changent directement de
   position.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
