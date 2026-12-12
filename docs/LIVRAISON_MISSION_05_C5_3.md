# Mission 05 · C5.3 — Synchronisation, concurrence et temps

Livraison validée le 12 décembre 2026 sur la branche `fonctionnalite/profils-agents`,
base `d7c02287f926c786501e2ea8230dd33b926692eb`. Les vérifications ont
utilisé des données fictives et des bases SQLite isolées sous `/tmp`.

## Synchronisation

L’éditeur consulte le serveur toutes les 30 secondes lorsqu’il est visible
sur ordinateur, ainsi qu’au retour sur l’onglet et à la reconnexion.
Les consultations sont sérialisées. Masquer l’onglet ou commencer une
préparation invalide la consultation en cours. Un geste graphique diffère
l’application d’un résultat. Pendant une saisie horaire, la journée
sélectionnée conserve sa projection et les valeurs saisies. Une coupure
laisse affiché le dernier état connu, dont l’heure de lecture est indiquée.

Sans brouillon, l’ouverture fournit les données et le contexte signé
courants. Avec un brouillon, la route de synchronisation revalide le
préfixe actif auprès du moteur B03 et fournit un instantané des
disponibilités enregistrées. Les journées indépendantes affichent cet
instantané. Les journées du brouillon restent liées à leur projection
signée. Annuler une action peut rendre une journée indépendante et
afficher alors la version distante. Rétablir une action ne supprime
pas le contrôle du conflit. Le rendu remplace seulement les frises
dont les références, la visibilité ou les statuts ont changé. Une
sélection exacte et le focus correspondant sont conservés si possible.

Les commandes et le repère horaire utilisent l’heure serveur prolongée par
un chronomètre monotone pour leur représentation. Les microsecondes restent
dans les références. Le serveur fixe l’instant métier et vérifie chaque
borne à nouveau lors de la préparation et de la confirmation. Au début
d’un créneau, l’éditeur verrouille le déplacement et le début. Si un
ancien contexte désigne encore ce créneau comme futur, le client demande
un contexte actualisé avant d’envoyer une action qui en dépend. Lorsqu’un
geste ou une saisie devient interdit, l’action est bloquée et la saisie
horaire reste disponible jusqu’à son abandon explicite.

La consultation ne renouvelle pas la session. Une perte d’habilitation
masque la projection et applique les purges existantes. Pendant une
confirmation incertaine, le brouillon reste suspendu et les seules
opérations proposées sont la consultation du reçu et le rejeu C5.2-D.
La réconciliation après succès continue d’emprunter le rechargement
technique de C5.2-D, avec conservation du jour consulté.

## Conflits et reprise

Une modification distante d’une journée affectée bloque l’enregistrement
et signale la journée concernée. La détection utilise les références
authentifiées et les plages et bornes du journal B03. Elle couvre un retour
à l’état initial (ABA), un changement de statut utilisé, une nouvelle
époque des données ou un changement du contexte de sécurité.

**Revoir le brouillon sur la semaine à jour** propose une reprise sans
écriture. La signature de l’ancien contexte, y compris expiré, établit
la provenance des références. Le serveur ouvre un nouvel instantané
autorisé avec sa propre date et vérifie versions, références, journal et
temps. La reprise est suspendue si l’époque des données ou le cadre
de sécurité a changé. Les journées conflictuelles et les intentions
dépendantes incompatibles figurent dans la proposition. Les journées
indépendantes et les intentions compatibles de rétablissement sont
conservées.

Une insertion à bornes fixes qui chevauche le présent peut être proposée
avec un début déplacé à la première minute civile admissible et la même
fin. Les occurrences des heures répétées restent explicites. Une action
entièrement passée, un déplacement devenu interdit ou un changement fixe
de statut ou une suppression dont le début s’est écoulé sont proposés au
retrait. Une modification de fin seule peut être conservée si elle reste
admissible. Une action immédiate conserve son mode et sa prise d’effet
transactionnelle. Les fragments provisoires dépendants sont revalidés
avec leurs références exactes et une borne mobile explicitement héritée
lorsqu’il y en a une.

L’aperçu indique les retraits, les nouveaux débuts et les conséquences par
jour. L’utilisateur peut refuser la proposition. Après acceptation,
l’éditeur conserve l’historique des intentions restantes et permet de
soumettre le brouillon d’avant la reprise à une nouvelle vérification.
La proposition ne produit ni preuve ni reçu. **Enregistrer** prépare
encore le lot complet dans le nouveau contexte avant la confirmation
atomique existante.

## Mesure SQLite · B03-O02

Sur AsthePC, trois vagues de 30 consultations ont été déclenchées par
barrière, avec 15 agents fictifs, un onglet sans brouillon et un onglet
avec brouillon pour chaque agent. Chaque vague incluait une confirmation
sur une autre journée. Les mesures ont utilisé les vues Django avec
des clients authentifiés et des connexions SQLite distinctes sur fichier.
Les temps incluent les middlewares Django et l’attente dans la vague,
hors transport HTTP et rendu du navigateur.

| Appel | Nombre | Médiane | P95 | Maximum | Requêtes par appel | HTTP 200 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ouverture | 45 | 234 ms | 504 ms | 510 ms | 17 | 45 |
| Synchronisation avec brouillon | 45 | 226 ms | 243 ms | 246 ms | 21 | 45 |
| Confirmation concurrente | 3 | 247 ms | 256 ms | 256 ms | 19 | 3 |

Le journal SQL montre `BEGIN` différé en lecture et `BEGIN IMMEDIATE`
en confirmation. Une lecture conserve un instantané cohérent même si
un écrivain détient déjà son verrou. Les trois confirmations ont produit
trois disponibilités et trois reçus. Aucun refus temporaire n’a été
observé dans ces vagues. Le navigateur limite chaque onglet à une
consultation en cours et ne conserve pas de file de consultations
périodiques. Cette mesure décrit une charge synthétique locale et
n’est pas une mesure de capacité Gunicorn en production.

## Vérifications

| Vérification | Résultat |
| --- | --- |
| JavaScript complet | 88 réussis. |
| Django ciblé | 111 réussis, trois tests SQLite fichier ignorés dans cette passe. |
| SQLite fichier · brouillon HTTP, composition et confirmation | 81 réussis, dont une lecture pendant une transaction IMMEDIATE et les deux scénarios concurrents B03. |
| Django standard complet | 1 173 réussis, 40 ignorés, aucun échec. |
| `check`, `makemigrations --check --dry-run`, `collectstatic`, `git diff --check` | Réussis. Aucune migration générée. |
| Firefox 162 sur serveur isolé | Actualisation périodique et au retour sur l’onglet, futur → entamé → passé avec horloge monotone, deux onglets, jour indépendant, conflit, refus puis acceptation de l’aperçu, enregistrement, panne simulée et reprise, et confirmation incertaine résolue par reçu. Contre-recette C52D-O07 et repli mobile en 390 × 844 réussis. |

Les tests couvrent notamment l’ABA réel par deux confirmations, la
révocation, l’absence de prolongation de session, la récupération d’un
contexte expiré avec rétablissement disponible, les dépendances, les
actions immédiates, et une reprise traversant une heure répétée.

## Observations et limites

- **C52D-O01** · Reprise explicite d’un contexte expiré compatible. La
  réinitialisation d’époque ou un changement du cadre de sécurité
  interdit de réutiliser l’ancien contexte.
- **C52D-O02** · Évolution temporelle des commandes intégrée. Une
  saisie intermédiaire incompatible peut être conservée dans l’onglet
  ou abandonnée avant d’appliquer une reprise.
- **B03-O02** · Les lectures de synchronisation et d’ouverture gardent
  un instantané SQLite différé. La préparation explicite et la
  confirmation conservent leurs transactions existantes.
- **C52D-O07** · L’action en attente reste portée par la requête active.
  L’annulation et les réponses obsolètes gardent leurs tests.
- **C53-O01** · Rapprochement des références physiques multijours à
  examiner en C5.4. Si un PK a été réassigné, la reprise peut proposer
  le retrait des intentions concernées. La confirmation B03 conserve
  son rapprochement par provenance sur le contexte d’origine.
- **C53-O02** · Retrait proposé à l’échelle de la journée conflictuelle
  pour les intentions qui la touchent et les dépendances devenues
  incompatibles. Limitation jugée acceptable.
- **C53-O03** · Adaptation d’un ajout partiellement passé à la première
  minute admissible. Le court intervalle qui peut rester inchangé est
  jugé acceptable.
- **C53-O04** · Lisibilité de l’aperçu de reprise validée lors
  de la recette humaine finale. La limitation de rejeu des intentions
  dépendantes reste documentée.
- **C53-O05** · Firefox a reproduit le retour à l’ancien instantané après
  **Tout annuler**. Le correctif reprend le dernier instantané distant
  signé et lance une consultation immédiate. La contre-recette retarde
  cette lecture pour vérifier la disparition du brouillon et le maintien
  des deux journées actualisées, dont une précédemment conflictuelle.
  Une seconde modification distante avant le retour de la lecture a
  entraîné un refus `409 jour_modifie` à la préparation B03.
- **C53-O06** · Vérifiée sans modification du parcours de reprise. Après
  acceptation de l’aperçu, Firefox montre que la journée distante
  indépendante redevient éditable, avec les mêmes intentions et le
  rétablissement disponible. Un test Django couvre la préparation puis
  la confirmation avec le jour distant et les intentions conservées.
- **C52D-O04** et **B03-O01** restent en C5.4. **C52D-O06** reste
  affectée à l’audit de sécurité avant v0.2. La vérification mobile
  ci-dessus utilise un viewport Firefox sur ordinateur.

## Protocole initial de recette ciblée

1. Laisser une semaine visible au moins 30 secondes et modifier un jour
   depuis un second onglet. Vérifier le rafraîchissement, la date
   sélectionnée, le focus et le défilement. Masquer puis réactiver
   l’onglet et vérifier la reprise.
2. Préparer un brouillon sur deux jours. Depuis le second onglet,
   modifier un jour indépendant puis un jour du brouillon. Vérifier
   la mise à jour du premier, le signalement du second, puis annuler,
   rétablir et ouvrir l’aperçu. Refuser puis accepter une proposition.
3. Refaire le scénario avec un créneau qui commence puis s’achève
   et une saisie horaire inachevée. Vérifier les bornes verrouillées,
   la conservation de la saisie et le refus d’un geste devenu interdit.
4. Préparer une insertion à heure fixe puis laisser passer son début.
   Vérifier le nouveau début proposé, l’identité des autres intentions
   et la possibilité de refuser avant enregistrement.
5. Avec le jeu technique, réactualiser un contexte expiré compatible
   puis un contexte affecté par un conflit ABA. Vérifier les choix
   proposés en reprenant le brouillon.
6. Simuler une coupure, rétablir la connexion, puis retenir une réponse
   de confirmation. Vérifier le dernier état connu, la reprise des
   consultations et la résolution du reçu sous le même UUID.

## Résultats de la recette humaine finale

Recette effectuée et validée par le responsable du projet
le 12 décembre 2026 sur l’instance Docker locale de recette.

| Domaine | Résultat |
| --- | ---: |
| P01 — Synchronisation automatique | 3/3 |
| P02 — Journées indépendantes | 3/3 |
| P03 — Conflit et reprise | 5/5 |
| P04 — Tout annuler | 2/2 |
| P05 — Évolution temporelle | 3/3 |
| P06 — Réseau | 2/2 |
| **Total** | **18/18** |

Aucune anomalie ni remarque ergonomique signalée.
Les observations C53-O04, O05 et O06 sont validées.

L’expiration réelle des contextes, les scénarios ABA complexes,
la perte d’une réponse après confirmation, les changements d’heure
et la concurrence SQLite intensive relèvent de la recette technique
et ne sont pas comptabilisés dans ces 18 contrôles humains.

Image candidate validée :
`sha256:91516e92d192e47b1e3d923c7f1a2dadafd60e414919f93c4a6c209aea896090`.

La clôture documentaire a été finalisée avec ChatGPT après
l’interruption de la session Codex liée au quota, sans modification
du code applicatif ni nouvelle exécution des suites automatisées.

C5.3 est clôturé fonctionnellement. Prochaine étape : C5.4.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
