# Livraison de la mission 04 quinquies C3

La version candidate permet d’administrer les habilitations depuis trois matrices et depuis la fiche d’un agent. Lorsqu’une fonction propose un profil, l’administrateur peut confirmer les deux changements ensemble. La recette technique a été effectuée sur AsthePC avec des données fictives. La recette humaine définitive, smartphone physique compris, a été validée le 7 décembre 2026.

## Image livrée

| Référence locale | Identifiant vérifié |
| --- | --- |
| `dispo-local-web:mission-04-quinquies-c3-final` | `sha256:922a54326328be14d9e2c1bc6ee1426bb17dee705d139275079280f7727a886c` |
| `dispo-local-web:mission-04-quinquies-c3` | `sha256:a3a199621c6811cca19ef925da4b11a0ea5ade863c184fff4d24fa37f16df8c5` |
| `dispo-local-web:mission-04-quinquies-c2` | `sha256:98d2af6f10322cc7e6e4f6e0f7f3ccfe82517ecf1d10b96072a9a03d1d0317b3` |

La branche de travail est `fonctionnalite/profils-agents`. Le HEAD vérifié est le commit C2 `9ce47cc2295dab9bf19e950a410fc2d7ab75b89e`. Lors de la livraison technique, les changements C3 étaient dans la copie de travail. Avant le déploiement définitif, le tag local `latest` pointait, sur la candidate C3 précédente `sha256:11d5081761075faf8d4eee38a6df316895d167120963e319e994bd16010f9e9c`. La dernière livraison corrective utilise le nouveau tag `mission-04-quinquies-c3-final`, afin de préserver les références C2, C3 et `latest` constatées avant intervention. Les conteneurs temporaires de C3 ont été arrêtés et supprimés. Les tests ont utilisé exclusivement leurs propres bases en tmpfs. Le volume et le conteneur de recette sont restés hors des opérations de test.

## Parcours livrés

| Espace | Opérations |
| --- | --- |
| Profils attribués | Préparer attributions et retraits, individuellement ou sur une sélection. Les profils archivés sont identifiés, les agents désactivés sont masqués par défaut. |
| Habilitations individuelles | Préparer un droit direct, y compris lorsqu’il est déjà hérité. Le bouclier ouvre la liste des profils sources au clavier, au clic et au toucher. |
| Gestion des profils | Modifier plusieurs profils et en créer plusieurs dans le même lot. Le panneau présente description, état, titulaires, fonctions associées et actions autorisées. Le profil réservé dispose d’une présentation en lecture seule. |
| Fiche individuelle | Préparer ensemble profils et droits directs dans la rubrique Habilitations. La projection distingue l’état enregistré des droits qui deviendraient effectifs. Les accès rapides des agents ordinaires suivent leurs responsabilités réelles. |
| Fonctions | Configurer un profil proposé dans le référentiel. Accepter les propositions individuellement ou globalement depuis la prévisualisation de la matrice ou de la fiche. Le retrait indique les fonctions détenues proposant le même profil. |

La recherche, les filtres, le tri, la protection contre les réponses réseau obsolètes, les en-têtes figés, les colonnes d’identification et la barre du lot reprennent les composants de C2. Le nom de l’agent ouvre la fiche avec le contexte de retour. Dans les cinq matrices, préparer un changement remplace le symbole enregistré. Annuler la cellule rétablit son état. Le bouclier de provenance reste accessible pendant la préparation.

Chaque onglet dispose de son propre brouillon navigateur et de son compteur. Le lot suit les recherches, les tris et les visites de fiche dans le même onglet du navigateur. Les opérations masquées sont signalées. La prévisualisation exige de les réafficher ou de les annuler, comme en C2. Les formulaires HTML permettent aussi la préparation, les actions collectives, la création de plusieurs profils, la correction, la confirmation et l’abandon sans JavaScript. La persistance locale entre navigations et la projection interactive en fiche utilisent JavaScript.

## Modèle, atomicité et sécurité

La migration `0030_fonction_profil_propose` ajoute une clé étrangère facultative et protégée de la fonction vers le profil. Les fonctions présentes en 0029 commencent sans profil proposé. Une association modifiée dans le référentiel laisse intactes les appartenances déjà enregistrées. Une fonction encore liée protège le profil contre sa suppression.

La fonction seule suit le service validé en C2. Pour un lot combiné, le serveur relit la prévisualisation de fonctions, vérifie les propositions choisies et prépare une confirmation commune. Les cases de confirmation couvrent les fonctions, les retraits et les modifications personnelles concernés. L’application des changements, les journaux et les conséquences de sécurité appartiennent à la même transaction.

La prévisualisation calcule le résultat avec le service d’écriture sous un point de sauvegarde annulé. Pour un profil partagé, chaque titulaire reçoit un bilan tenant compte des attributions directes, des autres profils actifs et des dépendances du catalogue. Le calcul porte sur l’ensemble du lot avant d’appliquer les révocations de sessions et les changements de mot de passe requis.

Le serveur conserve une confirmation d’habilitations active par auteur, avec expiration à trente minutes. À la confirmation, il vérifie les droits, les cibles, les révisions, les appartenances et les associations pertinentes. Les contrôles existants couvrent notamment les comptes techniques, les profils archivés, le groupe réservé, le dernier administrateur et les comptes sensibles. Le navigateur stocke le brouillon en `sessionStorage` avec une clé dérivée de la session et de la matrice. Une révision obsolète impose de revoir l’opération.

Les principaux points d’entrée sont [les vues des matrices](../app/planning/matrices_habilitations.py), [les confirmations et formulaires](../app/planning/habilitations.py), [le service des lots](../app/planning/services/lots_habilitations.py), [le calcul des droits](../app/planning/services/droits.py), [les propositions de fonctions](../app/planning/services/fonctions_collectives.py) et [le brouillon navigateur](../app/planning/static/planning/js/matrices_habilitations.js).

## Corrections issues de la revue indépendante

| Point vérifié | Conclusion et correction |
| --- | --- |
| Révision à l’ouverture de la fiche | L’omission du champ permettait de préparer un remplacement complet des droits sur un état périmé. Les parcours personnel et administratif exigent la révision et relisent l’état du compte dans la transaction de préparation. En cas d’écart, la fiche affiche l’état courant sans reprendre la saisie périmée. |
| Révision à l’ouverture d’un profil partagé | Une modification concurrente du profil pouvait être écrasée par une prévisualisation préparée depuis l’ancien formulaire. La révision du profil est contrôlée dans la transaction avant l’aperçu pour les modifications et les actions d’état. La création suit son parcours existant. |
| Opérations masquées | Le compteur et le réaffichage existaient. La prévisualisation pouvait néanmoins inclure les cellules filtrées. Le bouton est désormais bloqué et le serveur vérifie les cellules dans le périmètre des filtres transmis. |
| Couverture JavaScript | Les deux cas existants testaient l’effacement ciblé et le symbole. Trois scénarios supplémentaires exercent les interactions de la matrice pour la reprise des lots et des compteurs entre onglets, le blocage des opérations masquées ou obsolètes et la portée des actions collectives. |

La protection de confirmation après l’aperçu continue de vérifier l’état
des droits et des titulaires. Les nouveaux tests Django exercent les
refus avant aperçu et les parcours autorisés avec une révision courante.

## Validations de la livraison visuelle précédente

| Vérification | Réussis | Ignorés | Résultat |
| --- | ---: | ---: | --- |
| Django standard, 973 tests | 940 | 33 | 60,393 s, aucun échec ni erreur |
| Django sur fichier SQLite, 973 tests | 972 | 1 | 83,225 s, aucun échec ni erreur |
| Tests ciblés de la livraison initiale C3 sur fichier | 19 | 0 | Réussis |
| JavaScript, cinq fichiers de tests | 22 | 0 | Réussis |
| Sauvegarde et restauration | 2 | 0 | Réussis |

La configuration standard ignore 32 cas nécessitant le fichier SQLite et un diagnostic historique SSUAP/INC déjà suspendu dans C2. Sur fichier, seul ce diagnostic reste ignoré. Lors de la livraison initiale, le premier passage sur fichier a identifié un défaut de fixture dans le nouveau test concurrent. Le nettoyage entre tests transactionnels effaçait une permission issue d’une migration de données. Le test initialise maintenant sa permission fictive. La course entre les deux administrateurs a ensuite validé une seule confirmation, une attribution de fonction et une attribution de profil journalisées.

La validation inclut `collectstatic --noinput`, les migrations sur une installation neuve, la montée depuis 0029 avec vérification des données existantes, `check --database default`, `makemigrations --check --dry-run` et `git diff --check`. Les tests ciblés couvrent aussi les sources multiples, les dépendances, les gains sensibles, les conflits de titulaires ou d’association, les propositions ignorées, les contrôles d’accès directs, l’expiration, le remplacement et le rejeu.

## Mesures SQL

Mesures avec le client de test Django pour les pages et autour du service transactionnel pour les aperçus. Les deux populations comprennent respectivement 15 et 100 agents fictifs.

| Parcours | 15 agents | 100 agents |
| --- | ---: | ---: |
| Matrice Profils attribués | 14 | 14 |
| Matrice Habilitations individuelles | 14 | 14 |
| Matrice Gestion des profils | 10 | 10 |
| Fiche administrative de l’agent | 14 | 14 |
| Aperçu de modification d’un profil partagé | 47 | 45 |
| Aperçu combiné fonction et profil pour tous les agents | 64 | 64 |

Ces mesures portent sur le nombre de requêtes. Le nombre de cellules HTML et la taille du bilan par titulaire augmentent avec l’effectif et le catalogue. Le jeu de mesure utilise un profil partagé et une fonction associée.

## Revue visuelle corrective dans Firefox

La revue a utilisé une instance locale isolée, peuplée d’agents fictifs.
Les écrans ont été ouverts dans Firefox à 1440 × 900, 390 × 844 et 320 × 740.
Les captures de contrôle ont été examinées en clair et en sombre.
Le défilement est resté interne aux matrices aux deux largeurs mobiles.
Les pages Fonctions et Qualifications de C2 et les fiches de C1 ont servi
de référence pour les champs, les cartes, les en-têtes et les actions.

| Écran ou interaction | Écart constaté et correction |
| --- | --- |
| Trois matrices, recherche et actions collectives | La gestion des profils et les commandes collectives utilisaient des contrôles disparates. La recherche reprend le champ, le panneau de filtres et la réinitialisation de C2. Les actions emploient des boutons communs et les droits sont regroupés dans la liste de choix. Les onglets s’alignent sur deux colonnes en petit écran. |
| Création en matrice | Le premier formulaire imposait de parcourir le catalogue avant de voir la ligne créée. **Ajouter un profil** insère la ligne dans la matrice et place le focus sur le nom. Le premier essai à 320 pixels a aussi révélé un recouvrement par la barre de validation. Le défilement centre désormais le champ, au-dessus de la barre. |
| Création, modification et titulaires d’un profil | Les sorties Django brutes présentaient des cases serrées, un champ Description peu intégré et des boutons hétérogènes. Les droits sont regroupés par domaine, les champs adoptent la mise en forme commune et les titulaires sont repliables dans le panneau. Le retour préserve le filtre et le tri de gestion. |
| Administrateurs Dispo et référentiel des fonctions | Le profil réservé a une carte dédiée en lecture seule et une liste repliable de titulaires. La liste et le champ facultatif du référentiel reprennent déjà la structure C1. Leur rendu et la relation affichée ont été vérifiés. |
| Fiche, projection et propositions | Les regroupements homonymes rendaient l’état actuel difficile à distinguer de l’édition. Les droits effectifs actuels et projetés ont des titres distincts. Les cases et les provenances sont alignées. La proposition reste décochée, dans une carte, depuis la matrice et depuis la fiche. |
| Aperçus, corrections, abandons et erreurs | Les états avant et après étaient affichés dans des listes brutes. Ils utilisent désormais des cartes côte à côte sur grand écran, empilées en mobile. Les conséquences se déplient par titulaire. Les confirmations, corrections et abandons reprennent la hiérarchie des boutons existants. Une confirmation consommée affiche une carte d’erreur et un retour. |
| Parcours sans JavaScript | Les contrôles HTML et les boutons restent utilisables. Le formulaire de création de secours présente les droits par domaine et maintient les valeurs lors d’une correction. |

Les contrôles ont exercé la préparation et la reprise de brouillons entre
onglets, le réaffichage obligatoire des cellules masquées, le retour filtré
du panneau de profil, les aperçus individuels et collectifs, la proposition
depuis la fiche, l’aperçu commun, la correction, l’abandon et le rejeu HTTP
404. Avec JavaScript désactivé dans un profil Firefox séparé, la création,
la reprise, la correction et la confirmation ont abouti. Une action collective
a également produit son aperçu. Sans JavaScript, le brouillon navigateur et
la projection instantanée laissent place aux formulaires et aperçus serveur.

Après les deux suites globales, le dernier ajustement a uniquement changé
le défilement JavaScript qui rend visible le champ de création. Le candidat
livré a ensuite passé les 23 tests ciblés sur fichier SQLite,
`collectstatic`, les 22 tests JavaScript et le contrôle Firefox de ce champ.
À 320 × 740, le champ focalisé se terminait à 388 pixels et la barre
commençait à 608 pixels.

| Situation | Capture |
| --- | --- |
| Droits directs et héritage, bureau clair | [Matrice des droits](captures/mission-04-quinquies-c3/revue-visuelle/matrice-droits-bureau.png) |
| Sélection et action collective, mobile sombre | [Action collective](captures/mission-04-quinquies-c3/revue-visuelle/profils-actions-collectives.png) |
| Nouvelle ligne focalisée, 320 × 740 | [Création en matrice](captures/mission-04-quinquies-c3/revue-visuelle/nouvelle-ligne-320.png) |
| Champs et groupes de droits, mobile clair | [Formulaire de profil](captures/mission-04-quinquies-c3/revue-visuelle/formulaire-profil.png) |
| Informations et associations, bureau sombre | [Panneau de profil](captures/mission-04-quinquies-c3/revue-visuelle/panneau-profil.png) |
| Profil réservé, mobile clair | [Administrateurs Dispo](captures/mission-04-quinquies-c3/revue-visuelle/administrateurs-dispo.png) |
| Projection distincte, bureau clair | [Droits projetés dans la fiche](captures/mission-04-quinquies-c3/revue-visuelle/projection-fiche.png) |
| Proposition explicite depuis la fiche, mobile sombre | [Proposition de profil](captures/mission-04-quinquies-c3/revue-visuelle/proposition-fiche.png) |
| Bilan commun et conséquences, bureau sombre | [Confirmation commune](captures/mission-04-quinquies-c3/revue-visuelle/confirmation-commune.png) |
| Confirmation consommée, 320 × 740 | [État indisponible](captures/mission-04-quinquies-c3/revue-visuelle/confirmation-indisponible.png) |
| Formulaire de secours, 320 × 740 | [Création sans JavaScript](captures/mission-04-quinquies-c3/revue-visuelle/creation-sans-javascript.png) |

## Dernière correction ciblée

| Écart | Correction vérifiée |
| --- | --- |
| Création en matrice | La ligne préparée affiche un tiret neutre ou une coche verte. Un second clic retire la préparation. Les boutons conservent leur état accessible et le champ du nom reçoit le focus. Deux profils ont été préparés dans le même lot. |
| Panneau de profil | Le panneau s’ouvre sur la matrice avec le nom, la description, l’état, les titulaires et les fonctions associées. Il présente les actions d’état selon les conditions existantes. L’édition du contenu en habilitations se fait dans la matrice. La modification du nom a été confirmée en conservant les deux profils en préparation, la recherche et le tri. Le lien garde la page complète comme secours sans JavaScript. |
| Droits directs et hérités | Le bouclier bleu ouvre la provenance au clic et à la touche Entrée. La source reste accessible pendant une attribution ou un retrait direct. La coche, le tiret et la croix suivent l’état de l’attribution directe. |
| Colonnes sur mobile | Les intitulés courts restent sur une ligne et les noms composés se replient entre leurs mots. Aux trois dimensions, le défilement a conservé la position de l’en-tête et de la colonne Nom et la largeur du document est restée égale à celle du viewport. |

Le formulaire du panneau transmet une révision obligatoire. Le serveur
reprend lui-même le contenu courant du profil pour ne modifier que le
nom et la description. Le parcours de prévisualisation et de confirmation
demeure commun. Le test vérifie les refus sans révision, avec une
révision périmée ou sans autorisation, ainsi que la conservation des droits.

Les quatre parcours ont été vérifiés dans Firefox en clair et en sombre
à 1440 × 900, 390 × 844 et 320 × 740. Les captures suivantes proviennent
du candidat `mission-04-quinquies-c3-final`.

- [Création en matrice et droits préparés à 320 pixels](captures/mission-04-quinquies-c3/quatre-corrections/creation-symboles-320-sombre.png)
- [Panneau intégré à 320 pixels](captures/mission-04-quinquies-c3/quatre-corrections/panneau-integre-320-sombre.png)
- [Panneau intégré et contexte de matrice sur ordinateur](captures/mission-04-quinquies-c3/quatre-corrections/panneau-integre-1440-clair.png)
- [Symboles des droits directs et hérités](captures/mission-04-quinquies-c3/quatre-corrections/droits-directs-herites-1440-clair.png)
- [Colonnes figées à 390 pixels pendant le défilement interne](captures/mission-04-quinquies-c3/quatre-corrections/colonnes-figees-390-clair.png)

### Validations exécutées sur l’image finale

| Vérification | Réussis | Ignorés |
| --- | ---: | ---: |
| Django standard, 974 tests | 941 | 33 |
| Django sur fichier SQLite, 974 tests | 973 | 1 |

Les deux suites globales sont passées sans échec ni erreur, respectivement
en 60,551 s et 83,220 s. Les nombres de requêtes SQL des parcours mesurés
sont identiques aux chiffres du tableau précédent. La construction des
fichiers statiques, les migrations, le contrôle Django sur la base de test
et la vérification des migrations ont réussi. Les 22 tests JavaScript ont
été rejoués sur les sources intégrées à l’image finale. `git diff --check`
est passé. Les essais de sauvegarde et restauration documentés plus haut
proviennent de la livraison précédente.

À la livraison technique, la validation tactile sur smartphone physique et l’acceptation humaine restaient à la charge du responsable. Elles sont désormais acquises. Le stockage privé du navigateur et sa disponibilité conditionnent la reprise automatique des brouillons après navigation. L’interface signale une impossibilité de stockage. La revue, la sauvegarde, le déploiement local éventuel et le commit relèvent des étapes ultérieures placées sous le contrôle du responsable.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.

## Validation humaine definitive

Validation effectuee le 7 decembre 2026 sur AsthePC et smartphone physique.

Image acceptee :
- Tag : dispo-local-web:mission-04-quinquies-c3-final
- SHA256 : 922a54326328be14d9e2c1bc6ee1426bb17dee705d139275079280f7727a886c
- Migration : 0030_fonction_profil_propose

La premiere recette humaine a valide 45 controles sur 45.
Deux ecarts ergonomiques constates ensuite ont motive une revue
visuelle corrective et une derniere serie de corrections.

La recette humaine finale valide 18 controles sur 18 :

- Creation dynamique des profils : 5/5.
- Panneau de gestion des profils : 5/5.
- Symboles des habilitations : 4/4.
- Smartphone physique et presentation : 4/4.

Les themes clair et sombre ont ete verifies.
Aucune anomalie bloquante restante.

Le deploiement local de l'image finale a ete valide :
- HTTP 302 conforme.
- Aucune migration supplementaire.
- Verification Django sans anomalie.
- Aucun changement de modele non migre.
- Gunicorn gthread operationnel.

Sauvegarde prealable au deploiement :
avant-quinquies-c3-final-<horodatage>

Integrite SQLite et empreintes SHA256 verifiees.
Aucune restauration reelle de cette sauvegarde n'a ete necessaire.

### Evolutions ergonomiques reportees a sexies

- Harmoniser la position des boutons d'ajout en prenant l'annuaire
  comme reference.
- Etudier la creation d'un agent dans un panneau integre a l'annuaire.
- Permettre la reorganisation personnelle des colonnes et categories
  dans toutes les matrices.
- Privilegier les poignees permanentes de glisser-deposer, avec un
  mode de reorganisation explicite si necessaire.
- Mutualiser le mecanisme et conserver les preferences par utilisateur,
  entre les connexions et les appareils.
- Preserver les brouillons et les referentiels communs.

Ces evolutions ne remettent pas en cause l'acceptation de C3.

C3 est valide techniquement, fonctionnellement et visuellement.
