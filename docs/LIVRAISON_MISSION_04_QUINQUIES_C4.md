# Mission 04 quinquies C4

La recette humaine de l’image C4 initiale a été réalisée sur ordinateur
et smartphone physique, en clair et en sombre. Elle a validé le socle
fonctionnel et donné lieu aux ajustements consignés en fin de rapport.
La recette 1695 a validé le correctif sur les 17 contrôles.

La livraison initiale part du commit
`7099bf296847500b98efa5b2b7b917a2cdb66859` sur
`fonctionnalite/profils-agents`, propre et trois commits devant
`origin/fonctionnalite/profils-agents`. Le cahier des charges local compte
483 lignes et 28 536 octets. L’empreinte vérifiée est
`9c527d37d2fd907fb698596e2e7a0deec55b6307d167ec000df69429496851e9`.

## Fonctionnalités

| Point | Réalisation |
| --- | --- |
| P01 · Demandes | Cartes d’attente en ordre ancien à récent, avec comparaison, commentaire, validation et refus dans la page. Motif du refus vérifié côté serveur. Historique administratif et personnel repliés par défaut. Les six types de demande utilisent leur formulaire existant dans **Mes demandes**. Le service vérifie l’état, les droits et les valeurs officielles avant l’écriture. L’auto-traitement exige les droits de traitement et d’application, une confirmation explicite, et laisse une trace. |
| P02 · Confirmations | Les aperçus de fiche et de matrice partagent la présentation des changements de fonction et de qualification. L’identité compare les valeurs et annonce la fermeture des sessions en cas de changement de matricule. Les habilitations conservent les conséquences par titulaire. L’aperçu CSV utilise les boutons communs et conserve les confirmations propres aux retraits et à l’auto-modification. Les confirmations du catalogue et de sécurité conservent leurs effets et leurs contrôles de version. |
| P03 · Journal | Vue diSPo en lecture seule réservée à l’accès technique existant. Date décroissante par défaut, tri serveur sur six colonnes, départage déterministe, recherche temporisée et filtres combinables, pagination à 25 événements, détails autorisés repliés et affichage adapté aux données historiques. Les adresses de Django Admin redirigent vers cette vue. |
| P04 · Navigation | Définition commune des liens, conditions de visibilité, destinations, icônes et parcours actifs. Les groupes repliables mémorisent leur état sur l’appareil. Le groupe replié indique la page active. Le menu mobile conserve la gestion du focus et une présentation utilisable sans JavaScript. |
| P05 · Indicateurs | Pastille orange sur **Demandes à traiter** ou sur son groupe replié. Libellé accessible et pulsation désactivée si le système demande de réduire les animations. Le nombre d’attentes provient de la sélection autorisée, à chaque navigation. |
| P06 · Saisie | Protection commune des formulaires qui conservent une saisie utile, du fichier CSV choisi et du panneau de profil partagé. Détection du retour aux valeurs initiales et contrôle des doubles envois. Le menu et les matrices utilisent toujours les brouillons par session et par matrice. Une navigation vers la fiche ou une autre matrice peut réutiliser un brouillon conservé. |
| P07 · Erreurs | Pages en français pour les codes HTTP 403, 404 et 500, avec le thème de l’appareil. Le rendu 500 et le message commun d’indisponibilité 503 ne requièrent pas la base. Les confirmations indisponibles ont un message générique invitant à préparer un nouvel aperçu. En cas de résultat inconnu, la page demande de vérifier l’état avant de répéter l’opération. |
| P08 · Dépendances au journal | Les événements restent dans `JournalAction`. La migration 0031 ajoute l’index de lecture par date et identifiant. La logique de révision C1 bis continue de choisir la dernière clé d’écriture pertinente pour l’identité. |

## Choix techniques et périmètre des fichiers

- **Demandes et fiche** · `demandes_profil.py`, `services/demandes_profil.py`,
  `formulaires_profil.py`, `profil.py`, `fiches_agents.py`, les
  composants de **Mes demandes** et les cartes de décision. Les routes
  historiques d’ouverture continuent de conduire au formulaire ou à la
  demande. La décision et le journal utilisent la transaction existante.
- **Journal** · `journal_actions.py`, `admin.py`, `models.py`,
  `0031_journal_date_idx.py` et les gabarits de filtre et de résultats.
  Les catégories et résultats sont calculés à la lecture par correspondance
  explicite. SQLite combine la recherche, le tri et les filtres avant la
  pagination. Les références d’affichage complémentaires sont chargées
  en bloc pour la page. Les détails et la recherche utilisent une projection
  de champs connus. Le JSON et les identifiants internes restent absents
  de la vue de consultation du journal.
- **Interface** · `navigation.py`, `context_processors.py`, le gabarit
  commun, les scripts du menu, de recherche et de protection de saisie.
  Seul l’état ouvert ou fermé des groupes rejoint les préférences locales
  de navigation. Les brouillons de matrice restent en `sessionStorage`.
- **Confirmations et erreurs** · `edition_fiches.py`,
  `services/messages_confirmation.py`, les composants de confirmation,
  `erreurs.py` et la configuration des gestionnaires HTTP et CSRF.
  Les aperçus serveur conservent leurs auteurs, durées, révisions et
  conditions de consommation. Le formulaire de décision est soumis en HTTP
  standard avec CSRF. Les mutations sensibles ne sont jamais relancées
  automatiquement par le navigateur.

<details>
<summary>Inventaire Git des sources et de la documentation</summary>

```text
 M CHANGELOG.md
 M app/config/settings.py
 M app/config/urls.py
 M app/planning/admin.py
 M app/planning/context_processors.py
 M app/planning/demandes_profil.py
 M app/planning/edition_fiches.py
 M app/planning/fiches_agents.py
 M app/planning/formulaires_profil.py
 M app/planning/habilitations.py
 M app/planning/identites.py
 M app/planning/import_export_agents.py
 M app/planning/models.py
 M app/planning/profil.py
 M app/planning/securite_vues.py
 M app/planning/services/demandes_profil.py
 M app/planning/services/droits.py
 M app/planning/services/imports_temporaires.py
 M app/planning/services/qualifications_collectives.py
 M app/planning/static/planning/css/profil.css
 M app/planning/static/planning/js/fiche_agent.js
 M app/planning/static/planning/js/matrices_habilitations.js
 M app/planning/static/planning/js/menu_lateral.js
 M app/planning/static/planning/js/qualifications_collectives.js
 M app/planning/static/planning/js/recherche_dynamique.js
 M app/planning/templates/planning/_fiche_confirmation.html
 M app/planning/templates/planning/_fiche_demandes.html
 M app/planning/templates/planning/_metadonnees_profil_habilitation.html
 D app/planning/templates/planning/_navigation_administration.html
 M app/planning/templates/planning/base.html
 M app/planning/templates/planning/confirmation_habilitations.html
 M app/planning/templates/planning/confirmation_indisponible.html
 D app/planning/templates/planning/demander_profil.html
 M app/planning/templates/planning/demandes_a_traiter.html
 M app/planning/templates/planning/import_agents.html
 M app/planning/templates/planning/operation_referentiel_agents.html
 M app/planning/templates/planning/operation_statut_disponibilite.html
 M app/planning/templates/planning/previsualisation_import_agents.html
 M app/planning/templates/planning/previsualisation_qualifications.html
 D app/planning/templates/planning/traiter_demande_profil.html
 M app/planning/test_mission_04_quater.py
 M app/planning/test_mission_04_quinquies_a.py
 M app/planning/tests_js/fiche_agent.test.js
 M app/planning/tests_js/qualifications_collectives.test.js
 M app/planning/tests_js/recherche_dynamique.test.js
 M app/planning/urls.py
 M docs/AUTORISATIONS.md
 M docs/MODELE_DONNEES.md
 M docs/PASSATION_CODEX.md
 M docs/PROFIL_PERSONNEL.md
?? app/planning/erreurs.py
?? app/planning/journal_actions.py
?? app/planning/migrations/0031_journal_date_idx.py
?? app/planning/navigation.py
?? app/planning/services/messages_confirmation.py
?? app/planning/static/planning/js/protection_saisie.js
?? app/planning/templates/planning/_changement_operation.html
?? app/planning/templates/planning/_decision_demande.html
?? app/planning/templates/planning/_formulaire_demande.html
?? app/planning/templates/planning/_indicateur_navigation.html
?? app/planning/templates/planning/_navigation.html
?? app/planning/templates/planning/_pagination.html
?? app/planning/templates/planning/_resultats_journal.html
?? app/planning/templates/planning/_resume_demande.html
?? app/planning/templates/planning/erreur.html
?? app/planning/templates/planning/journal_actions.html
?? app/planning/test_mission_04_quinquies_c4.py
?? docs/LIVRAISON_MISSION_04_QUINQUIES_C4.md
```

</details>

## Audit des usages du journal

| Usage | Sources et garantie |
| --- | --- |
| Écriture et traçabilité | `services/journal.py` assemble le type de l’objet et sa clé, avec un auteur facultatif et des détails propres à l’événement. Les agents, fonctions, qualifications, habilitations, demandes, imports, référentiels et opérations de sécurité écrivent via ce service. Les lots de fonctions et d’habilitations réalisent certaines écritures groupées. Le journal est dans leur transaction métier. |
| Sécurité et cohérence | `edition_fiches.etat_identite` lit la plus grande clé du journal pour le type et l’identifiant du profil. La sélection couvre `agent.modifier`, `agent.identite_validee`, `profil.telephone`, `agent.activer` et `agent.desactiver`. La signature inclut aussi l’auteur, la session, les identifiants et les valeurs de la fiche. Une modification effective suivie d’un retour aux valeurs précédentes produit une nouvelle clé et invalide l’ancien aperçu. Ce contrôle indépendant de la date, de la catégorie et des filtres est inchangé. |
| Migrations | 0016 introduit le journal, son historique et l’index par objet. 0028 lit les anciennes définitions administratives de mot de passe lors de la reprise du marqueur de sécurité. Elle trace aussi la reprise du groupe réservé. 0031 ajoute seulement l’index décroissant sur `date_action` et `id`. |
| Maintenance et sauvegardes | La commande `reparer_compte_dispo` journalise ses opérations. `scripts/_sqlite_maintenance.py` prépare et assainit les copies SQLite, dont les brouillons et données temporaires de sécurité. La table métier `JournalAction` est conservée. Le journal transactionnel interne de SQLite est un autre objet. |
| Vérifications | Les tests de journalisation et de transactions contrôlent les traces et l’atomicité. Le test d’identité C1 bis réutilise un aperçu après retour à la valeur initiale et vérifie le refus. C4 ajoute des contrôles de confidentialité, pagination, tri à dates égales, volume, accès et traces d’auto-traitement. |

Une politique de conservation ultérieure devra garantir la stabilité de la
révision d’identité et interdire la réutilisation des clés. Supprimer la
dernière trace pertinente pourrait faire reculer la révision. Une
restauration peut également ramener la base à un état antérieur. Avant
tout archivage sélectif, vérifier le devenir des confirmations encore
valides, des références utilisées par les migrations, et des protections
de restauration. Le journal existant demeure complet.

## Image et état à la livraison initiale

Le candidat local **`dispo-local-web:mission-04-quinquies-c4`** porte le SHA256
`aa89e0cd673bc073b5f55edc93bf2f60c4e9df5c37fe0dfd6792c5dae6416783`.
La construction utilise le Dockerfile, Python 3.13.18, Django 5.2.19 et
`requirements.lock`. Elle réutilise la couche de dépendances du build
normal. Les tests ont utilisé le candidat sans réseau et une base jetable.
La revue HTTP a utilisé Gunicorn gthread à un worker et quatre threads,
sur la boucle locale avec une autre base jetable.

À la livraison initiale, les références C2 et C3 ont été revérifiées.
`latest` et `mission-04-quinquies-c3-final` pointaient alors sur
`sha256:922a54326328be14d9e2c1bc6ee1426bb17dee705d139275079280f7727a886c`.
`dispo-local-web-1` est resté en service sur son volume d’origine.
Les conteneurs temporaires de revue ont été arrêtés et supprimés.
Les changements C4 restent dans l’arbre de travail, sur la branche
`fonctionnalite/profils-agents`, au HEAD de départ et trois commits
devant la branche distante.

## Validations techniques exécutées

| Vérification | Recensés | Réussis | Ignorés | Durée |
| --- | ---: | ---: | ---: | ---: |
| Django ciblé sur fichier SQLite | 163 | 163 | 0 | 10,970 s |
| Django global standard | 980 | 947 | 33 | 61,562 s |
| Django global sur fichier SQLite | 980 | 979 | 1 | 83,641 s |
| JavaScript, cinq fichiers Node | 23 | 23 | 0 | |
| Sauvegarde et restauration automatisées | 2 | 2 | 0 | |

Aucun échec ni erreur dans ces exécutions. Les 32 tests qui exigent un fichier SQLite, dont les cas de concurrence,
passent dans cette configuration. Le diagnostic
historique de couverture reste ignoré dans les deux configurations.
Les tests ciblés couvrent notamment les six formulaires, la décision
atomique, les droits et le CSRF, la décision concurrente sur deux
connexions, le rejeu C1 bis et les parcours C2/C3.

Les commandes exécutées sur le candidat comprennent

```sh
python manage.py collectstatic --noinput --verbosity 0
python manage.py migrate --noinput --verbosity 0
python manage.py check --database default
python manage.py makemigrations --check --dry-run
python manage.py test planning --verbosity 1
python manage.py test planning --settings=config.settings_concurrence --verbosity 1
```

Le passage ciblé sur fichier a exécuté
`test_mission_04_quinquies_c4`, `test_categories_qualifications`,
`test_mission_04_quater`, `test_interfaces_agents`,
`test_interfaces_qualifications`, `test_referentiels_agents`,
`test_annuaire_fiches`, `test_interfaces_import_agents`,
`test_matrices_habilitations` et `test_concurrence_profil`.
Les tests de sauvegarde ont été relancés avec
`python3 scripts/test_sauvegarde_import.py`. Chaque fichier
`app/planning/tests_js/*.test.js` a été exécuté avec Node.
`git diff --check` est passé avant restitution.

La montée de 0030 à 0031 sur une base fictive a préservé l’événement
de clé 6543, son auteur, sa date, sa cible, son contenu et la progression
de la séquence. Les neuf déclencheurs SQLite et l’index d’e-mail ont
conservé leurs définitions. `PRAGMA integrity_check` et
`PRAGMA foreign_key_check` sont passés. Le plan SQLite utilise
`journal_date_idx` pour l’ordre chronologique. Les contrôles de nombre
de requêtes passent pour la liste de demandes à 3 et 18 entrées et le
journal à 3 et 123 événements, avec découpage à 25 événements par page.
Les budgets de requêtes C3 ont également été rejoués.

Les premiers passages ont révélé un accès historique renvoyant une
redirection, des lectures par demande, ainsi que deux libellés attendus
par les parcours historiques. L’accès direct rend désormais la carte
dans le gabarit commun. Les lectures d’attribution et de référentiel sont
groupées. Les intitulés de confirmation et l’état actif du référentiel
ont été vérifiés avec les tests existants. Les résultats du tableau
portent sur l’image finale corrigée.

## Revue Firefox et captures

Firefox 161 a ouvert les écrans sur le candidat avec `DEBUG=False`,
en clair et en sombre, aux formats 1440 × 900, 390 × 844 et 320 × 740.
Les contrôles ont vérifié l’absence de débordement horizontal du
document. Les tableaux larges défilent dans leur propre conteneur.
La revue des captures a entraîné des ajustements sur la largeur des
catégories du journal, la hiérarchie des boutons et l’alignement de la
confirmation personnelle sur mobile.

| Écrans | Interactions vérifiées | Captures représentatives |
| --- | --- | --- |
| Demandes à traiter | Attente, délégation restreinte, refus sans motif puis avec motif, validation, auto-traitement confirmé, disparition de la pastille et liste vide. | [Attente](captures/mission-04-quinquies-c4/demandes-attente-390-light.png) · [Motif requis](captures/mission-04-quinquies-c4/demandes-erreur-320-dark.png) · [Auto-traitement](captures/mission-04-quinquies-c4/demandes-personnelle-320-light.png) · [Liste vide](captures/mission-04-quinquies-c4/demandes-vide-320-dark.png) |
| Mes demandes | Choix du type, envoi, historique et détails repliés. Envoi du formulaire de secours et décision depuis la liste sans JavaScript. | [Formulaire](captures/mission-04-quinquies-c4/mes-demandes-formulaire-320-light.png) · [Secours HTML](captures/mission-04-quinquies-c4/secours-demande-320-light.png) |
| Identité, fonctions et qualifications | Valeurs avant et après, avertissement de matricule, correction d’identité, sortie directe sans changement, correction et annulation de fonction, confirmation du retrait de qualification. Matrices des fonctions et des qualifications ouvertes dans les deux thèmes. | [Identité](captures/mission-04-quinquies-c4/confirmation-identite-1440-dark.png) · [Qualifications](captures/mission-04-quinquies-c4/confirmation-qualifications-390-light.png) |
| Habilitations et sécurité | Matrice des droits individuels, projection, correction et abandon du lot, refus HTTP 404 au rejeu, aperçu de désactivation, fermeture du panneau sans saisie et avec conservation ou abandon. | [Conséquences par titulaire](captures/mission-04-quinquies-c4/confirmation-habilitations-1440-light.png) · [Confirmation indisponible](captures/mission-04-quinquies-c4/confirmation-indisponible-320-dark.png) |
| Référentiels et CSV | Aperçu d’archivage de fonction, confirmation d’archivage de statut, analyse du CSV, annulation puis confirmation d’un import fictif et contrôle de l’agent dans l’annuaire. | [Archivage](captures/mission-04-quinquies-c4/confirmation-statut-390-light.png) · [Bilan CSV](captures/mission-04-quinquies-c4/confirmation-import-390-dark.png) · [Commandes CSV](captures/mission-04-quinquies-c4/actions-confirmation-csv-320-dark.png) |
| Journal | Recherche, filtres, inversion du tri, pagination, détails, état vide, erreur réseau simulée et réinitialisation. Filtres et tri exercés sans JavaScript. | [Détail](captures/mission-04-quinquies-c4/journal-detail-1440-dark.png) · [Filtres](captures/mission-04-quinquies-c4/journal-filtres-390-light.png) · [Tableau à 320 pixels](captures/mission-04-quinquies-c4/journal-320-dark.png) |
| Navigation et erreurs | Menu au clavier et au toucher simulé, restitution du focus, état mémorisé, pastille avec réduction d’animation, refus direct du journal, pages 403, 404 et 500. Le 500 a été provoqué par une route de test chargée uniquement dans l’instance de revue. | [Groupe replié](captures/mission-04-quinquies-c4/navigation-groupe-replie-390-dark.png) · [Erreur 500](captures/mission-04-quinquies-c4/erreur-500-390-dark.png) |

Les captures contiennent exclusivement des données fictives. La revue initiale a simulé une erreur pendant la recherche du journal.
Le contrôle complémentaire des écritures interrompues figure dans le
correctif ci-dessous.


## Recette humaine proposée

1. Sur une installation fictive, ouvrir **Mes demandes** depuis l’annuaire
   puis depuis le profil. Déposer les six types autorisés, provoquer une
   erreur, et contrôler le détail replié de l’historique.
2. Avec un délégué, vérifier quelles demandes sont visibles, la pastille
   dans le groupe replié, les champs en cas de refus et la disparition de
   la pastille après la dernière décision. Avec un administrateur
   opérationnel, traiter sa propre demande avec la confirmation dédiée.
   Tester une même demande dans deux sessions simultanées.
3. Vérifier les aperçus de fiche, de matrice, d’habilitations, de compte
   et d’import avec des données d’essai. Corriger, confirmer puis rejouer
   une confirmation consommée. Comparer les effets annoncés et l’état
   effectivement enregistré.
4. Avec le compte technique, combiner période, type, catégorie, auteur et
   cible. Inverser les tris et parcourir deux pages. Avec un autre compte,
   tenter l’accès direct au journal.
5. Sur smartphone physique, vérifier les deux thèmes, le repli du menu,
   les cibles tactiles, le focus, le défilement interne et l’abandon d’une
   saisie. Dans un onglet privé, vérifier le comportement si le navigateur
   empêche la conservation du brouillon.

Les navigateurs contrôlent le texte et l’apparition du dialogue de
fermeture ou de rechargement. Ils peuvent fermer une page mobile sans
exécuter ce dialogue. Lorsque le résultat d’une écriture est inconnu,
la vérification se fait en rouvrant la demande, le lot ou la fiche.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.


## Correctif après la recette humaine

La recette humaine de C4 initiale a jugé le fonctionnement satisfaisant
sur ordinateur et smartphone physique, en clair et en sombre. Le
correctif part du HEAD `7099bf296847500b98efa5b2b7b917a2cdb66859`,
avec les changements C4 encore dans l’arbre de travail et la migration
0031 appliquée sur la recette. La sauvegarde préparée par le responsable
avant C4 est `<sauvegardes-locales>/avant-quinquies-c4-<horodatage>`.

### Bilan R01 à R10

| Point | Résultat |
| --- | --- |
| R01 | Les entrées et les titres de groupe du menu n’affichent plus les icônes provisoires. La définition centralisée `navigation.py` garde leurs métadonnées. Le repli, la page active, le menu mobile et la pastille conservent leurs repères. |
| R02 | La page **Demandes à traiter** reprend le champ, le panneau compact, la réinitialisation et le moteur de recherche de l’annuaire. Le fragment utilise les mêmes requêtes autorisées que la page HTML. Recherche, nature et état se combinent. Les filtres protègent une décision en cours et rejettent aussi une réponse arrivée pendant la saisie. Le bouton **Filtrer** reste disponible sans JavaScript. |
| R03 | Le conteneur administratif passe de 68 à 90 rem de largeur maximale. Il suit l’espace disponible après le menu. Les commentaires gardent une largeur de lecture de 75 caractères environ. Les cartes, le liseré, la comparaison et l’historique replié restent en place. |
| R04 | Les deux historiques partagent une étiquette textuelle. Acceptée apparaît en vert, Refusée en rouge et Annulée dans les couleurs neutres. Les rapports de contraste texte/fond sont respectivement 5,02, 6,47 et 14,19 en clair, et 9,35, 5,89 et 13,33 en sombre. |
| R05 | Arbitrage confirmé. La pastille reste visible après consultation tant qu’une demande en attente est traitable par la session. Elle disparaît à la dernière décision, est reportée sur le groupe replié et respecte la réduction des animations. Le calcul des droits et de l’indicateur conserve son comportement. |
| R06 | **Importer les agents** et **Exporter les agents** ont perdu leur lien principal **Retour à la gestion des agents**. Le retour après un aperçu CSV, la correction et l’annulation de l’import sont conservés. |
| R07 | Le lien général **Retour à la liste des agents** a aussi été retiré de la matrice **Fonctions et qualifications**. Il menait à l’annuaire sans rétablir de filtre ni de position. Les retours depuis les fiches, la correction des aperçus, les catalogues après une opération, le compte et les erreurs sont conservés. **Voir toutes les demandes** reste utile depuis l’ancienne adresse d’une demande, où seule cette demande est affichée. |
| R08 | **Mes demandes** affiche le type dans le même formulaire que les champs et le bouton d’envoi. Un GET autorisé charge les champs à la sélection. Après une erreur, le type et les données soumises restent visibles. Changer de type avec une saisie utile exige un abandon explicite. Sans JavaScript, **Continuer** ouvre les champs et **Changer de type** permet de revenir au sélecteur. |
| R09 | La recette a validé les pages 403 et 404. L’alignement de leur palette est reporté à 04 sexies. Le 500 et les pages d’indisponibilité restent indépendants de la base. |
| R10 | Étude uniquement. Le modèle permet de suivre la décision actuelle. Une annulation sûre nécessite un historique durable et une preuve de révision qui couvre les écritures ultérieures. Le report après la v0.2.0 est recommandé. |

La protection de saisie recalcule les champs suivis lorsque le contenu
est remplacé. Les réponses périmées sont interrompues ou ignorées. La
sélection du type charge la présentation et la validité des champs
reste contrôlée par Django lors du POST. Le filtre de choix des fonctions
et qualifications est réactivé lorsque leurs champs arrivent.
Aucun stockage navigateur de commentaires n’est introduit. Aucun
changement de modèle ou de migration ne s’ajoute à 0031.

Les principaux fichiers de ce correctif sont
`app/planning/demandes_profil.py`, `qualifications_collectives.py`,
les gabarits des demandes, du menu, de l’import, de l’export et de la
matrice, `profil.css`, `nouvelle_demande.js`, `recherche_dynamique.js`,
`protection_saisie.js`, `filtres_choix.js`, les tests Django de C4 et le
test JavaScript de réaction à une réponse tardive. Le changelog, la
passation et les guides d’autorisations et du profil ont été actualisés.
Les guides de sauvegarde et leurs mécanismes ne sont pas modifiés.

<details>
<summary>Fichiers du seul correctif</summary>

```text
CHANGELOG.md
app/planning/demandes_profil.py
app/planning/qualifications_collectives.py
app/planning/test_mission_04_quinquies_c4.py
app/planning/static/planning/css/profil.css
app/planning/static/planning/js/filtres_choix.js
app/planning/static/planning/js/nouvelle_demande.js
app/planning/static/planning/js/protection_saisie.js
app/planning/static/planning/js/recherche_dynamique.js
app/planning/templates/planning/_etat_demande.html
app/planning/templates/planning/_fiche_demandes.html
app/planning/templates/planning/_formulaire_demande.html
app/planning/templates/planning/_navigation.html
app/planning/templates/planning/_resultats_demandes.html
app/planning/templates/planning/base.html
app/planning/templates/planning/demandes_a_traiter.html
app/planning/templates/planning/export_agents.html
app/planning/templates/planning/fiche_agent.html
app/planning/templates/planning/import_agents.html
app/planning/templates/planning/qualifications_collectives.html
app/planning/tests_js/recherche_dynamique.test.js
docs/AUTORISATIONS.md
docs/LIVRAISON_MISSION_04_QUINQUIES_C4.md
docs/PASSATION_CODEX.md
docs/PROFIL_PERSONNEL.md
docs/captures/mission-04-quinquies-c4-correctif/
```

</details>

### P07 · Interruption de la réponse pendant une écriture

Le conteneur de revue a utilisé l’image corrective, Gunicorn gthread
avec `DEBUG=False`, des données fictives et une base SQLite jetable.
Firefox accédait à l’application par un relais HTTP temporaire sur la
boucle locale. Le relais a été armé pour une seule requête POST ciblée.
En mode « avant », il a lu le formulaire et fermé la connexion avant de
transmettre la requête. En mode « après », il a transmis la requête,
attendu la réponse HTTP complète de Gunicorn puis fermé la connexion
sans en remettre les en-têtes ou le corps à Firefox. Un GET a confirmé
l’état métier et les comptes de lignes de journal après chaque essai.
Le relais et la route qui mesure les données fictives ont été chargés
dans le conteneur de revue seulement.

| Scénario | Ce que Firefox a reçu | État observé à la réouverture |
| --- | --- | --- |
| Validation avant transmission | Page native « The connection was reset ». Le relais a reçu un POST et n’en a transmis aucun. | Demande en attente, nom officiel intact, zéro trace de décision et zéro trace de modification d’identité. |
| Validation après écriture | Même page native. Un POST transmis. Le relais a supprimé la réponse HTTP 302 de diSPo. | Demande acceptée, commentaire enregistré, nom officiel modifié, une trace de décision et une trace d’identité. Le rejeu présenté volontairement a renvoyé 409 avec la demande déjà traitée, sans trace de plus. |
| Confirmation de désactivation après écriture | Même page native. Un POST transmis. La réponse HTTP 302 a été supprimée. | Compte désactivé une fois, une trace, confirmation consommée. Rejeu volontaire refusé en HTTP 404 avec la page de confirmation indisponible. |

Aucun des trois essais n’a déclenché de nouveau POST automatiquement.
La page native signale la coupure de la connexion. Elle ne confirme
aucun résultat métier et aucun message de succès de diSPo n’a été
reçu dans les réponses coupées. Le retour Firefox après la coupure
avant écriture n’a pas restauré le commentaire saisi. La vérification
sûre consiste à rouvrir l’élément en lecture avant de décider s’il faut
soumettre de nouveau. Des erreurs de validation effectivement reçues
et le filtrage pendant une décision ont conservé leur saisie lors de
la revue. La page native permet au navigateur de proposer une nouvelle
tentative à l’utilisateur. [Capture de la coupure native](captures/mission-04-quinquies-c4-correctif/p07-coupure-firefox.png)

### Revue Firefox du correctif

Firefox 161 a ouvert les écrans sur l’image corrective avec des données
fictives. Chaque écran applicatif a été revu en clair et en sombre à
1440 × 900, 390 × 844 et 320 × 740. L’absence de débordement horizontal du
document a été contrôlée. La revue a exercé les filtres dynamiques, la
saisie en cours, les six types dans un même formulaire, le refus
d’abandonner, le changement de type après accord, le retour sur erreur,
l’envoi et l’annulation. Le menu sans icônes a été ouvert au toucher
simulé, puis refermé au clavier avec retour du focus. La matrice et les
pages principales CSV ont également été ouvertes.

| Parcours | Captures |
| --- | --- |
| Filtres et mise en page | [Bureau clair](captures/mission-04-quinquies-c4-correctif/demandes-filtres-1440-light.png) · [Mobile sombre](captures/mission-04-quinquies-c4-correctif/demandes-filtres-390-dark.png) · [Saisie protégée à 320 pixels](captures/mission-04-quinquies-c4-correctif/decision-et-filtre-320-dark.png) |
| Historiques | [Historique administratif](captures/mission-04-quinquies-c4-correctif/historique-administratif-1440-dark.png) · [Historique personnel](captures/mission-04-quinquies-c4-correctif/historique-personnel-320-light.png) |
| Navigation | [Menu mobile et pastille sur groupe replié](captures/mission-04-quinquies-c4-correctif/navigation-sans-icones-390-dark.png) |
| Mes demandes | [Qualification à 320 pixels](captures/mission-04-quinquies-c4-correctif/mes-demandes-qualification-320-light.png) · [Saisie reprise après erreur](captures/mission-04-quinquies-c4-correctif/mes-demandes-erreur-390-dark.png) |
| CSV | [Import](captures/mission-04-quinquies-c4-correctif/import-1440-dark.png) · [Export](captures/mission-04-quinquies-c4-correctif/export-320-dark.png) |
| Sans JavaScript | [Sélection et dépôt](captures/mission-04-quinquies-c4-correctif/secours-formulaire-320-light.png) · [Filtres combinés](captures/mission-04-quinquies-c4-correctif/secours-filtres-390-dark.png) |

### Tests et image du correctif

| Exécution | Recensés | Réussis | Ignorés | Durée |
| --- | ---: | ---: | ---: | ---: |
| Django ciblé pendant le développement | 111 | 110 | 1 | 7,439 s |
| Django global standard sur le candidat | 983 | 950 | 33 | 61,680 s |
| Django global sur fichier SQLite sur le candidat | 983 | 982 | 1 | 87,076 s |
| JavaScript, cinq fichiers Node | 24 | 24 | 0 | |

Aucun échec ni erreur lors de ces exécutions. Les cas qui exigent un
fichier SQLite passent en configuration sur fichier. Le diagnostic
historique de couverture reste ignoré. Les tests de sauvegarde et
restauration du correctif n’ont pas été relancés. Les mécanismes de
sauvegarde et de restauration n’entrent pas dans les modifications.

Les contrôles ont exécuté `collectstatic --noinput --verbosity 0`,
`migrate --noinput --verbosity 0`, `showmigrations planning`,
`check --database default` et `makemigrations --check --dry-run`.
La migration 0031 est la dernière détectée. Les suites finales ont
utilisé `test planning --verbosity 1` et
`test planning --settings=config.settings_concurrence --verbosity 1`
sans réseau, sur bases jetables. Pendant le développement, les modules
ciblés étaient `test_mission_04_quinquies_c4`,
`test_categories_qualifications`, `test_mission_04_quater`,
`test_annuaire_fiches`, `test_interfaces_import_agents` et
`test_interfaces_export_agents`. `git diff --check` est passé.

| Référence locale | SHA256 vérifié |
| --- | --- |
| `dispo-local-web:mission-04-quinquies-c4-correctif` | `a8cb018f6405faa77e0cfabb5164b034a385a40aa9f8099b4e3526ece4c4b123` |
| `dispo-local-web:mission-04-quinquies-c4` | `aa89e0cd673bc073b5f55edc93bf2f60c4e9df5c37fe0dfd6792c5dae6416783` |
| `dispo-local-web:mission-04-quinquies-c3-final` | `922a54326328be14d9e2c1bc6ee1426bb17dee705d139275079280f7727a886c` |

Avant le déploiement du correctif, la vérification a retrouvé `dispo-local-web-1` en service et le
conteneur temporaire de revue a été arrêté et supprimé. L’instance de
recette est restée sur C4 initiale avec son volume. La branche
`fonctionnalite/profils-agents` reste au HEAD de départ, trois commits
devant `origin`, avec les changements C4 et correctifs dans l’arbre de
travail. Le cahier des charges local est toujours ignoré par Git et son
empreinte initiale a été vérifiée.

### Recette humaine ciblée du correctif

1. Sur ordinateur puis sur smartphone, contrôler le menu en clair et en
   sombre, ses groupes, la pastille avant et après lecture et après la
   dernière décision. Vérifier la lisibilité des trois états d’historique.
2. Filtrer par agent, nature et état, puis saisir un motif et essayer
   un autre filtre. Vérifier la conservation du motif et terminer
   la décision. Sans JavaScript, appliquer les trois filtres avec le
   bouton **Filtrer**.
3. Depuis **Mes demandes**, passer d’un type à l’autre, annuler un
   changement en présence d’une saisie, provoquer une erreur de
   validation et terminer un dépôt. Refaire le parcours avec **Continuer**
   sans JavaScript.
4. Retrouver l’annuaire depuis les pages principales CSV par le menu.
   Vérifier la correction ou l’annulation depuis un aperçu et les retours
   contextuels depuis une fiche. En cas de coupure pendant une écriture,
   rouvrir l’élément et vérifier son état avant de décider de réessayer.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## R10 · Étude de faisabilité de l’annulation d’une décision

### Possibilités du socle actuel

`DemandeProfil` conserve la nature, l’opération, la référence et le profil
au dépôt, la valeur officielle au dépôt, la proposition et le commentaire
du demandeur. La dernière décision est représentée par l’état, le
validateur, la date et le commentaire. La décision et les écritures métier
sont déjà atomiques. Le journal enregistre la transition et son auteur.
La vérification des permissions, la consommation de confirmations, les
transactions SQLite immédiates et les libellés de demandes sont
réutilisables. La pastille se recalculerait à l’affichage après une remise
en attente autorisée.

### Données et protections manquantes

La ligne de demande ne contient qu’une décision à la fois. Les événements
`demande_profil.*` du journal n’enregistrent pas le commentaire de la
décision, l’image réellement appliquée ni un lien vers toutes les
écritures métier de cette décision. Le contrôle actuel compare la valeur
au dépôt, la valeur courante et la proposition. Une égalité après
retour aux anciennes valeurs (ABA) ne démontre pas l’absence d’une
mutation intermédiaire. La révision d’identité de la fiche s’appuie sur
la dernière clé pertinente du journal, à la granularité du profil.
Elle sécurise les aperçus de fiche. Elle ne fournit pas, à elle seule,
une preuve enregistrée après chaque décision pour chaque champ ou relation.

Une inversion fiable aurait besoin d’une image avant et après au moment
de la décision, d’un lien durable avec ses effets, d’une révision
vérifiable y compris après suppression et recréation d’une attribution,
et d’un historique des décisions. La révision devrait être mise à jour
par tous les parcours concernés, notamment les fiches, matrices, imports,
administration technique et commandes applicables. Les anciennes
acceptations dépourvues de ces preuves resteraient consultables. Il serait
imprudent de proposer une inversion automatique sur ces seules données.
Pour les refus historiques, une réouverture sans effet métier serait
techniquement envisageable si la décision intacte peut être copiée dans
l’historique des décisions et si le profil et l’unicité sont revérifiés.
Ce périmètre historique demanderait une décision fonctionnelle.

### Complexité par nature

| Nature | Données existantes et difficulté de l’inversion |
| --- | --- |
| Nom, prénom | Les deux valeurs sont présentes. Une inversion ciblée est relativement simple après ajout d’une preuve de révision qui couvre aussi les autres routes d’écriture et exclut le cas ABA. |
| Matricule | Les valeurs sont disponibles. Il faut revérifier l’unicité normalisée, y compris les zéros initiaux, les contraintes d’identité et la protection du compte. Le rétablissement sûr doit révoquer à nouveau les sessions et accès concernés. Il ne rend pas valides les anciennes sessions ni les anciens liens. |
| Grade | L’ancienne référence et une partie des libellés historiques sont conservées. Il faut vérifier que la référence existe encore et est autorisée. Un grade ancien supprimé ou devenu indisponible bloque une inversion automatique. |
| Fonction | La demande porte sur la présence d’une relation et identifie la fonction. Il manque une révision durable du couple agent–fonction, au-delà d’un retrait. Le traitement C4 attribue ou retire la fonction seule. Une opération ultérieure C3 peut associer volontairement un profil d’habilitation. L’annulation d’une demande ne doit ni modifier un profil ni effacer indirectement cette décision ultérieure. |
| Qualification | La demande contient l’existence et les dates de validation et d’expiration. Le journal métier peut aussi contenir le validateur et la référence d’attribution. Lier ces événements à la décision est nécessaire pour rétablir un retrait avec ses anciennes dates et le bon validateur, contrôler les règles actuelles, distinguer la recréation et garantir qu’aucune mutation ultérieure n’est écrasée. |
| Adresse e-mail | Les anciennes demandes et le parcours de vérification personnelle laissent des traces historiques. Le flux actuel prouve la possession de la nouvelle adresse et invalide des accès. Une décision administrative ne doit pas revenir sur cette preuve ou rétablir une adresse de récupération sans vérification. Exclure ce flux de l’annulation administrative. |

### Risques, modèle et recommandations

Une réouverture concurrente peut entrer en conflit avec une nouvelle
demande ouverte sur le même champ. L’index partiel existant doit rester
applicable. Avant de remettre une demande en attente, il faut revérifier
la cible opérationnelle et les droits d’administrateur diSPo, la dernière
décision et les demandes plus récentes. Une confirmation à usage unique
liée au décideur, à la décision et aux révisions doit être relue dans la
transaction. Le motif d’annulation est obligatoire. Une décision périmée
ou un état non réversible doit laisser intactes la demande et les données.
Lorsque la décision a révoqué des sessions ou entraîné un effet extérieur,
l’inversion ne doit pas ressusciter les accès ou présenter les effets
extérieurs comme annulés.

Le chantier demanderait une migration additive pour l’historique append-only
des décisions et de leurs annulations, avec auteur, horodatage, motif,
exploitabilité et relation aux effets. Une révision monotone par champ ou
attribution, avec conservation du marqueur après retrait, serait nécessaire
là où aucune preuve de changement complète n’existe. Il faudrait lier
l’état courant de la demande à sa décision active et conserver l’intégrité
des anciennes traces. Les parcours existants de confirmation fournissent
le modèle de jeton, d’expiration et de consommation. Le contenu, les
effets et les opérations compensatoires restent à concevoir.

Les tests futurs devraient couvrir l’annulation par administrateur et le
refus pour un délégataire, le CSRF et le motif obligatoire, la réouverture
d’un refus et les nouveaux cycles de décision, chaque nature et ses
références invalides, les demandes historiques, la révocation de sessions
du matricule, l’exclusion de l’e-mail, les opérations concurrentes, ABA,
le rejeu, la panne au milieu de l’écriture, les traces et le retour de la
pastille. Les tests de migration vérifieront les anciennes dates, les
auteurs, les index et la sauvegarde de l’ensemble.

**Recommandation** · Reporter après la v0.2.0. Une fonctionnalité complète
mobiliserait les parcours d’écriture d’identité et d’attribution et la
conservation des décisions. Le bénéfice d’un bouton de réouverture ne
justifie pas d’introduire ces changements de cohérence et de sécurité en
fin de version. Le correctif livre uniquement cette étude pour R10.

## Validation humaine finale

La recette humaine 1695 du 8 décembre 2026 a validé les **17 contrôles
sur 17**, sur ordinateur et smartphone physique, en clair et en sombre.
Aucune anomalie ni remarque supplémentaire.

L’image active et le tag `latest` correspondent à
`dispo-local-web:mission-04-quinquies-c4-correctif`, SHA256
`a8cb018f6405faa77e0cfabb5164b034a385a40aa9f8099b4e3526ece4c4b123`.
Le volume `dispo-local_dispo_data` est préservé et la migration 0031
est appliquée. Les accès via localhost et le réseau local ont renvoyé
HTTP 302. Le contrôle Django est conforme et `makemigrations` a renvoyé
`No changes detected`.

La sauvegarde avant correctif se trouve dans
`<sauvegardes-locales>/avant-quinquies-c4-correctif-<horodatage>`.
La base `dispo_<horodatage>.sqlite3` et l’archive des photos
ont été vérifiées. Leurs empreintes SHA256 sont conformes. Aucune
restauration effective n’a été effectuée.

R01 à R08 sont validées. R09, l’harmonisation graphique des pages
d’erreur, est reportée à sexies. R10, l’annulation administrative d’une
décision, est reportée après la v0.2.0 conformément à l’étude.
Le contrôle P07 est validé, avec la limite documentée de perte
éventuelle du commentaire lors d’une coupure réseau.

C4 est validée et prête à être commitée. C4-bis sera définie séparément
avec le responsable avant sexies.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

### Contrôles conformes

1. Menu latéral.
2. Navigation.
3. Pastille orange.
4. Largeur des demandes.
5. Filtres dynamiques.
6. Protection des commentaires.
7. Historique administratif.
8. Historique personnel.
9. Formulaire dynamique.
10. Changement de type.
11. Erreur de validation.
12. Dépôt d’une demande.
13. Import et export.
14. Matrice Fonctions et qualifications.
15. Retours contextuels.
16. Thèmes clair et sombre.
17. Smartphone physique.
