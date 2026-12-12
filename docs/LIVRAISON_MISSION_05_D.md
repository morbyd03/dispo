# Mission 05 D · Formulaire classique de déclaration

## Périmètre et état

Le lot D est déployé en préproduction sur Morbox. La recette
fonctionnelle humaine initiale du 12 décembre 2026 a obtenu **17/17**.
La contre-recette des correctifs D-O01 à D-O05 a obtenu **7/7**, sans
anomalie fonctionnelle. Le responsable a validé visuellement D-O06.
La recette sur smartphone physique en HTTPS a commencé. Ses résultats
détaillés et sa validation finale restent à confirmer.

## Déploiement de préproduction

Le 12 décembre, le responsable a donné la priorité à D sur C6 pour
disposer du formulaire sur smartphone lors de la démonstration
envisagée le 13 décembre.

L’image finale est `dispo-local-web:mission-05-d-final`. Son identifiant
local est
`sha256:b64ee4f7e2e23b4ce4aac90468fb9449bf0c0a7236f3ff02a2a75ce982f92aab`.
Le responsable confirme l’accès en HTTPS, un certificat Let's Encrypt
valide, un démarrage sans erreur, aucune migration restante et des
contrôles Django satisfaisants. L’instance utilise exclusivement des
données fictives. [Préproduction](https://dispo.pompiers-noyant.fr)

La mise en service opérationnelle suit son propre calendrier de
validation. La préproduction reste sur l’image finale D pendant la
préparation de C6. Les corrections résiduelles et la suite de la recette
physique du lot D relèvent de C6. [Cadrage de C6](../ROADMAP.md#c6--consolidation-graphique-ergonomique-et-fonctionnelle)

## Images des recettes locales

Le départ est le commit `d73407790194a4f2ed0bf322cfd2ad4dcfe1065d`,
sur `fonctionnalite/profils-agents`, avec 33 commits d’avance sur sa
référence locale d’origin. La candidate installée pour la recette humaine
initiale est `sha256:f89e382a5d0eed4016473eee0febe198d457d9d5b4ebe3e8993ee5ee8f04b9ae`.
Le responsable a confirmé l’activation locale, l’intégrité SQLite et la
sauvegarde `~/Projets/dispo-recettes/d-20261212-211605/`. Aucune migration
n’était nécessaire. La candidate active pour la contre-recette est
`sha256:18aaf73166db8e9d9be1f070fbb576afc6556cc1df4a4dcd5ab6bae1eb4bc9b7`,
avec la sauvegarde vérifiée
`~/Projets/dispo-recettes/d-correctifs-20261212-214506/`.

## Parcours et composants

- Un formulaire commun permet de déclarer, modifier ou supprimer une
  disponibilité. Les dates et heures de début et de fin sont côte à
  côte, et une plage continue multijour se saisit dans les mêmes champs.
  Les dates reprennent le mini-calendrier C2–C4, avec accès aux mois
  et années et navigation clavier. Avancer le début au-delà de la fin
  replace la date de fin au même jour, en conservant son heure.
- Les roues d’heures et de minutes utilisent le défilement natif et
  l’alignement de la valeur au centre. Un seul sélecteur est ouvert à
  la fois. Les flèches permettent un réglage clavier. Un passage au-delà
  de minuit change le jour. Le champ accepte notamment `653`, `6h53`,
  `6:53`, `6` et `6h`. La saisie normalise à `HH:mm` sans arrondi.
  `24:00` est réservé à la fin, et `23:59` désigne la dernière minute
  avant minuit.
- La palette reprend les tuiles de C5. Les couleurs viennent du
  référentiel, le contour identifie le choix et son libellé complet est
  affiché sous la palette. IND est présélectionné en création. En
  modification, le formulaire reprend le statut enregistré, y compris
  un statut archivé lorsque le fragment le porte. Le calculateur B1
  contrôle toute conservation, réduction ou substitution.
- Dans Jour, Semaine ou Mois, le formulaire reprend la journée consultée
  ou choisie. L’heure de début reste vide sauf sélection explicite.
  Deux bornes fournies par le point d’entrée restent préremplies.
  La commande de déclaration de la semaine PC transmet aussi l’heure
  et l’occurrence choisies. L’ouverture sans contexte reprend la date et
  la minute courante pour le parcours depuis l’accueil. L’accueil agent
  reste un jalon distinct. Une ancre passée propose le moment courant,
  en l’indiquant. En création, la fin est au même jour et son heure
  reste vide par défaut.
- En modification, le jour d’édition, le profil, le fuseau, l’identité
  et les bornes affichées du fragment sont liés à un contexte signé.
  Le serveur vérifie la ligne avant de préparer. Une borne affichée et
  laissée intacte conserve sa valeur UTC exacte, y compris les secondes,
  microsecondes et l’occurrence d’une heure répétée. La portion passée
  reste protégée par le contrat classique B1/B2/B3.
- Une consultation serveur différée calcule la durée UTC et contrôle
  l’ordre des bornes sans écrire. Le formulaire attend une validation
  de la saisie courante avant d’activer Enregistrer. Le moteur conserve
  le traitement de l’heure inexistante et de l’heure répétée. Une
  correction de changement d’heure passe par l’aperçu.

[Décisions du 12 décembre pour le lot D](LIVRAISON_MISSION_05_C5_2_C.md#décisions-du-12-décembre-2026-pour-le-futur-lot-d)
[Conventions ergonomiques](design/mission-04-sexies-b/CONVENTIONS.md)
[Contrat des écritures B2/B3](LIVRAISON_MISSION_05_B2_B3.md)

## Validation, concurrence et retour au calendrier

Le clic Enregistrer prépare une opération avec le calculateur existant
et produit une preuve signée portant son UUID. Le navigateur transmet
cette preuve à la route classique de confirmation. Une déclaration ou
une modification isolée se termine sans écran intermédiaire. Pour un
début déjà ramené à la minute courante lors de la préparation, le
formulaire signale l’ajustement et le serveur conserve l’instant exact.
Si une heure fixe passe entre la préparation et la confirmation, un
nouvel aperçu est exigé, même si la minute civile est encore la même.

Une suppression, un recouvrement ou une correction qui change le choix
présenté affiche un avant/après et demande une confirmation
intentionnelle. Le serveur compare les effets préparés avec les effets
courants dans la transaction de confirmation. Un recouvrement apparu
dans l’intervalle, y compris sur une autre journée de la même ligne
multijour, impose un nouvel aperçu. Les habilitations, l’empreinte de
concurrence, les contrôles du passé, l’atomicité, le journal et les
reçus restent ceux de B2/B3.

Le formulaire garde la saisie lors d’une erreur ou d’un retour depuis
l’aperçu. Il réutilise la protection de navigation et le repère de
défilement du calendrier. Après succès, le calendrier est relu dans son
contexte d’origine avec l’agent, la date et la vue. La suppression
propose un aperçu des portions avant et après.

Sur ordinateur, le calendrier ouvre le formulaire commun dans une
modale. Saisie, aperçu, conflit et vérification d’une confirmation
restent dans cette modale. Le contrôle de départ de C5 traite le
brouillon avant l’ouverture. Fermer rend le focus à la commande
d’origine et annule les consultations encore en cours. Après un
succès, la semaine réutilise la synchronisation C5. La vue Mois
actualise ses données sur place. Une sélection reste active tant que
son fragment existe. Sur smartphone, les mêmes routes ouvrent le
parcours plein écran et conservent le retour au calendrier.

Avant l’envoi, la preuve et les paramètres exacts de confirmation
sont conservés dans le `sessionStorage` de l’onglet, chiffrés par
AES-GCM avec une clé dérivée pour le compte et fournie par la page
authentifiée. Le jeton CSRF est lu sur la page au moment de la requête.
Après réponse absente ou hors contrat, l’utilisateur peut relancer la
même confirmation et retrouver son reçu sans double écriture. Un
nouvel enregistrement dans le formulaire ou l’éditeur hebdomadaire du
même onglet attend la résolution de l’opération. Les consultations de
durée et les reprises techniques passent en requêtes de fond et ne
prolongent pas la session.

## Vérifications techniques

| Campagne | Réussis | Ignorés | Échecs |
| --- | ---: | ---: | ---: |
| JavaScript complet | 91 | 0 | 0 |
| Django ciblé | 132 | 5 | 0 |
| Django standard complet | 1 195 | 40 | 0 |
| Django concurrence complet en conteneur | 1 234 | 1 | 0 |

Les 39 exclusions environnementales de la suite standard sont
couvertes sur une base SQLite neuve à
`/data/test_concurrence.sqlite3`, dans un conteneur temporaire sans
réseau, isolé du volume actif. Le diagnostic historique reste suspendu
pour les missions 08 et 09. La suite ciblée a également couvert les
calendriers, les statuts, le moteur classique et le brouillon C5.
Deux tests JavaScript vérifient l’isolation du stockage chiffré, le
rejeu exact et la coordination avec C5. Quinze tests Django de D
couvrent notamment le préremplissage, la concurrence, la suppression
multijour, la précision des bornes, le passé, les droits et les
journées de 23 h et 25 h. Les cas ajoutés aux correctifs vérifient
les créneaux indépendants sur un jour modifié, les paires par jour,
les statuts, les occurrences répétées et les secondes exactes.

`check`, `makemigrations --check --dry-run`, `collectstatic`, le
contrôle d’intégrité SQLite et `git diff --check` font partie de la
validation. La base fictive après recette a donné `integrity_check`
à `ok`, zéro violation de clé étrangère et zéro chevauchement.
Les cinq opérations effectives ont produit cinq reçus et cinq
entrées de journal, y compris le scénario de réponse perdue et rejeu.
Aucun changement de schéma.

Pour D-O06, cinq tests Django ciblés ont réussi. Ils vérifient notamment
qu’un aperçu de trois jours avec deux recouvrements affiche un seul
bandeau et une seule légende. Les corrections des heures inexistantes
ou répétées restent visibles avec le bandeau. Les résultats des suites
globales ci-dessus datent de la validation D-O01 à D-O05.

### Recette technique et captures

Firefox a contrôlé les largeurs de 1 440, 390 et 320 px en clair et
sombre, les mois et années du mini-calendrier, la mise à jour des dates,
le franchissement de minuit, la saisie invalide, les recouvrements,
la suppression, le préremplissage depuis la semaine PC et le retour
avec conservation de saisie. Un scénario sur le serveur de recette
a perdu la réponse après une confirmation réelle, puis a retrouvé
le résultat par rechargement et rejeu. L’horloge de recette progressait.
Pour les correctifs, Firefox a exercé les ouvertures successives,
l’ajout, la modification et la suppression dans la semaine PC,
le contrôle C5, l’aperçu multijour, l’abandon d’une préparation retardée,
la récupération d’une réponse perdue et l’aperçu mobile à 320 et 390 px.
Chromium a vérifié la modale Mois et la restitution du focus après
Échap, le geste tactile émulé dans la roue et le parcours Jour plein
écran avec retour au calendrier. La recette des correctifs a utilisé
HTTPS sur boucle locale avec un certificat de test accepté dans les
profils temporaires. La recette sur appareil physique a commencé sur
la préproduction HTTPS.

Les captures ci-dessous documentent les campagnes Firefox antérieures
à D-O06. Les aperçus illustrent la comparaison sur l’axe civil telle
qu’elle se présentait lors de la contre-recette D-O01 à D-O05.

| Format Firefox | Clair | Sombre |
| --- | --- | --- |
| PC, 1 440 px | [Formulaire](captures/mission-05-d/formulaire-1440-light.png) | [Formulaire](captures/mission-05-d/formulaire-1440-dark.png) |
| Smartphone, 390 px | [Formulaire](captures/mission-05-d/formulaire-390-light.png) | [Formulaire](captures/mission-05-d/formulaire-390-dark.png) |
| Smartphone, 320 px | [Formulaire](captures/mission-05-d/formulaire-320-light.png) | [Formulaire](captures/mission-05-d/formulaire-320-dark.png) |

[Mini-calendrier à 320 px](captures/mission-05-d/calendrier-320-sombre.png)
[Modale au-dessus de la semaine PC](captures/mission-05-d/correctifs/modale-pc-clair.png)
[Comparaison multijour sur PC en sombre](captures/mission-05-d/correctifs/apercu-multijour-pc-sombre.png)
[Roues à 320 px](captures/mission-05-d/correctifs/roues-320-sombre.png)
[Comparaison à 390 px sur une journée de 25 h](captures/mission-05-d/correctifs/apercu-390-clair.png)

### Observations

| Référence | État |
| --- | --- |
| D-O01 | Modale PC testée sur Semaine et Mois. Formulaire commun, actualisation sur place, contrôle du départ C5, confirmation chiffrée et focus. Contre-recette validée. |
| D-O02 | Procédure corrigée. Jour sur smartphone, Semaine et Mois sur PC. |
| D-O03 | Fermeture à l’icône, à l’extérieur, à l’ouverture d’un autre sélecteur et par Échap. La valeur atteinte est reportée avant fermeture. Résultat du contrôle tactile physique en HTTPS à confirmer. |
| D-O04 | Avant et Après sur le même axe civil par journée modifiée, y compris après conflit. Les frises distinguent le fond hachuré non déclaré d’IND. Les détails indiquent les occurrences, les décalages et les secondes utiles. Composant prévu pour être réutilisé en E. |
| D-O05 | Un titre visible par étape et un bandeau d’agent pour la gestion d’autrui. Avertissements identifiés. Confirmer, Revenir à la saisie et Annuler sont regroupés. Contre-recette validée. |
| D-O06 | Validée visuellement par le responsable et vérifiée par des tests ciblés. Un bandeau de recouvrement et une légende « Non déclaré » par aperçu. Les corrections temporelles restent affichées et l’écart entre les journées est réduit. |
| D-O07 | À traiter en C6, non bloquante pour la livraison D. Sur smartphone, l’appui sur le champ horaire doit ouvrir la roue en priorité, sans ouvrir simultanément le clavier virtuel. Une commande dédiée doit donner accès à la saisie libre. Sur PC, la saisie libre doit rester prioritaire. Les deux modes doivent rester synchronisés et conserver la précision à la minute. |
| OBS-002 | Volet déclaration traité techniquement avec les composants communs et l’aperçu signé. Résultats de la recette physique à confirmer. Le parcours de copie relève de E. |
| OBS-019 | Correction technique à 320 et 390 px, en clair et sombre, avec restitution du focus à la fermeture des sélecteurs. Résultat du contrôle sur smartphone physique à confirmer. |
| C52D-O06 | Audit de sécurité pré-v0.2 maintenu pour les brouillons hebdomadaires. |
| C52C-O02 | Écart ARIA du curseur graphique affecté au lot F. |

Le parcours avec JavaScript assure la validation directe et la reprise
d’une confirmation après actualisation. Le repli HTML laisse saisir
et confirmer au moyen de l’aperçu classique. Si le stockage ou le
chiffrement de l’onglet est indisponible, le parcours JavaScript
suspend l’envoi et l’indique à l’utilisateur. Une mise à jour du fuseau
ou une référence de modification devenue incompatible peut nécessiter
de rouvrir le créneau. La saisie affichée reste disponible pour la
vérifier avant de quitter.

## Fichiers principaux

- [Formulaire](../app/planning/templates/planning/formulaire_disponibilite.html), [aperçu](../app/planning/templates/planning/_apercu_classique_disponibilites.html) et [styles](../app/planning/static/planning/css/declaration_disponibilite.css).
- [Sélecteurs et cycle de vie du formulaire](../app/planning/static/planning/js/declaration_disponibilite.mjs), [modale du calendrier](../app/planning/static/planning/js/modale_disponibilite.mjs) et [persistance de la confirmation](../app/planning/static/planning/js/confirmation_classique.mjs).
- [Vues Django](../app/planning/views.py), [champs du formulaire](../app/planning/forms.py) et [écriture transactionnelle classique](../app/planning/services/ecritures_disponibilites.py).
- [Tests Django](../app/planning/test_declaration_disponibilite.py) et [tests JavaScript](../app/planning/tests_js/confirmation_classique.test.mjs).

## Recette humaine et vérification restante

La recette initiale et la contre-recette D-O01 à D-O05 du 12 décembre
ont respectivement obtenu 17/17 et 7/7. Le responsable a validé
visuellement D-O06. Le protocole ci-dessous sert de référence pour
la poursuite de la recette sur smartphone physique en préproduction
HTTPS avec les données fictives. Les résultats sur appareil physique
restent à consigner par scénario.

1. Depuis Jour sur smartphone, puis Semaine et Mois sur PC, ouvrir
   Déclarer. Vérifier la date,
   l’heure vide lorsqu’aucune heure n’a été choisie, la date de fin
   et IND. Depuis la semaine PC, choisir une heure sur la frise puis
   ouvrir **Déclarer avec le formulaire**. Vérifier le retour à la
   même semaine et au même jour. Sur PC, ouvrir et fermer deux fois,
   contrôler le focus et essayer avec un brouillon C5. Vérifier le choix
   de rester puis d’abandonner avant l’ouverture.
2. Sur smartphone en clair et en sombre, ouvrir successivement les
   dates et les roues, changer de mois et d’année puis revenir.
   Faire un geste lent et un geste rapide sur les heures et les
   minutes, franchir minuit et vérifier le jour et la valeur du champ.
   Contrôler la saisie directe, la fermeture des sélecteurs et le
   retour du focus. Vérifier la lisibilité des codes à six caractères.
   Fermer immédiatement après un mouvement par l’icône, à l’extérieur
   ou en ouvrant l’autre sélecteur. Vérifier la valeur reportée.
3. Déclarer un créneau isolé avec `653`, puis une plage de plusieurs
   jours. Comparer la durée et les bornes. Essayer `23:59` et
   `24:00` en fin, les horaires incomplets et la fin antérieure
   au début. Vérifier que la fin multijour reste choisie quand le
   début avance sans la dépasser.
4. Modifier un créneau sans recouvrement puis provoquer un recouvrement.
   Comparer les deux frises, ouvrir les horaires détaillés, revenir à la
   saisie, puis confirmer explicitement. Contrôler le titre de l’étape
   et les commandes regroupées. En testant plusieurs jours, vérifier
   une paire par jour et la distinction entre zone vide et IND.
   Dans une déclaration multijour, supprimer seulement le fragment d’un
   jour et vérifier les portions conservées. Vérifier aussi un créneau
   entamé et une vue passée.
5. Pour une gestion d’autrui habilitée, vérifier le nom de l’agent
   et le retour au bon calendrier. Modifier une valeur puis essayer de
   quitter. Choisir de rester, vérifier la conservation et abandonner
   ensuite volontairement. Contrôler le retour sur le calendrier
   sans nouvelle écriture.

Les contrôles sur appareil physique portent notamment sur le clavier
virtuel, les gestes de défilement et la valeur reportée à la fermeture
des roues, la lisibilité en clair et sombre, le focus et le retour au
calendrier. Les résultats détaillés et la validation finale de cette
recette restent ouverts et sont à compléter en C6.

## Inventaire exact du commit D

Le commit `fc26ec4` regroupe 46 fichiers. La relecture couvre le formulaire,
les sélecteurs, la modale, les écritures et les tests associés. Pour
D-O06, le gabarit d’aperçu regroupe les recouvrements et conserve les
messages de correction temporelle. Le composant de comparaison affiche
la légende une seule fois et la feuille de style resserre l’écart entre
les journées.

Les contrôles de clôture documentaire sont conformes. Ils couvrent
`git diff --check`, `git diff --cached --check`, les fichiers nouvellement
créés, la syntaxe des sources Python et JavaScript du lot, les liens locaux
du rapport et les 11 captures retenues. Les deux tests JavaScript ciblés
de la confirmation classique ont réussi. Les suites complètes n’ont pas
été relancées lors de cette clôture documentaire.

```text
ROADMAP.md
app/planning/forms.py
app/planning/frise_civile.py
app/planning/services/ecritures_disponibilites.py
app/planning/static/planning/css/composants.css
app/planning/static/planning/css/declaration_disponibilite.css
app/planning/static/planning/css/editeur_hebdomadaire.css
app/planning/static/planning/js/confirmation_classique.mjs
app/planning/static/planning/js/declaration_disponibilite.mjs
app/planning/static/planning/js/editeur_hebdomadaire.mjs
app/planning/static/planning/js/mini_calendrier.js
app/planning/static/planning/js/modale_disponibilite.mjs
app/planning/static/planning/js/protection_saisie.js
app/planning/templates/planning/_apercu_classique_disponibilites.html
app/planning/templates/planning/_bouton_declarer_calendrier.html
app/planning/templates/planning/_editeur_hebdomadaire.html
app/planning/templates/planning/_segment_frise_civile.html
app/planning/templates/planning/apercu_disponibilites.html
app/planning/templates/planning/composants/borne_disponibilite.html
app/planning/templates/planning/composants/comparaison_disponibilites.html
app/planning/templates/planning/composants/mini_calendrier.html
app/planning/templates/planning/composants/selecteurs_disponibilite.html
app/planning/templates/planning/formulaire_disponibilite.html
app/planning/templates/planning/mes_disponibilites.html
app/planning/test_calendrier_personnel.py
app/planning/test_declaration_disponibilite.py
app/planning/test_disponibilites.py
app/planning/test_semaine_personnelle.py
app/planning/test_statuts_disponibilite.py
app/planning/tests_js/confirmation_classique.test.mjs
app/planning/views.py
docs/LIVRAISON_MISSION_05_D.md
docs/PASSATION_CODEX.md
docs/SUIVI_OBSERVATIONS_MISSION_04_SEXIES_D.md
docs/captures/mission-05-d/calendrier-320-sombre.png
docs/captures/mission-05-d/correctifs/apercu-390-clair.png
docs/captures/mission-05-d/correctifs/apercu-multijour-pc-sombre.png
docs/captures/mission-05-d/correctifs/modale-pc-clair.png
docs/captures/mission-05-d/correctifs/roues-320-sombre.png
docs/captures/mission-05-d/formulaire-1440-dark.png
docs/captures/mission-05-d/formulaire-1440-light.png
docs/captures/mission-05-d/formulaire-320-dark.png
docs/captures/mission-05-d/formulaire-320-light.png
docs/captures/mission-05-d/formulaire-390-dark.png
docs/captures/mission-05-d/formulaire-390-light.png
docs/design/mission-04-sexies-b/CONVENTIONS.md
```

La capture initiale `docs/captures/mission-05-d/roues-320-sombre.png`
reste conservée localement. Le rapport retient la capture des roues
après les correctifs. Les références locales des lots précédents restent
hors inventaire et sont conservées, dont `Capture d'écran_20261210_222915.png`,
le dossier `maquettes-c3-pc/` et
`docs/captures/mission-05-c2/selecteur-mois-1440-sombre.png`.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
