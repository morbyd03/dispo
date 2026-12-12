# Mission 05 · C5.4 — Consolidation et recette d’intégration

Clôture fonctionnelle validée le 12 décembre 2026 après une revue
technique ChatGPT favorable. La base du chantier est le HEAD
`8c1f44a7ed5e68205f26cc1380cc3af683af48cc`, branche
`fonctionnalite/profils-agents`, à 32 commits d’origin au départ.
C5.3 a été clôturé dans `956652f3ed2e968507981df9b9cc58115872f97e`,
avec 18/18 contrôles humains réussis. Le commit suivant documente
le futur lot E.

## Activation locale et recette humaine du 12 décembre 2026

L’image `dispo-local-web:mission-05-c5-4-candidate` a été construite et
activée sur le volume `dispo-local-recette-c0`.
Son identifiant est
`sha256:e24a44650f11d96b9f1820fa8a97b72f8f76143d5c26fe43091bfaa3352a3fdd`.
La sauvegarde à froid a été vérifiée dans
`~/Projets/dispo-recettes/c5-4-20261212-203232/`.
Les contrôles ont confirmé la réponse HTTP 302 attendue, la conformité
de Django, l’intégrité SQLite, l’absence de violation de clé étrangère
et l’absence de migration à appliquer.

| Parcours | Résultat humain |
| --- | --- |
| Navigation Firefox | 8/8 OK |
| Navigation Chromium | 8/8 OK |
| Interactions rapides, conservation des saisies et restauration | OK |
| Reprise fonctionnelle après scission multijour | OK |
| C53-O04 · Lisibilité des ajustements de reprise | Validation C5.3 reconduite |

Aucune remarque ni anomalie n’a été signalée. Les réponses HTTP
volontairement retardées et la réattribution physique des PK restent
couvertes par les preuves techniques. La recette humaine a validé
l’usage de la reprise après scission.

## B03-O01 · Contexte de sécurité

Les tests HTTP caractérisent le comportement initial, qui est confirmé
sans changement de cette protection. Les changements de fuseau entre
l’ouverture et la préparation ou entre la préparation et la confirmation
produisent `409 contexte_securite_modifie`. La synchronisation et la
reprise produisent le même refus. Le changement d’un droit pertinent
sans perte de l’accès et celui de la version de sécurité de l’agent
cible produisent aussi ce conflit. Les tests comparent les disponibilités
avant et après le refus et vérifient le journal et les reçus.

Un reçu déjà enregistré reste consultable et le rejeu strictement
identique rend ce même reçu après un changement de fuseau ou de la
version de sécurité. Le contrôle réévalue d’abord les droits actuels.
Une révocation du droit de gérer la cible provoque un refus `403` sur
la consultation et le rejeu. Le test vérifie l’unicité de l’écriture,
de la trace et du reçu.

Un test JavaScript vérifie la remontée du conflit dans les deux modes
de synchronisation. En Firefox, un middleware réservé à l’instance de
recette change le fuseau d’une seule requête sur un brouillon préparé.
Le serveur produit le conflit réel. L’éditeur masque alors la semaine,
désactive l’enregistrement et purge le brouillon ordinaire. Le
traitement C52D-O06 des confirmations incertaines après déconnexion garde
son échéance d’audit.

**État** · Couverture technique acquise. Contrat B03 confirmé.

## C52D-O04 et C52B-O03 · Matrice représentative

Les tests existants de composition, de confirmation, de synchronisation
et d’historique servent de référence. Deux scénarios complètent cette
couverture. Ils vérifient les bornes UTC, les microsecondes serveur et
les effets des lots dans leur ensemble.

| Combinaison | Preuve |
| --- | --- |
| Changement de statut immédiat, fin modifiée sur un fragment provisoire et insertion fixe | Cas existants `test_actions_immediates_rejouent_les_references_exactes_et_les_bornes_fixes` et `test_reprise_preserve_les_intentions_immediates_et_leurs_dependances`. |
| Deux insertions fixes qui se recouvrent, puis retrait immédiat d’un fragment et ajout un autre jour | Nouveau test `test_matrice_coupes_mobiles_recouvrements_fixes_et_autre_jour`. La partie écoulée est conservée à la microseconde. Le trou et les bornes fixes correspondent au lot validé. Un journal et un reçu couvrent l’opération. |
| Créneau futur devenu entamé et intention fixe écoulée dans un lot mixte | Refus existants `test_effet_devenu_passe_refuse_et_ligne_conservee` et `test_effet_fixe_ecoule_ne_bouge_pas_avec_une_action_immediate`. Les autres écritures du lot sont refusées avec lui. |
| Minuit civil, action immédiate dont la portion visée est passée et action fixe indépendante | Nouveau test `test_matrice_minuit_refus_atomique_puis_reprise_independante`. Le lot initial est intégralement refusé. La reprise présente le retrait, garde le lendemain et permet une confirmation distincte. |
| Heure inexistante, heure répétée et déplacement explicite d’une borne à la minute | Cas existants `test_preuve_sur_les_deux_changements_d_heure_et_occurrences` et `test_reprise_temporelle_conserve_occurrence_en_heure_repetee`. |
| Annulation, rétablissement, retour à l’état initial sans effet et rollback technique | Historique JavaScript, restauration C5.3, `test_retour_immediat_au_statut_initial_sans_ecriture_metier` et `test_annulation_transactionnelle_meme_apres_application_du_delta`. |

**État** · Matrice bornée validée techniquement. C52B-O03 avait été
traitée fonctionnellement en C5.2-D. La couverture restante de son
arbitrage est intégrée à C52D-O04. Les tests conservent le début
immuable, l’interdiction de déplacement et l’édition de la partie future
des créneaux commencés.

## C53-O01 · Réattribution physique après une scission multijour

Avant correction, la suppression d’une portion du mardi scindait une
ligne du lundi au mercredi. Le fragment du mercredi conservait
exactement ses bornes et son statut avec un nouveau PK. B03 confirmait
les intentions sur mercredi grâce à la provenance. La reprise C5.3 les
écartait à cause du changement de PK. Le test ajouté a reproduit la
divergence avec une insertion, un fragment résiduel dépendant et une
action disponible au rétablissement.

La reprise utilise désormais le rapprochement de B03. L’état logique
de la journée doit être identique, la correspondance doit être unique,
la ligne d’origine doit avoir été signée comme multijour et son
empreinte doit figurer dans le journal depuis le contexte signé. Une
trace qui recoupe le jour invalide la correspondance, y compris si
l’affichage est revenu à l’état initial. Une origine sans preuve,
un fragment logique changé ou une correspondance ambiguë restent
refusés. Les tests couvrent la scission prouvée, le remplacement sans
trace, le changement réel, l’ABA et la correspondance ambiguë.

L’ancien fragment est d’abord vérifié dans le rejeu signé. Seule sa
référence physique est rattachée au nouveau contexte. La reprise
conserve les intentions indépendantes, les dépendances résolubles et la
position dans l’historique. La nouvelle projection est préparée puis
confirmée par les contrôles B03 habituels.

Firefox a aussi reproduit le cas d’un créneau actualisé qui s’affichait
avec le nouveau PK alors que l’éditeur tentait de le modifier dans
l’ancien contexte. La sélection déclenche désormais le parcours de
reprise quand cette référence manque au brouillon signé. La
contre-recette a confirmé l’édition du créneau après reprise et la
conservation de l’intention du jour indépendant.

**État** · Correction validée techniquement pour les PK et
fonctionnellement pour le parcours de reprise après scission. Toute
journée dont la provenance reste insuffisante conserve le traitement
de conflit.

## Observations historiques

| Observation | Preuve et état |
| --- | --- |
| C52B-O06 · Navigation | Clôturée. Les contrôles techniques du mini-calendrier, de l’ancre URL, de **Rester**, de la restauration et du repli de largeur sont complétés par la recette humaine du 12 décembre, 8/8 sur Firefox et 8/8 sur Chromium. |
| C52C-O02 · Précision des horaires | Les tests de saisie et de composition couvrent la minute. Firefox a persisté et projeté 11:17. Le curseur graphique à pas de 15 minutes annonce 11:15 dans son `aria-valuetext`. La cohérence de cette lecture croisée champ et curseur reste au lot F. État fonctionnel vérifié. |
| C52C-O03 · Réponses obsolètes et saisies | Clôturée sur preuves complémentaires. Les réponses retardées et obsolètes relèvent des tests techniques de composition, de synchronisation et de cycle de vie, dont C52D-O07. Les interactions rapides, la conservation des saisies et la restauration sont validées en recette humaine. |
| C52A-O03 · Confirmation incertaine | Identifiant régularisé. Les tests HTTP et JavaScript de C5.2-D, sa recette Firefox et la contre-recette C5.3 couvrent la réponse hors contrat, la réponse perdue après réussite, le reçu absent, le reçu retrouvé et le rejeu au même UUID. C52D-O05 distingue premier refus et refus de rejeu. Couverture existante reconduite. |

Les preuves historiques figurent dans les rapports C5.2-A à C5.3.
[Contrat HTTP C5.2-A](LIVRAISON_MISSION_05_C5_2_A.md)
[Composition C5.2-C](LIVRAISON_MISSION_05_C5_2_C.md)
[Confirmations C5.2-D](LIVRAISON_MISSION_05_C5_2_D.md)
[Synchronisation C5.3](LIVRAISON_MISSION_05_C5_3.md)

## Vérifications et exclusions

| Vérification | Réussis | Ignorés | Échecs |
| --- | ---: | ---: | ---: |
| JavaScript complet | 89 | 0 | 0 |
| Django ciblé · brouillon, confirmation, calcul, calendrier et sessions | 160 | 3 | 0 |
| Django standard complet | 1 180 | 40 | 0 |
| Django concurrence complet en conteneur | 1 219 | 1 | 0 |

`check`, `makemigrations --check --dry-run`, `collectstatic`,
`git diff --check` et `git diff --cached --check` ont réussi.
Les tests d’intégrité SQLite vérifient `integrity_check`,
`foreign_key_check` et les déclencheurs d’insertion et de mise à jour
des disponibilités. L’index est vide, aucune migration n’a été générée
et les empreintes des trois éléments hors suivi correspondent à
l’état de référence.

**CE-T02-01** · La suite a utilisé `config.settings_concurrence` avec
le chemin confirmé `/data/test_concurrence.sqlite3`. Durée de 112 s.
Le conteneur éphémère, sans réseau, utilisait `/data` en mémoire et
une copie des sources C5.4 en lecture seule. L’image de base avait
l’identifiant attendu
`sha256:91516e92d192e47b1e3d923c7f1a2dadafd60e414919f93c4a6c209aea896090`.
La suite isolée a préservé l’instance alors active.

Les 1 220 tests des deux suites se répartissent en 1 180 tests standard
réussis et 40 ignorés dans cette configuration. Parmi ces 40, 29
exigent le chemin exact et 10 exigent un fichier SQLite. Ces 39 tests
sont réussis dans le conteneur dédié, dont `ConcurrenceStatutsTests`
et les scénarios d’import, de statut, d’habilitation et de sécurité.
La dernière suite complète sur fichier identifiée dans les rapports
antérieurs est celle de C2. C3 et C4 documentent des suites ciblées.
C5.2-A renvoie à B03 pour la dernière réussite documentée de
`ConcurrenceStatutsTests`. Cette recherche ne permet pas de dater
l’exécution précédente de chaque scénario.

- **CE-T02-02** · Procédure de validation globale documentée pour les
  deux configurations. [Contribuer à Dispo](../CONTRIBUTING.md)
- **CE-T02-03** · Harmonisation éventuelle des décorateurs d’exclusion
  à examiner ultérieurement.
- **CE-T02-04** · Le seul ignoré commun reste
  `TestsAffichageDiagnostics.test_indicateurs_visuels_ssuap_et_inc`,
  suspendu jusqu’au réexamen des diagnostics en missions 08/09.

Firefox 162 a vérifié le conflit de fuseau, le cas multijour et la
précision horaire sur un serveur fictif isolé. Les captures PC clair
et sombre montrent les frises, l’ancre et les commandes aux emplacements
prévus par les conventions et la maquette. Le repli à 390 px a été
vérifié dans le navigateur de bureau. Les captures et les journaux
techniques sont sous `/tmp/dispo-c54.mKOhaR`.

## Grille de référence préparée avant la recette

Cette grille conserve les scénarios préparés pour la vérification.
Le tableau de clôture précise les validations rapportées par le
responsable et la portée des preuves techniques.

| Repère | Manipulation | Résultat attendu |
| --- | --- | --- |
| NAV-01 · C52B-O06 | Sélectionner un jour dans la frise puis un autre dans le mini-calendrier. | La date d’URL, l’ancre de semaine, la ligne et le panneau restent cohérents. |
| NAV-02 · C52B-O06 | Composer une action, suivre la flèche de semaine, choisir **Rester**. Refaire le parcours avec **Abandonner**. | Retour au brouillon et à la sélection dans le premier cas. Semaine cible et disparition du brouillon dans le second. |
| NAV-03 · C52B-O06 | Ouvrir une autre semaine et utiliser Précédent puis Suivant du navigateur. | Chaque URL montre la semaine et l’agent correspondants. Une sauvegarde de brouillon autorisée se restaure dans son propre contexte. |
| NAV-04 · C52B-O06 | Basculer de 1 440 px à 390 px puis revenir. Changer d’agent en mode gestionnaire et recharger. | Repli mobile cohérent et ancre et cible correctes au retour. Le brouillon ne traverse pas les périmètres. |
| OBS-01 · C52C-O03 | Saisir une borne temporairement incohérente. Retarder une préparation, choisir **Abandonner la saisie**, puis lancer immédiatement une nouvelle modification. | La réponse retardée laisse la nouvelle saisie, sa sélection et son historique intacts. L’actualisation restaure seulement les actions encore valides. |
| OBS-02 · C52C-O03 | Retarder une consultation pendant une saisie et actualiser la même semaine depuis un autre onglet. | Les horaires intermédiaires sont conservés. Une journée distante indépendante s’actualise et une action devenue interdite reste bloquée. |
| INT-01 · C53-O01 | Sur une ligne multijour, supprimer un jour depuis un autre onglet. Reprendre le brouillon et vérifier les portions indépendantes. | La reprise utilise le nouveau PK quand la provenance est démontrée. Les bornes restantes correspondent à l’aperçu. |
| INT-02 · C53-O04 | Provoquer la reprise d’une intention devenue incompatible avec une autre intention qui en dépend. | Les lignes de l’aperçu permettent d’identifier la dépendance et le motif du retrait. |

## Suivi et point d’arrêt

Les suites et le traitement des autres observations sont consignés dans
la passation. C52D-O06 garde son échéance d’audit de sécurité avant
v0.2. Les points transversaux de la contre-expertise gardent leurs lots
et leurs échéances. [Passation](PASSATION_CODEX.md)

Les corrections sont dans les services de composition et de confirmation
du brouillon et dans le module de l’éditeur hebdomadaire. Les vérifications
visent les modules HTTP, la confirmation et la synchronisation JavaScript.
La procédure de validation est dans `CONTRIBUTING.md`. La clôture
fonctionnelle est acquise et consignée dans le commit `d734077`. Après
la livraison D, la mission 05 reprend par le cadrage de C6.
[Cadrage de C6](../ROADMAP.md#c6--consolidation-graphique-ergonomique-et-fonctionnelle)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
