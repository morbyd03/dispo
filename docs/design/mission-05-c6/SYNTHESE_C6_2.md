# C6.2 · Synthèse des décisions pour l’intégration applicative

Cette fiche résume, pour la reprise par Codex, les décisions graphiques et
ergonomiques validées pendant les sept lots de C6.2 (A à G). Elle
n’ajoute aucune décision. **Le registre fait foi** : en cas d’écart, il
prévaut. Les choix provisoires mémorisés dans la galerie ou dans un
export Markdown ne sont pas des décisions.
[Registre des arbitrages](../../audits/mission-05-c6/ARBITRAGES.md) ·
[Galerie et fiches détaillées](README.md) ·
[Conventions B08](../mission-04-sexies-b/CONVENTIONS.md)

C6.2 est clôturé le 14 décembre 2026. Les maquettes restent la référence
visuelle : chaque fiche de lot indique les mesures, les captures et les
écarts de reconstitution.

## Principes transversaux

- **B08** est la référence graphique prioritaire (ACC-03). Les styles
  restent en CSS natif, sans changement de framework (ACC-04).
- **Mutualisation** :
  - composants communs et variables sémantiques (ACC-05) ;
  - une règle se remplace dans son fichier responsable, plutôt que de
    s’ajouter en surcharge (ACC-06).
  - Les styles que les maquettes dupliquent, comme la navigation G10
    des espaces 02, 04 et 06, se mutualisent en C6.3.
- **Comportements conservés** : les fonctionnalités, habilitations,
  protections et comportements métier existants ne changent pas
  (ORI-04).
- **Accessibilité** (ACC-11) : focus cohérent et distinct de la
  sélection, contrastes, cibles tactiles, champs mobiles à 16 px,
  `prefers-reduced-motion`, contraste forcé.

## Dimensions de référence communes

| Élément | Valeur | Source |
|---|---|---|
| En-tête PC | 64 px | G10 |
| En-tête mobile | 56 px (valeur actuelle de l’application, plus la zone de sécurité) | Décision C6.2-G |
| Liens du menu latéral | 13 px, gris secondaire ; groupes en capitales espacées de 10 px ; repère actif en barre arrondie de 3 px | G10 |
| Repli du menu latéral | Automatique sous 1 100 px ; déploiement superposé au survol, fermeture à 350 ms ; choix manuel prioritaire et mémorisé ; aucun survol sur écran exclusivement tactile | G15 |
| Texte administratif | 14 px ; titres de page de 20 px, de section de 16 px ; champs à 16 px sur mobile | G9 |
| Lignes de tableau administratif | 40 px au moins | G12 |
| Frise PC | Ligne de 52 px, créneaux de 42 px, marge de 5 px, arrondi de 4 px ; colonne des jours de 100 px | G1, G5 |

Écart connu : dans la galerie, les propositions des espaces 04 et 05
appliquent aussi 64 px à l’en-tête mobile. L’intégration suit les 56 px
de référence.

## Décisions par lot

| Lot | Objet | Décisions validées | Lot d’intégration |
|---|---|---|---|
| C6.2-A | Socle de la galerie et inventaire des matrices | Galerie comparative validée sur captures. C6-O01 et C6-O02 concernent les cinq matrices. [Inventaire](INVENTAIRE_MATRICES.md) | — |
| C6.2-B | Frises PC | G1 à G5. G11 : cadre orange continu autour de la journée sélectionnée, compatible avec les repères rouges du jour courant (G4). Non déclaré sans hachures, distinct d’IND (G2). Quadrillage C5 à deux niveaux (G3). [FRISES_PC](FRISES_PC.md) | C6.4a |
| C6.2-C | Commandes et navigation PC | G6 : barre intégrée à la carte, « + Déclarer » à droite, bouton de période avec icône, « Aujourd’hui », « Copie dates ». G8 : légende supprimée partout, sans substitut. G10 et G15. [COMMANDES_NAVIGATION](COMMANDES_NAVIGATION.md) | C6.4b, C6.3 |
| C6.2-D | Calendriers mobiles | G7 : barre temporelle sur deux lignes, menu « … » en liste ancrée, « Déclarer » flottant. G16 : retrait et arrondi de 4 px, bord à bord, piste de 24 h dans le mois. G17 : sélecteur Date / Heure / Minute à trois roues. C6-O03 : préférence de destination par vue et sélecteur de vues masquable. C6-O04 : menu secondaire compact. [CALENDRIERS_MOBILES](CALENDRIERS_MOBILES.md) | C6.4c |
| C6.2-E | Composants administratifs | G9. G11 (administration) : fond neutre et barre latérale foncée, focus bleu distinct. G12 a : séparateurs fins, une carte par bloc. E-O01 : annuaire mobile densifié. E-O02 : menu « … » des listes mobiles. C6-O05 : crayon de l’Identité. [COMPOSANTS_ADMINISTRATIFS](COMPOSANTS_ADMINISTRATIFS.md) | C6.3b |
| C6.2-F | Matrices | Proposition C6 (`884b43f`) avec les corrections O01 à O03 : identification fixe, masquage et redimensionnement des colonnes, compactage, mode étendu, panneau **Colonnes visibles**, archives compactes, menus secondaires, préférences par matrice, intitulés horizontaux. [MATRICES](MATRICES.md) | C6.3b |
| C6.2-G | Identité visuelle | G13 b : logo du centre à la place de l’emblème, avec la mention diSPo et son repère ; emblème B08 sans logo ; gamme à 16 px, 24-32 px et 40 px et plus. G14 b : « diSPo » fixe. Favicon et icônes PWA toujours diSPo. [IDENTITE_VISUELLE](IDENTITE_VISUELLE.md) | C6.5, jalon PWA |

## Points d’attention pour l’intégration

- **G17** : la suppression définitive de la saisie manuelle sur mobile
  attend la recette physique (VER-17). La saisie clavier sur PC ne
  change pas.
- **C6-O03** : la préférence est mémorisée dans le compte de l’agent
  (C6.4c). Non-régression obligatoire : toucher un horaire libre en vue
  Jour ou Semaine ouvre toujours la déclaration préremplie.
- **Matrices** : habilitations, protections et confirmations
  existantes conservées (ORI-04), contrôlées côté serveur.
- **Identité** :
  - `DISPO_NAME` n’est ni modifié ni supprimé avant C6.5 ;
  - le mécanisme sécurisé de `DISPO_LOGO` est conservé ;
  - affichage facultatif du logo du centre dans la page Menu mobile, à
    intégrer sans nouvelle maquette.

  [Devenir de `DISPO_NAME`](IDENTITE_VISUELLE.md#devenir-de-dispo_name-et-compatibilité-pour-c65)
- **B08 dans la galerie** : le comparateur rétablit les préférences
  locales de la galerie B08 originale après l’avoir consultée
  (`b08-apercu.mjs`). Ce mécanisme reste propre à la galerie.

## Suivi encore ouvert

Ces éléments ne sont pas clos par la clôture de C6.2 :
- **Observations** :
  - C6-O03 à intégrer (C6.4c) ;
  - C6-O05 à intégrer (C6.3b ou correctif dédié) ;
  - C6-O06, étude avant la v0.2 ;
  - C6.2-D-O01, sans suite tant que la variante concernée n’est pas
    retenue.
- **Vérifications** : VER-01 à VER-22. Physiques et applicatives
  notamment : VER-14 à VER-18, VER-21 (matrices), VER-22 (identité).
- **Décisions hors graphisme** : DEC-02 à DEC-08 (cahier des charges,
  pistes E2, confidentialité, conservation, historique).

Travaux réalisés avec la collaboration de ChatGPT (OpenAI), de Codex et
de Claude Code (Anthropic).
