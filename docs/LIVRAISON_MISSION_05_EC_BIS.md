# Livraison mission 05 · lot E, EC bis — Répétition bornée des motifs

Réalisé le 27 décembre 2026 sur `fonctionnalite/lot-e`, après le commit
de EC (`f97aaa0`, CI « Tests Dispo » réussie).

**EC bis est clos.** Validation visuelle acquise le 27 décembre 2026,
observations ECbis-O01 et ECbis-O02 clôturées. Commit et push sur
`fonctionnalite/lot-e` autorisés, puis lancement de ED. Méthode
de validation du 27 décembre 2026 : tests automatisés ciblés, contrôles
visuels automatisés sur PC et mobile émulé, captures de l’interface
réellement intégrée. La recette humaine reste commune à EB, EC et ED, au
début de EE. Suites globales réservées à la clôture du lot E.

## Origine et arbitrage

Constat après la validation de EC : sur le calendrier des cibles,
« Du… au… », le clic glissé, Maj + clic et l’appui long créaient une
suite d’ancres progressives ; la dernière copie, complète, pouvait
dépasser la date de fin, et le serveur ignorait la période. Le
dépassement est exclu. Entre la suppression de la sélection par période
sur les cibles (option B) et la répétition bornée (option D), le
responsable du projet a retenu D, sous forme d’un sous-lot distinct
avant ED. Règles : [CDC E §6, « Répétition bornée »](CDC_MISSION_05_E.md#répétition-bornée-ec-bis-arbitrage-du-27-décembre-2026).

## Revue visuelle du 27 décembre 2026

- **ECbis-O01 — Messages contextuels obsolètes.** Le message d’ajout de
  la période du 27 au 30 janvier restait affiché après le retrait de
  cette période. Corrections :
  - dans le composant commun, une modification de la sélection sans
    nouveau message efface le message devenu caduc ; la consigne du mode
    « Du… au… » en cours de choix est conservée ;
  - nouvelle commande `effacerMessage()`, appelée par la copie au
    retrait d’une période, à l’effacement global et au changement de
    sources.
- **ECbis-O02 — Encombrement de l’aperçu mobile.**
  - Les avertissements sont repliés à l’ouverture, garanti au montage de
    l’aperçu.
  - Synthèse raccourcie, par exemple « À vérifier : 1 remplacée ·
    4 vidées · jours de semaine décalés · 1 motif incomplet. Détails ».
  - Détail en une phrase par nature, sans le jour de recalage :
    - « Motif source commençant un lundi, copies décalées : jeu 11/03,
      dim 14/03. Accord requis. », limité à quatre dates ;
    - « Motif incomplet en fin de période : copie du 23/01 arrêtée au
      24/01. » ;
    - journées vidées limitées à cinq dates.
  - Taille des caractères inchangée (15 px). Informations essentielles et
    protections conservées : accusé obligatoire, contrôle serveur.
  - Mobile 390 × 844 : replié, le calendrier commence à 316 px ; déplié
    (239 px), la grille reste visible au-dessus de la barre de
    confirmation.
  - Modale PC avertissements dépliés : défilement jusqu’à la dernière
    semaine, au-dessus de la barre collante.

## Réalisation

### Serveur

- Commande `copier` : champ facultatif `periodes`, ajouté seulement
  lorsqu’une période existe. Les commandes sans période et leurs
  empreintes de preuve sont inchangées.
- Vue : `_periodes_copie` lit `periodes=debut/fin,…`. Elle refuse
  explicitement un format invalide, des bornes inversées et des périodes
  qui se chevauchent, et borne la longueur avant tout calcul.
- Moteur (`motif_copie`) :
  - le motif est répété depuis le début de chaque période, au rythme de
    son étendue calendaire, écarts conservés, jusqu’à la fin incluse ;
  - garantie explicite `hors_periode` : aucune journée cible hors de sa
    période ;
  - les collisions entre période et copie manuelle passent par le
    contrôle existant des journées cibles en double ;
  - sans période, le résultat est identique à EB et EC (testé).
- Plafond de 1 500 : compté sur les journées réellement copiées
  (`nombre_journees_cibles`, vérifié contre le motif construit).
- Avertissement `motif_incomplet` pour chaque motif tronqué par la fin
  de sa période.
- Protections inchangées : preuve signée, rejeu idempotent, conflits,
  accusé de décalage (Q4) contrôlé côté serveur, droits, destinations à
  partir de demain.

### Aperçu

- Synthèse « À vérifier » : « N motif(s) incomplet(s) ».
- Détail : « Motif incomplet en fin de période : copie du … arrêtée au
  … », ou « réduite à cette journée ».
- Avec un rythme qui n’est pas multiple de 7, chaque occurrence change
  de jour de semaine. Le détail liste au plus quatre copies décalées.
  L’accusé reste unique et obligatoire.

### Client

- Composant commun `selection_dates.mjs` : deux nouvelles options,
  `plage` et `complement`. Seul le calendrier des cibles de copie les
  utilise. Les sources et le futur ED gardent la sélection date par date
  (contrôlé : glissé sur les sources = trois dates, aucune période).
- `copie_dates.mjs` :
  - « Du… au… », le clic glissé, Maj + clic, Maj + flèche et l’appui
    long créent une période ;
  - un refus explicite, préfixé « Période refusée : », signale un
    chevauchement avec une autre période ou une copie manuelle, ou le
    plafond ;
  - un appui sur une journée couverte affiche « Date non sélectionnable :
    couverte par la période du … au … » et ne retire rien ;
  - quand un changement de sources crée une collision, elle est signalée
    et bloque « Prévisualiser » ;
  - « Tout désélectionner » retire aussi les périodes.
- Liste compacte « Périodes de répétition » sous le calendrier des
  cibles :
  - rythme explicite : « Motif de 3 jours, répété tous les 3 jours depuis
    le début de chaque période, sans la dépasser. » ;
  - une entrée par période, avec l’étiquette « dernier motif incomplet »
    et un bouton « × » (« Retirer la période du … au … ») ;
  - compteur : « 1 copie · 1 période · 17 journées cibles ».
- Les journées couvertes ont un cadre en tirets et une teinte
  d’attention, sans les hachures des dates incompatibles. Un trait plein
  marque le début de chaque motif.
- Ancres manuelles et numéro de semaine inchangés.

## Tests

| Contrôle | Résultat |
|---|---|
| JS (`node --test`) | 144/144 |
| Django, 11 modules liés à la copie, à l’aperçu et aux écritures (après ECbis-O01 et O02) | 196 OK, 6 ignorés |
| Concurrence (`settings_concurrence`) : `test_concurrence_securite`, `test_concurrence_sqlite`, `test_transactions` (avant les corrections de libellés) | 11 OK |
| Contrôles visuels automatisés (PC 1440 × 900, mobile 390 × 844, clair et sombre), dont ECbis-O01, ECbis-O02 et défilement PC | 51/51, aucune erreur JS |

Nouveaux tests serveur :

- période bornée sans dépassement, avec confirmation et témoin
  intact le lendemain ;
- motif discontinu avec ancre manuelle ;
- refus explicites (collision, chevauchement, bornes inversées, format,
  avant demain) ;
- plafond ;
- moteur : troncature, identité sans période, codes d’erreur et
  décompte du plafond comparé au motif construit.

Nouveaux tests JS : rythme, troncature, motif discontinu, collisions,
compteur. Le test « ancres par période », qui décrivait le comportement
écarté par l’arbitrage, est remplacé. `appliquerPlage` reste couvert
par les tests du composant commun.

Les suites globales n’ont pas été exécutées : elles sont réservées à la
clôture du lot E.

## Captures

`docs/captures/mission-05-ecbis/` :

| Capture | Contenu |
|---|---|
| `ecbis-pc-deux-periodes-clair` | Deux périodes, liste compacte, rythme, message d’ajout |
| `ecbis-pc-journee-couverte-clair` | Appui sur une journée couverte : période conservée |
| `ecbis-pc-refus-collision-clair` | « Période refusée : elle chevauche la période … » |
| `ecbis-pc-periode-et-copie-clair` / `-sombre` | Période et copie manuelle, sans message caduc (ECbis-O01) |
| `ecbis-pc-apercu-replie-clair` / `-sombre` | Aperçu PC, avertissements repliés |
| `ecbis-pc-apercu-deplie-clair` / `-sombre` | Aperçu PC, avertissements dépliés |
| `ecbis-pc-apercu-deplie-fin-clair` / `-sombre` | Modale PC défilée jusqu’à la dernière semaine |
| `ecbis-mobile-periode-clair` / `-sombre` | Appui long, liste et bouton de retrait au doigt |
| `ecbis-mobile-apercu-replie-clair` / `-sombre` | Aperçu mobile, avertissements repliés (ECbis-O02) |
| `ecbis-mobile-apercu-deplie-clair` / `-sombre` | Aperçu mobile, avertissements dépliés, calendrier visible |

## Décisions de réalisation

- Les périodes adjacentes sont admises ; tout chevauchement de dates est
  refusé, même sans journée copiée en commun, comme au serveur.
- Pendant un glissé, l’aperçu du geste montre la plage brute. Le refus
  éventuel est annoncé au relâchement.
- Un changement de sources conserve les bornes des périodes et
  recalcule leur contenu et le rythme affiché. Une collision qui en
  résulte est signalée et bloque la prévisualisation.

## Limites

- Ressenti tactile de l’appui long sur appareil réel : à vérifier lors
  de la recette commune au début de EE.
- Observations ergonomiques mineures à regrouper pour l’harmonisation
  finale : sur mobile, l’étiquette « dernier motif incomplet » passe sur
  deux lignes dans l’entrée de la liste.

## Validations attendues

Aucune : EC bis est validé. ED fera l’objet de sa propre validation.

Réalisation avec Claude (Anthropic), sur la conception menée avec
ChatGPT (OpenAI) et Codex.
