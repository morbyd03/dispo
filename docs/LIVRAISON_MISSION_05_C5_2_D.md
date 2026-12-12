# Mission 05 · C5.2-D — Enregistrement et cycle de vie du brouillon

Branche `fonctionnalite/profils-agents`, base `d3009d15211ba3fcdba317561f1e49dc6b1d7704`. Recette technique sur AsthePC avec une base, des statiques et un profil Firefox isolés sous `/tmp`. Les données sont fictives.

## Clôture fonctionnelle du 12 décembre 2026

Le responsable du projet a validé les **16 contrôles humains sur 16**.
Aucune anomalie humaine n’a été signalée.

| Parcours | Résultat |
| --- | --- |
| P01 — Enregistrement | 3/3 |
| P02 — Créneaux entamés | 3/3 |
| P03 — Restauration du brouillon | 3/3 |
| P04 — Protection de la navigation | 4/4 |
| P05 — Vérifications complémentaires | 3/3 |

Les scénarios complexes de confirmation incertaine et de changements
d’heure ont été couverts par la recette technique, hors des 16
validations humaines.

La prochaine étape est C5.3, synchronisation périodique et évolution
temporelle.

## Enregistrement

**Enregistrer** prépare tout le lot et vérifie que la projection renvoyée correspond à celle de l’éditeur. Le client transmet ensuite la même commande avec sa preuve et son UUID. Le moteur B03 contrôle les droits, les versions et le passé dans sa transaction SQLite et réalise le lot, le journal et le reçu. Les doubles validations sont bloquées. Un lot dont le serveur confirme l’absence d’effet est effacé côté éditeur sans POST de confirmation. Le contrat du service reste idempotent et conserve un reçu pour les confirmations sans effet effectuées directement via l’API.

Après succès, la page se réconcilie avec la semaine enregistrée en conservant la date sélectionnée. L’historique et la sauvegarde de l’onglet sont effacés. L’actualisation technique de la page, comme les lectures de reçus et les rejeux techniques, ne renouvelle pas la session.

Une confirmation possiblement envoyée est persistée avant le POST. Une réponse perdue, illisible ou hors contrat déclenche la consultation du reçu. Un reçu absent laisse l’opération ouverte. Après actualisation, la lecture est reprise au même UUID. **Vérifier le résultat** et **Réessayer le même enregistrement** restent disponibles. Le rejeu utilise le corps exact, preuve comprise. Si un rejeu transactionnel établit que le contexte ou la preuve a expiré, le moteur a déjà vérifié l’existence du reçu sous le verrou. Le brouillon peut alors être repris selon les contrôles de préparation. Une erreur réseau seule ne déclenche jamais une nouvelle écriture.

## Créneaux entamés

Les arbitrages du 12 décembre 2026 ferment C52C-O01 et la partie fonctionnelle de C52B-O03. Le début et le déplacement sont verrouillés dès que le créneau est entamé dans la projection. La borne de fin, le statut, la suppression et l’insertion future restent accessibles. Le serveur applique le même verrou. Les créneaux entièrement passés restent en lecture seule.

Les intentions de statut et de suppression portent explicitement `immediate: true`. La préparation conserve la référence signée. La confirmation calcule l’instant réel sous transaction et effectue un rejeu parallèle à celui de la projection signée. Le moteur vérifie d’abord les références exactes et ne translate dans le second rejeu que les débuts hérités d’une coupe mobile. Une modification de fin seule sur un créneau entamé conserve la coupe technique du moteur B03. Son heure de fin choisie reste fixe. Les références exactes conservent les microsecondes. Si une borne fixe s’écoule ou si un créneau futur devient entamé, le serveur refuse le lot sans convertir l’intention. L’utilisateur peut annuler les actions concernées ou abandonner et repartir de la semaine actualisée.

## Reprise et navigation

La sauvegarde utilise `sessionStorage`, limité à l’origine, à l’onglet, au compte, à l’agent et au lundi ISO. Elle conserve le contexte signé, les intentions et la position d’historique, l’ancre, la sélection, la saisie intermédiaire et, si nécessaire, la commande de confirmation. Les projections sont reconstruites auprès du serveur. Les états d’annulation ou de rétablissement qui n’ont pas encore été chargés sont vérifiés à la demande. Le jeton CSRF de la page est fourni aux requêtes et reste hors de la sauvegarde.

La taille de la sauvegarde est limitée à 1 572 864 unités de code JavaScript par brouillon, avant application du quota du navigateur. Une défaillance du stockage est signalée. Si la commande ne peut pas être conservée, aucun POST de confirmation n’est lancé. Un contexte incompatible ou expiré reste en attente d’une décision de l’utilisateur. Le retour sur une semaine dont l’accès a été révoqué purge les brouillons ordinaires concernés. La déconnexion et le changement de compte purgent aussi les brouillons ordinaires. Une opération au résultat inconnu reste disponible exclusivement dans son périmètre pour une vérification ultérieure.

Les changements de semaine, de vue ou d’agent, les sorties vers les autres rubriques, le formulaire classique, la copie et la déconnexion proposent **Rester**, **Abandonner** ou **Enregistrer et quitter** si le lot peut être enregistré. Le changement de jour dans la semaine conserve le brouillon. Une navigation initiée par le navigateur bénéficie aussi de l’avertissement natif. La restauration dépend de la conservation de la session de l’onglet par le navigateur.

## Vérifications

Les commandes sont lancées depuis `app/` avec Python 3.14 et les versions de `requirements.lock`. La suite JavaScript utilise Node 22.23.4. Les essais sur SQLite fichier couvrent les deux scénarios concurrents de B03. Firefox tourne en mode headless avec WebDriver BiDi et un serveur Django lié à la boucle locale. L’horloge de l’instance de recette commence le 10 décembre 2026 à 10 h locale et avance au rythme de l’horloge monotone pendant les essais. Les tests Django vérifient également les microsecondes et les refus temporels en contrôlant les instants de préparation et de confirmation.

| Vérification | Résultat |
| --- | --- |
| JavaScript complet | 83 réussis, dont deux tests de non-régression C52D-O07. |
| Django ciblé | 103 réussis, deux cas de concurrence réservés à SQLite fichier. |
| SQLite fichier · brouillon HTTP, composition et confirmation | 72 réussis, dont les deux cas de concurrence. |
| Django standard complet | 1 165 réussis, 39 ignorés, aucun échec. |
| `check`, `makemigrations --check --dry-run`, `collectstatic`, `git diff --check` et contrôle de l’index | Réussis. Aucune migration générée. |
| Firefox 162 · PC clair et sombre, 1 440 × 900 | Sauvegarde multijour, statut et suppression immédiats, double clic, réponse perdue après écriture, reçu après actualisation, rejeu au même UUID, restauration du brouillon, historique et saisie invalide, isolation de deux onglets et lot sans effet. |
| Firefox · navigation et mobile | Rester, abandonner, enregistrer et quitter, changement de semaine, de vue et d’agent, protections vers la déclaration classique et la copie, déconnexion et repli en 390 × 844. |

Le journal de la base fictive confirme deux prises d’effet distinctes
avec des fractions de seconde. La séquence complète compte quatre reçus
et quatre écritures journalisées. Le double clic, la consultation du
reçu et le lot sans effet n’ajoutent aucune écriture. Les empreintes des
trois éléments initialement hors suivi et le diff de la maquette V3
ont été contrôlés.

## Revue statique et correctif C52D-O07

Firefox a reproduit la restauration de deux actions alors que la saisie
de la seconde avait été abandonnée pendant sa préparation. L’action
en attente est désormais portée par la requête active de l’historique.
L’abandon la retire immédiatement avant la sauvegarde. Une réponse ou
une erreur issue d’une requête annulée laisse intacte la suivante.

La contre-recette Firefox 162 sur instance isolée a restauré la seule
intention acceptée avant l’abandon. Une réponse retardée a ensuite été
libérée pendant une nouvelle préparation. La sauvegarde a conservé
l’UUID de l’intention récente, la seule à avoir rejoint l’historique.
Les tests JavaScript couvrent aussi le rejet tardif du transport.

| Observation | Suivi |
| --- | --- |
| C52D-O01 | Récupération des contextes expirés, C5.3. |
| C52D-O02 | Évolution temporelle des commandes, C5.3. |
| C52D-O03 | Revue favorable du rejeu des intentions dépendantes. |
| C52D-O04 | Couverture exhaustive des combinaisons d’intentions fixes et immédiates, C5.4. |
| C52D-O05 | Levée après revue statique. Le raccordement distingue le premier refus d’une confirmation du refus d’un rejeu après une issue incertaine. |
| C52D-O06 | Confidentialité des confirmations incertaines conservées après déconnexion, à examiner avant livraison v0.2. |
| C52D-O07 | Corrigée. |

## Scénarios de recette initialement proposés

1. Préparer un changement de statut sur un créneau entamé, puis ajouter un créneau un autre jour. Vérifier le verrouillage du début, l’absence de déplacement et la possibilité de modifier la fin. Attendre quelques secondes avant d’enregistrer. Vérifier les deux jours et la date conservée, puis modifier à nouveau.
2. Préparer une suppression sur un créneau entamé et attendre avant de confirmer. Vérifier la préservation du passé jusqu’à la confirmation. Préparer séparément une action à une heure fixe qui s’écoule. Vérifier son refus et l’intégrité du lot.
3. Enchaîner annulation, actualisation et rétablissement. Refaire le parcours avec deux champs temporairement incohérents. Vérifier les valeurs restaurées, le blocage d’**Enregistrer** et la reprise après correction.
4. Essayer de changer de semaine, de vue ou d’agent et d’ouvrir le formulaire classique ou la copie. Vérifier **Rester**, **Abandonner** et **Enregistrer et quitter**. Refaire un départ sans enregistrer et vérifier les données après déconnexion.
5. Avec le scénario de coupure préparé sur l’instance de recette, vérifier le double clic, la réponse perdue après écriture, l’absence initiale de reçu, l’actualisation et le rejeu sous le même UUID. Vérifier une seule écriture par opération.
6. Revoir les thèmes clair et sombre, le repli au format mobile et les jours de passage à l’heure d’été et à l’heure d’hiver.

## Suites réservées à C5.3 et C5.4

C5.3 traite le rafraîchissement périodique, les conflits signalés avant tentative, la mise à jour des commandes lorsque le temps s’écoule et la proposition d’adaptation explicite d’un lot devenu partiellement passé. À ce stade, le serveur bloque les opérations périmées, la restauration conflictuelle reste suspendue et la réouverture d’un contexte expiré se fait après abandon explicite. C5.4 conserve l’intégration générale, la vérification exhaustive des gestes et des thèmes sur appareils physiques, et le test de changement de fuseau lors d’un brouillon ouvert.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
