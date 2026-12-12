# Expertise C6.1 · Cadrage de la consolidation C6

Ce répertoire conserve les quatre rapports d'expertise produits pendant
le cadrage C6.1 de la mission 05. Ils servent de base de travail pour
la rédaction du cahier des charges C6.

> **Prévalence.** Le cahier des charges C6 validé, les décisions
> explicites du responsable du projet et les arbitrages du pilotage
> prévalent sur les recommandations de ces rapports. Les rapports ne
> donnent aucune autorisation d'implémentation.

## Identification

- **Auteur de l'analyse** : Claude Code, Opus 5.5.
- **Pilotage** : ChatGPT (OpenAI), sous la responsabilité du responsable
  du projet. La réalisation technique des lots C6 relève de Codex.
- **Date de l'analyse** : nuit du 12 au 13 décembre 2026.
- **Commit de référence** : `a8ced73c12af4a1e19d2edb51e7ce933281eb736`.
- **Branche** : `fonctionnalite/profils-agents`.
- **Méthode** : analyse statique en lecture seule.
- **Statut** : rapports d'expertise, non contractuels. Les
  recommandations ne constituent pas des décisions métier ou techniques
  définitivement validées.

## Contexte

C6 est le lot de consolidation graphique, ergonomique et fonctionnelle
de la mission 05. Il précède les lots E et F et la clôture de la
mission 05. La mission 06 n'est pas anticipée. La galerie B08 est la
référence graphique prioritaire.
[Cadrage C6 dans la feuille de route](../../../ROADMAP.md#c6--consolidation-graphique-ergonomique-et-fonctionnelle) ·
[Ordre de reprise dans la passation](../../PASSATION_CODEX.md#ordre-de-reprise-de-la-mission-05)

Le cadrage C6.1 a été conduit en quatre tâches successives, chacune
remise puis acceptée par le pilotage comme base de travail avant la
suivante.

## Rapports

| Tâche | Rapport | Objectif |
|---|---|---|
| T01 | [Inventaire des observations](T01_INVENTAIRE_OBSERVATIONS.md) | Recenser les observations ouvertes, reportées, partiellement corrigées ou à vérifier depuis le début du projet. Proposer une classe : A (C6), B (avant v0.2), C (après v0.2), D (incertain ou à arbitrer). 50 entrées. |
| T02 | [Comparaison B08 et application](T02_COMPARAISON_B08.md) | Expliquer objectivement la préférence pour le rendu de B08. Comparaison chiffrée, en particulier de la semaine PC et des vues mobiles. Distinguer les écarts graphiques, fonctionnels et ceux hérités de correctifs. |
| T03 | [Architecture graphique et identité](T03_ARCHITECTURE_GRAPHIQUE.md) | Cartographier les feuilles CSS, les dettes et les composants à mutualiser. Proposer des conventions graphiques et repères temporels communs, et une organisation de l'identité diSPo et du centre. |
| T04 | [Synthèse et découpage](T04_SYNTHESE_DECOUPAGE.md) | Proposer le découpage C6.1 à C6.7 et les arbitrages graphiques G1 à G17. Tracer les 50 entrées de T01. Prévoir le point d'entrée des retours des agents. |

Le [registre des arbitrages](ARBITRAGES.md) consigne les orientations
communiquées par le pilotage, les décisions restant à prendre, les
vérifications à réaliser et les errata des rapports.

## Méthode

- Lecture des sources applicatives : gabarits, CSS, JavaScript,
  réglages et point d'entrée Docker.
- Lecture des sources de la galerie B08 (`docs/design/mission-04-sexies-b/`),
  de la feuille de route, de la passation, des rapports de livraison et
  des suivis d'observations.
- Mesures relevées dans les sources, avec références `fichier:ligne`.
- Lecture seule de la branche historique `fonctionnalite/pwa`, sans
  extraction ni fusion.
- Dans les rapports, **[V]** signale un constat vérifié dans les sources
  et **[H]** une hypothèse ou une estimation à confirmer en recette.
  T04 distingue aussi **[O]** (orientation du pilotage), **[R]**
  (recommandation) et **[A]** (arbitrage ouvert).
- Vérification à chaque étape que le dépôt restait inchangé.

## Limites

- **Aucune recette visuelle.** Aucun navigateur ni capture n'a été
  utilisé. Les hauteurs, largeurs et rendus marqués [H] sont des
  estimations à confirmer (1 024 × 800, 320 px, mode sombre, iOS,
  contraste forcé).
- **Aucun test exécuté**, aucun Docker. Les résultats de tests cités
  proviennent des rapports de livraison existants.
- **Styles présumés inutilisés** (T03, I9) : non démontrés, à confirmer
  avant tout retrait. Les classes générées dynamiquement ont été prises
  en compte autant que possible.
- **Retours des agents** de la manœuvre du 13 décembre 2026 : non
  disponibles pendant l'analyse, donc non intégrés.
- **Identité** : aucune ressource graphique n'a été créée ni évaluée.
  Le nouvel emblème sera fourni séparément.
- **Archivage** : T01 a été archivé à partir du fichier de travail dans
  lequel il a été rédigé et soumis. T02 à T04 l'ont été à partir des
  rapports remis. Les notes intermédiaires de collecte ne sont pas
  conservées. Les corrections postérieures figurent dans le registre et
  dans une note en tête de chaque rapport, sans modifier le texte remis.

## Articulation avec le cahier des charges C6

1. Le pilotage et le responsable rédigent le cahier des charges C6 en
   s'appuyant sur ces rapports, notamment la synthèse de T04 (§5).
2. Les retours des agents sont triés selon le point d'entrée proposé
   dans T04 (§4) avant le gel des arbitrages de la maquette C6.2.
3. Les arbitrages G1 à G17 sont tranchés sur la maquette comparative
   C6.2, puis consignés dans le [registre](ARBITRAGES.md) et dans les
   [conventions ergonomiques](../../design/mission-04-sexies-b/CONVENTIONS.md).
4. Chaque sous-lot C6 n'est commencé que sur demande explicite du
   responsable, selon le cahier des charges validé.

C6.1 n'est pas définitivement clôturé tant que les arbitrages, les
retours des agents et le cahier des charges ne sont pas consolidés.
