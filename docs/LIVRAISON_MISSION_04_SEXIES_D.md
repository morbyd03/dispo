# Mission 04 sexies D — Harmonisation des interfaces existantes

## Clôture de D et du correctif D-R01

La recette humaine initiale de D sur ordinateur et smartphone physique
a donné un retour globalement favorable. La présentation des cellules
des matrices était la seule réserve exprimée.

Le responsable a validé D-R01 avec **18 contrôles réussis sur 18**,
dont **9/9 sur ordinateur** et **9/9 sur smartphone physique**.
Les cinq matrices ont été validées en clair et en sombre. La recette
a couvert les libellés, les couleurs, les dates, les droits directs
et hérités, les modifications préparées, le déplacement des colonnes
et la conservation des lots. La réserve est levée et OBS-030 est
validée humainement. Aucune remarque ni anomalie restante.
[Suivi d’OBS-030](SUIVI_OBSERVATIONS_MISSION_04_SEXIES_D.md#obs-030--états-et-dates-de-qualifications-dispersés)

### Image standard finale et mise en recette

Le relevé Docker en lecture seule confirme que le conteneur
`dispo-local-web-1` est en cours d’exécution sur
`dispo-local-web:mission-04-sexies-d-final`. Le tag
`dispo-local-web:latest` et l’image active correspondent à l’ID
`sha256:140b5a66b50adae126fbe52ff011bfe1846da69a6c13be32bee39e9c29351366`.
Le volume `dispo-local_dispo_data` est monté sur `/data` en lecture
et écriture. Le répertoire local `branding` est monté sur
`/branding` en lecture seule.

La sauvegarde préventive est consignée à
`<sauvegardes-locales>/avant-sexies-d-<horodatage>`.

| Validation | Résultat |
| --- | --- |
| Django standard sur l’image finale | 1 020 tests recensés, 985 réussis, 35 ignorés, aucun échec en 68,210 s. |
| JavaScript | 31/31. |
| Django `check`, `collectstatic` et contrôle des migrations | Conformes. Aucune nouvelle migration. |
| Django sur SQLite sur fichier, acquis sur D initiale | 1 019 réussites, un test ignoré sur 1 020. |

Le périmètre de présentation de D-R01 justifie le non-rejeu de
la suite sur SQLite sur fichier. Les écritures, transactions et
contrôles de concurrence restent ceux validés sur D initiale.

D est validée et prête à être commitée. La prochaine mission est
**04 sexies E**, recette finale de l’harmonisation, à engager sur
instruction du responsable.

## Référence et suivi

Branche `fonctionnalite/profils-agents`, HEAD
`f516999dc28956c8b07a2fbff4802563abaa0ddf`, arbre et index propres au
démarrage. L’empreinte du cahier de mission correspond à la référence
fournie. La recette C3 finale constitue le point de retour.
Les conventions P2/C2, B08 et les arbitrages B-R01 à B-R10 s’appliquent.

| Jalon | État au démarrage |
| --- | --- |
| D1 | Annuaire, fiches, demandes et sécurité personnelles à harmoniser. |
| D2 | Catalogue et gestion des agents, référentiels, échanges CSV, demandes administratives, journal et réglages existants à vérifier. |
| D3 | Périphérie des cinq matrices, préparation et aperçus collectifs à harmoniser. |
| D4 | Cohérence transversale, suivi des 38 observations et validation isolée à mener. |

## Inventaire de travail

| Famille et entrée | Variantes à préserver | Réutilisation |
| --- | --- | --- |
| `liste_agents`, `ajouter_agent`, `modifier_agent`, `mon_profil` | Consultation, accès administratifs, résultats vides, agents désactivés, retour filtré, création avec erreur et formulaire autonome | Contacts autorisés, tri et recherche C3, panneau F2, fiche unifiée, onglets et retours C2 |
| Connexion, récupération, sécurité et demandes personnelles | Connexion refusée, changement obligatoire, lien invalide, accusé neutre, code et renvoi, édition et historique | Thème local et formulaire C3, navigation C2 sur les écrans authentifiés |
| Référentiels et profils d’habilitation | Sélection de catalogue, archivage, restauration, suppression protégée, rôles granulaires | Onglets et confirmations C3, formulaires F1 et aperçus F3 |
| Import et export | Fichier, anomalies, aperçu, bilan, deux formats de téléchargement | Pages F3, champs et messages C3 |
| Demandes à traiter et journal | Liste, recherche, réservations, décisions par élément, erreurs, événements et détails | Sections repliables, filtres, pagination et habilitations existantes |
| Fonctions, qualifications, profils attribués, habilitations individuelles, gestion des profils | Dates et états, droits directs et hérités, lot préparé ou masqué, aperçu et confirmation | Matrices C3 et retour visuel R01, commandes clavier, protections et préférences |
| Planning et Mes disponibilités | Créneaux, formulaires autonomes, copie intégrée, erreurs et périodes vides | Socle C1-C3 et corrections transversales. Les calendriers relèvent des missions 05 et 06. |
| Erreurs et administration Django | Refus, indisponibilité, erreur de formulaire, administration technique et renvoi vers le journal | Gabarit commun d’erreur C1. Django Admin conserve son habillage technique. |

Sources d’inventaire et de preuves. [Routes de l’audit](audit/mission-04-sexies-a/routes.tsv) ·
[Variantes](audit/mission-04-sexies-a/interfaces.tsv) · [Grille](audit/mission-04-sexies-a/grille.tsv) ·
[Conventions](design/mission-04-sexies-b/CONVENTIONS.md)

Les noms et contrôles actuels ont été rapprochés de
`app/planning/urls.py` et de la configuration d’URL Django.
Les entrées apparues depuis l’audit comprennent la page Menu,
l’API d’ordre personnel et les fragments des dialogues C3.
Les photos, exports, flux JSON et redirections n’ont pas de
mise en page propre. Les écrans secondaires d’habilitation
(profil, titulaires, sources héritées et refus de confirmation),
les confirmations sensibles de compte et les formulaires
autonomes conservent leurs conteneurs dédiés.

Les éléments déjà conformes comprennent les liens de contact
conditionnels, les tris et filtres de l’annuaire, le panneau
d’ajout C3, les rubriques de la fiche en onglets ou accordéons,
les catalogues de grades, fonctions, qualifications et catégories
avec commandes secondaires, ainsi que l’ensemble des mécanismes
de réorganisation et de lot des matrices. La navigation, les
retours contextuels, les écrans d’erreur et les protections de
départ de C2 servent directement à D.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## D1 · Interfaces personnelles et annuaire

L’annuaire conserve la table triable et les cartes mobiles existantes.
Les liens directs de téléphone et de courriel, distincts des liens de
fiche et soumis aux règles existantes, utilisent le sprite Lucide
local. Les cibles tactiles utilisent les dimensions communes. Le
panneau F2 d’ajout et le retour filtré sont conservés.

Le bloc d’identité s’étend sur plusieurs colonnes selon la largeur.
Les champs d’identité, de photo et de sécurité sont raccordés aux
composants C3. Les pages publiques de connexion et de récupération
partagent un gabarit autonome. Le changement de mot de passe reprend
les mêmes composants de saisie dans la structure connectée existante.
Les fichiers de courriel, les protections et les étapes de traitement
sont conservés. Les contrôles Django et Firefox sont prévus dans la
campagne isolée de D4.

## D2 · Interfaces administratives

Les formulaires de statuts et d’import reprennent les champs et
messages C3. Les guides CSV restent intégralement disponibles. Les
pages d’import et d’export utilisent des panneaux côte à côte quand
l’espace le permet. L’aperçu conserve ses contrôles et les distinctifs
du fichier. Le journal conserve la table triable sur ordinateur et
présente les mêmes événements et détails sous forme de cartes sur
mobile, avec un accès aux tris. Les demandes conservent leurs sections
repliables et ont un raccourci direct vers la décision. Les choix
groupés utilisent les variantes positive et négative du socle.

## D3 · Matrices et opérations collectives

Les barres de lot et les aperçus collectifs reprennent les verbes
Vérifier les modifications, Confirmer les modifications et Annuler.
L’ajout de profil se trouve dans l’en-tête du mode de gestion, et les
légendes reprennent les signes du socle associés aux libellés. Les
matrices et les mécanismes de sélection, de réorganisation personnelle,
de sauvegarde et de retour visuel C3-R01 sont conservés. Les contrôles
ciblés sont à consigner avec la campagne de D4.

## D4 · Cohérence, périmètre et suivi

Le suivi individuel rattache les 38 observations aux décisions C1-C3,
aux travaux D, aux comportements conservés ou aux travaux futurs.
Il renvoie aux preuves originales et aux repères à rejouer en E.
[Suivi des observations de l’audit A](SUIVI_OBSERVATIONS_MISSION_04_SEXIES_D.md)

### Règles de réutilisation

| Usage | Sources |
| --- | --- |
| Pages publiques de compte | `registration/base_compte.html` fournit thème local, identité du centre et carte commune. Les gabarits de contenu gardent les formulaires et les destinations Django. |
| Formulaires simples | `composants/champ.html`, `erreurs_formulaire.html` et `actions_formulaire.html` pour les champs liés et les actions. `dispo-formulaire-vertical` et `dispo-panneau` règlent la disposition. Les champs cachés et le CSRF sont rendus par les gabarits appelants. |
| Échanges et opérations complexes | `dispo-grille-panneaux` juxtapose les sections quand la largeur le permet. Les aperçus CSV, décisions groupées et confirmations collectives conservent leurs pages F3 et données de confirmation. |
| Journal | Un seul rendu de chaque événement. Le tableau s’adapte en cartes mobiles avec un accès aux liens de tri du serveur. L’autorisation et la chronologie relèvent toujours de la vue. |
| Matrices | Les cinq matrices restent des tableaux à défilement interne. Seuls les contrôles périphériques et les libellés de leurs aperçus sont harmonisés. |

Les styles intégrés en double de l’authentification, de l’import et
de l’export ont été retirés. Les anciennes règles du journal pour
le défilement horizontal à petit format sont remplacées par les
cartes. Les crochets des scripts de saisie, de confirmation et de
matrice restent en place. Le tableau des différences d’import
conserve une région de défilement nommée. La fiche de gestion
d’identité garde un aperçu dédié quand la modification requiert
une confirmation.

Les calendriers et leur copie conservent leur structure actuelle.
Les frises, l’édition de créneau et la refonte du dialogue historique
restent rattachées à 05 et 06. Le site Django Admin conserve ses
gabarits techniques. Les effets du clavier virtuel, des gestes
prolongés, des aides techniques et du zoom système sont à vérifier
sur matériel réel.

### Validation isolée

Le tag `dispo-local-web:mission-04-sexies-d-validation` reprend
l’image standard C3 finale et une copie de `app/` dans
`/validation`. La recette locale conserve son conteneur et ses
montages. Le serveur fictif utilise des tmpfs et le port
`127.0.0.1:18466`. Le script de peuplement de l’audit A est passé
à `manage.py shell` après initialisation, avec la sortie redirigée
dans `/tmp/dispo-sexies-d-serveur.log`.

| Contrôle | Résultat |
| --- | --- |
| Django `check`, `collectstatic`, migrations à blanc | Conformes. Aucun changement de modèle ou de migration. |
| Django ciblé | 167 recensés, 166 réussis, un ignoré en 11,619 s. |
| Django standard | 1 020 recensés, 985 réussis, 35 ignorés en 67,473 s. |
| Django sur SQLite sur fichier | 1 020 recensés, 1 019 réussis et un ignoré en 91,097 s. Validation complémentaire des parcours de confirmation. |
| JavaScript | 31 réussites, aucun échec ni test ignoré. |
| Firefox D | 400 rendus sur 50 parcours ou variantes, aux quatre formats en clair et sombre. Aucun débordement horizontal global, aucune erreur JavaScript ni requête HTTP externe. Contrôles supplémentaires des liens de contact, du journal mobile, de la navigation par rôle, du CSV refusé et de l’aperçu annulé, des lots et du paysage à 125 % de taille de texte. |
| Firefox C3 et R01 sur D | 64 rendus C3 et 30 rendus R01, aucun débordement global, erreur JavaScript ou requête externe. Erreur avec saisie conservée, confirmation et restitution du focus, tri par grade, recherche accentuée et matricule à zéros initiaux, lot préparé, gestes et aperçu R01, préférences multiappareil et mouvement réduit vérifiés. |
| Firefox sans JavaScript | Récupération publique, création autonome, tris du journal, consultation de la matrice et ordre officiel vérifiés. |

La campagne D couvre les pages connectées et autonomes sur
1440 × 900, 1920 × 1080, 390 × 844 et 320 × 740. Les scénarios
C3 et R01 ont été rejoués dans des copies temporaires raccordées
au port et au journal D. Les dimensions et le toucher proviennent
de Firefox avec entrée simulée.

Pour rejouer les contrôles avec le serveur fictif, utiliser les
commandes suivantes.

```bash
node --experimental-test-isolation=none --test app/planning/tests_js/*.test.js
node docs/verification/mission-04-sexies-d.mjs /tmp/dispo-sexies-d-captures
node docs/verification/mission-04-sexies-d.mjs --sans-js
```

### Captures représentatives

- [Connexion à 390 en sombre](captures/mission-04-sexies-d/connexion-390-dark.png) · [Annuaire à 390 en sombre](captures/mission-04-sexies-d/annuaire-390-dark.png) · [Fiche à 1920 en clair](captures/mission-04-sexies-d/fiche-1920-light.png).
- [Journal mobile](captures/mission-04-sexies-d/journal-390-dark.png) · [Dossier administratif](captures/mission-04-sexies-d/dossier-1920-light.png) · [Statuts](captures/mission-04-sexies-d/statuts-1920-light.png).
- [Export](captures/mission-04-sexies-d/export-1920-light.png) · [Erreur d’import](captures/mission-04-sexies-d/import-erreurs-390-sombre.png) · [Aperçu d’import](captures/mission-04-sexies-d/import-apercu-390-sombre.png).
- [Matrice mobile](captures/mission-04-sexies-d/matrice-qualifications-390-dark.png) · [Déplacement tactile avec aperçu R01](captures/mission-04-sexies-d/colonne-tactile-390-sombre.png) · [Aperçu collectif](captures/mission-04-sexies-d/apercu-collectif-390-sombre.png).

### Mise en recette et recette humaine

1. Construire avec le Dockerfile standard sous un tag distinct, puis
   vérifier l’image, la collecte statique, les migrations à blanc et
   les suites attendues. Garder la référence C3 finale pour le retour.
2. Préparer et vérifier une sauvegarde de la base et des données
   complémentaires selon la [procédure existante](SAUVEGARDES.md).
   Après autorisation, mettre en service l’image D avec le volume
   existant. Vérifier le conteneur, l’image réellement active,
   les montages, puis les accès et les migrations appliquées.
3. En environnement de recette, vérifier sur PC et smartphone
   l’annuaire et la fiche avec rôles différents, les contacts,
   le retour aux filtres, la création avec erreur, le téléphone,
   la photo, le courriel et le mot de passe.
4. Vérifier les états archivés ou désactivés, les catalogues, le
   fichier CSV invalide et l’aperçu valide, les décisions groupées
   avec motifs, les tris et les détails du journal.
5. Contrôler les cinq matrices avec un lot préparé, le défilement
   interne, la barre au-dessus de la navigation, le geste tactile,
   l’alternative clavier, le mouvement réduit et la restauration
   de l’ordre officiel.
6. Reprendre en E le suivi des 38 observations et les variantes
   significatives, en particulier le paysage, le texte agrandi,
   le clavier virtuel, le lecteur d’écran et les incidents simulés.

### État de reprise

À la livraison technique initiale, D était dans l’arbre de travail,
sur le HEAD `f516999dc28956c8b07a2fbff4802563abaa0ddf` avec
l’index vide. La mise en recette et le retour du responsable sont
consignés dans la section D-R01.

Les trois conteneurs temporaires ont été retirés. L’image isolée
D reste disponible sous son tag de validation et porte l’ID
`sha256:7ff72ba2d858cc41c26fc5ca4a05f5e20bb4b0c52be675854cded693394c0950`.
Les relevés Docker avant et après concordent pour le conteneur
actif, son heure de démarrage, l’image C3 finale, `latest` et les
montages. Les images C2 et C3 initiale sont toujours disponibles.
Le volume et les sauvegardes de recette sont préservés.
Les 759 captures de l’audit A correspondent à leur relevé SHA256
initial. Les documents A et la galerie B08 sont intacts.

## Correctif D-R01 · Présentation des cellules

La recette humaine de D sur ordinateur et smartphone physique est
globalement favorable. Le responsable a réservé la présentation des
cellules et a retenu B08 comme référence visuelle du correctif.
L’image initiale `dispo-local-web:mission-04-sexies-d` était active
pendant la validation isolée. Les sources D et D-R01 sont dans l’arbre de travail, sur le
HEAD `f516999dc28956c8b07a2fbff4802563abaa0ddf`.
L’image initiale porte l’ID
`sha256:53cda1a5e6e1887f486489124fa4f8e36c8a6563d7e6d9ec3747f1e86a832239`.

### Comparaison et adaptations

Les cinq matrices de B08 et celles de l’application D ont été ouvertes
dans Firefox à 1440 × 900 et 390 × 844. B08 groupe un symbole et un
libellé court, centre les états dans la cellule et réserve une ligne
aux dates et à l’héritage. D présentait principalement des glyphes,
un calendrier sans libellé et une provenance héritée à ouvrir
depuis un bouclier seul.

| Matrice | Présentation retenue |
| --- | --- |
| Fonctions | Attribuée, Non attribuée et Attribuée (archivée), avec les distinctions de retrait et de lecture seule. |
| Qualifications | Six états explicites. Les qualifications archivées restent dans leur colonne métier dédiée avec leur intitulé, leur catégorie et leurs dates. Les autres cellules montrent l’échéance ou, à défaut, le début. La commande Dates ouvre le dialogue existant qui donne accès aux deux bornes. |
| Profils attribués | Attribué ou Absent. Les protections gardent un cadenas. |
| Habilitations individuelles | Droit direct, Absent ou Sans droit direct, selon la cellule. Hérité est libellé séparément et ouvre les sources. Un droit direct et un héritage peuvent coexister. |
| Gestion des profils | Attribué ou Absent, état en lecture seule pour les profils protégés et libellés de préparation sur les nouvelles lignes. |

Le composant `etat_cellule_matrice.html` reprend les icônes Lucide et
les couleurs sémantiques du thème. Le vert indique un état détenu, les
tons d’avertissement ou d’erreur accompagnent une échéance, et le
bleu distingue la date future ou l’héritage. Un fond teinté et un
libellé explicite marquent les opérations du lot. Les proportions
restent proches de B08 avec des colonnes de 8 rem au minimum,
des lignes ordinaires compactes et des cibles de 44 px sur les
formats tactiles. Les dates et la provenance s’inscrivent dans le
flux des cellules, avec le défilement interne existant.

Les gabarits des matrices, les feuilles `qualifications_collectives.css`
et `habilitations.css` et les fonctions d’affichage de leurs scripts
portent le correctif. Les contrats des vues, le stockage, les
réservations, les préférences et la réorganisation C3-R01 sont
conservés. Le suivi d’OBS-030 consigne la correction et les repères
de vérification sur matériel réel.
[OBS-030](SUIVI_OBSERVATIONS_MISSION_04_SEXIES_D.md#obs-030--états-et-dates-de-qualifications-dispersés)

### Validation technique de D-R01

| Vérification | Résultat |
| --- | --- |
| Django `check`, `collectstatic`, `makemigrations --check --dry-run` | Conformes. |
| Django ciblé | 61 réussites en 6,680 s, aucun échec ni test ignoré. Fonctions et qualifications collectives, matrices d’habilitation et préférences. |
| JavaScript complet | 31 réussites, aucun échec ni test ignoré. |
| Firefox 161.0 | 40 rendus sur les cinq matrices à 1440 × 900, 1920 × 1080, 390 × 844 et 320 × 740, en clair et en sombre. Libellés, six états, dates prévues, droits directs et hérités, profil en préparation, lot, figement et clavier vérifiés. |
| Rejeu de C3-R01 | 30 rendus conformes. Souris, toucher simulé, catégories, défilement automatique, lot, clavier et nettoyage vérifiés. En mouvement réduit, aperçu et repère présents, aucune transition des en-têtes. |
| Firefox sans JavaScript | États textuels, sources héritées et cases natives accessibles. |

Les contrôles Firefox n’ont relevé aucun débordement horizontal
global, aucune erreur JavaScript ni requête HTTP externe. Les
résultats de la suite Django standard sur l’image finale figurent
dans la clôture. La suite SQLite sur fichier acquise
pendant D n’a pas été rejouée pour ce correctif de présentation.
Le diff préserve les traitements d’écriture, les transactions et les
contrôles de concurrence.

La validation a utilisé une image dérivée de D, construite sans réseau
sous le tag `dispo-local-web:mission-04-sexies-d-r01-validation`,
d’ID `sha256:2d4e751281b52349d3f0160c8a15992c6274c2327d4299151bdfd4ebc5b23895`.
Le jeu fictif de l’audit A a été complété par une qualification à
validité future dans la base temporaire. Le serveur a été limité au
port local 18468. Le scénario dédié consomme le journal
`/tmp/dispo-sexies-d-r01-serveur.log` et accepte un dossier de
captures ou l’option `--sans-js`. Le scénario C3-R01 a été rejoué
dans une copie temporaire raccordée à ce même serveur.
[Scénario Firefox D-R01](verification/mission-04-sexies-d-r01.mjs)

### Captures après correction

| Matrice | Ordinateur, clair | Smartphone simulé, sombre |
| --- | --- | --- |
| Fonctions | [1440](captures/mission-04-sexies-d-r01/fonctions-1440-light.png) | [390](captures/mission-04-sexies-d-r01/fonctions-390-dark.png) |
| Qualifications | [1440](captures/mission-04-sexies-d-r01/qualifications-1440-light.png) | [390](captures/mission-04-sexies-d-r01/qualifications-390-dark.png) |
| Profils attribués | [1440](captures/mission-04-sexies-d-r01/profils-1440-light.png) | [390](captures/mission-04-sexies-d-r01/profils-390-dark.png) |
| Habilitations individuelles | [1440](captures/mission-04-sexies-d-r01/droits-1440-light.png) | [390](captures/mission-04-sexies-d-r01/droits-390-dark.png) |
| Gestion des profils | [1440](captures/mission-04-sexies-d-r01/gestion-1440-light.png) | [390](captures/mission-04-sexies-d-r01/gestion-390-dark.png) |

- [Dates préparées et lot de qualifications à 1920](captures/mission-04-sexies-d-r01/qualifications-dates-preparees.png).
- [Déplacement de colonne à la souris](captures/mission-04-sexies-d-r01/colonne-souris-1440-clair.png) · [Déplacement de catégorie à la souris](captures/mission-04-sexies-d-r01/categorie-souris-1440-sombre.png) · [Déplacement tactile simulé](captures/mission-04-sexies-d-r01/colonne-tactile-390-sombre.png).

### Préservation pendant la validation isolée et recette ciblée

Le relevé Docker avant et après concorde pour le conteneur D actif,
son heure de démarrage, son image, `latest` et ses montages, dont
le volume `dispo-local_dispo_data` sur `/data`. Les sauvegardes,
les images de retour arrière, la galerie B08 et les 759 captures de
l’audit A sont préservées. Les conteneurs temporaires de validation
ont été retirés. Le HEAD et l’index sont restés identiques.

La grille utilisée pour la recette ciblée comparait les cinq matrices
à B08 dans les deux thèmes. Elle couvrait les libellés, les états
protégés, les dates, le détail des droits hérités, la distinction
entre états enregistrés et changements préparés, ainsi que le
déplacement avec un lot en cours. Les résultats sur ordinateur et
smartphone physique figurent dans la clôture.

Correctif réalisé avec la collaboration de ChatGPT (OpenAI) et Codex.
