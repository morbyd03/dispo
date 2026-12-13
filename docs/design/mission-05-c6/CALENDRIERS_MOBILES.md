# C6.2-D · Comparaison des calendriers mobiles

L’espace **03 · Calendriers mobiles** compare l’application actuelle, B08
et la proposition C6 aux formats smartphone. Il prépare les arbitrages
**G7** (commandes et navigation mobiles) et **G16** (présentation des
calendriers), applique **G8** et présente le sélecteur intégré
**G17** (Date / Heure / Minute), décidé dans son principe. Il représente
aussi les parcours des observations **C6-O03** et **C6-O04**.
Le responsable a validé la recette humaine finale : G7, G8, G16 et G17
sont arbitrés et constituent les valeurs de référence de la proposition.
Limites suivies : C6.2-D-O01 et VER-17 à VER-20 (aucune vérification
physique n’a encore été effectuée).
[Décisions sur les calendriers mobiles](../../audits/mission-05-c6/ARBITRAGES.md#décisions-sur-les-calendriers-mobiles)

## Rendus et fidélité

| Rendu | Nature |
|---|---|
| Application actuelle | Reproduction statique avec les feuilles réelles de l’application : en-tête, menu « … » d’origine avec « Détail des créneaux » et « Légende », frise verticale, mois, barre temporelle sur deux lignes, `+` flottant, formulaire actuel. Le JavaScript applicatif n’est pas chargé : aucune clé de l’application n’est écrite. |
| B08 | Galerie B08 originale, ouverte sur « Mes disponibilités ». Seul son thème est aligné sur la galerie, par sa propre préférence `dispo-sexies-b:theme`. B08 n’a ni vue Mois personnelle sur mobile ni parcours d’autrui configurable. |
| Proposition C6 | Maquette interactive : vues Jour, Semaine et Mois, gestes de balayage, menu « … », gestion et consultation d’autrui, détail d’un créneau, formulaire de déclaration et de modification, sélecteur intégré. |

Les données sont fictives : centre de Valmont, agents BERNARD Hugo,
MARTIN Léa, PETIT Inès et ROUX Karim. La semaine de référence va du 14 au
20 décembre 2026 (aujourd’hui le 16, date sélectionnée le 17). Les
journées du 25 octobre 2026 (heure répétée) et du 28 mars 2027 (heure
inexistante) sont calculées dans le fuseau Europe/Paris.

## Scénarios et réglages

Neuf scénarios : Jour, Semaine, Mois, Gestion d’autrui, Consultation
d’autrui, Menu « … » ouvert, Déclaration, Modification et Changement
d’heure. La proposition reste navigable depuis chacun.

- **G7** : barre temporelle (une ligne, deux lignes, compacte), vues
  (mots, lettres, points), libellé de période, emplacement du « … »,
  présentation du menu (liste ancrée ou feuille basse), « Déclarer »
  (flottant ou dans la barre), sélecteur d’agent (en-tête ou ligne).
- **G16** : retrait et arrondi des créneaux, calendrier bord à bord ou
  en carte, mini-frises du mois.
- **Contexte de simulation** : zones système « Navigateur » ou « PWA
  installée ». La seconde ajoute 47 px en haut et 34 px en bas. C’est
  une **approximation** des encarts réels, appliquée à la seule
  proposition (le rendu actuel utilise `env(safe-area-inset-*)`, non
  simulable dans un cadre).
- **C6-O03 (étendu)** : préférence « Toucher une journée ouvre »
  indépendante pour chaque vue.
  - Depuis le Jour : vue actuelle (défaut), Semaine ou Mois.
  - Depuis la Semaine : vue actuelle, Jour (défaut) ou Mois.
  - Depuis le Mois : vue actuelle, Jour (défaut) ou Semaine.

  « Vue actuelle » sélectionne la date sans changer d’affichage ; la date
  est toujours conservée. Le réglage se trouve dans le menu « … » de
  chaque vue, avec une coche sur le choix actif. Dans la galerie, il
  reste local ; l’ancienne préférence du mois est relue. Dans
  l’application, il relèvera des préférences personnelles du compte
  (C6.4c). Le même menu propose de masquer ou d’afficher le sélecteur
  Jour / Semaine / Mois. Cette préférence est commune aux trois vues et
  le sélecteur est visible par défaut. Une fois masqué, sa ligne
  disparaît entièrement et les trois vues restent proposées dans le menu.
  La préférence figure dans la synthèse et suit la réinitialisation.
  Le réglage de destination ne concerne que le bandeau des jours et les cases du mois :
  le toucher d’un horaire libre, qui ouvre dans l’application la
  déclaration préremplie, n’est pas reproduit par la maquette et doit
  rester intact (non-régression C6.4c).
- **C6-O04** : liste compacte (Aujourd’hui, Aller à une date, densité,
  destination de la journée touchée, Copie dates selon les droits), sans « Détail
  des créneaux » ni légende. Le détail d’un créneau reste accessible en
  le touchant.

Formats : 430 × 932, 390 × 844, 360 × 780, 320 × 740 et 320 × 568.
La synthèse Markdown reprend réglages, avis, les trois préférences C6-O03 et
contexte de simulation.

## Sélecteur intégré Date / Heure / Minute

Composant autonome : `selecteur-roues.mjs` et `selecteur-roues.css`.

- Chaque borne (Début, Fin) présente deux boutons, Date et Heure, sans
  champ de saisie : aucun clavier virtuel ne s’ouvre. Les deux ouvrent
  la même feuille, le focus étant placé sur la roue touchée.
- Trois roues à défilement natif (inertie et alignement par
  `scroll-snap`), pas d’une minute, roues indépendantes et sans retenue.
- Récapitulatif vivant avec l’année. Libellés « Aujourd’hui »,
  « Demain », puis jour abrégé ; année ajoutée hors de l’année courante.
- « Valider l’heure » fige les roues puis lit la valeur sous le bandeau,
  y compris pendant un défilement rapide. Fermer, Échap ou toucher hors
  de la feuille annulent sans rien modifier.
- Date éloignée : le bouton du mois ouvre le mini-calendrier de
  l’application, avec ses vues de choix du mois et de l’année.
- 24:00 n’est proposé qu’en fin (minute figée à 00). Si la date de début
  dépasse celle de fin, la date de fin suit, comme dans le formulaire
  actuel. Aucune limite de date n’est ajoutée.
- Clavier physique et technologies d’assistance : roues
  `role="spinbutton"` avec `aria-valuetext` ; ↑ ↓, Page précédente /
  suivante (±7 jours, ±6 h, ±10 min), Début et Fin.
- À 320 × 568, la feuille affiche trois rangs et « Valider l’heure »
  reste visible.

### Changements d’heure : maquette et application

| Cas | Maquette | Application actuelle |
|---|---|---|
| Heure répétée (25 octobre) | Deux entrées explicites « 02 (1) » et « 02 (2) », avec le décalage UTC. | Le formulaire classique retient la seconde occurrence, avec l’avertissement `seconde_occurrence`. Il n’a pas de champ d’occurrence (l’éditeur hebdomadaire en a un). |
| Heure inexistante (28 mars) | 02 barré, inactif et sauté ; report sur 03 signalé. | La saisie souple décale l’heure avec avertissement (`heure_decalee`) ; la saisie stricte la refuse (`heure_inexistante`). |

**Exigence d’intégration à examiner (VER-20)** : la sélection explicite de la
première occurrence demanderait de transmettre l’occurrence depuis le
formulaire classique. Elle n’existe pas aujourd’hui. Aucune règle
métier n’est modifiée par la maquette.

## Recette

Recette Firefox headless (WebDriver BiDi) sur le serveur local de la
galerie :

- galerie : références, cinq formats mobiles, neuf scénarios, avis ;
  espaces 01 et 02 limités aux formats PC ;
- proposition : 9 scénarios × 5 formats en clair et × 2 formats en
  sombre, sans débordement ni chevauchement, cibles d’au moins 44 px,
  sans légende, « Déclarer » selon les droits ;
- références actuelle et B08 en clair et sombre ;
- menu « … », détail d’un créneau, parcours C6-O03 avec préférence relue
  et exportée ;
- sélecteur : ouverture, saisie au clavier, validation et annulation,
  24:00, traversée de minuit, plusieurs journées, validation en cours de
  défilement, indépendance des roues, date éloignée, changements
  d’heure, 320 × 568 ;
- zones système simulées et variantes G7 / G16 représentatives ;
- non-régression des espaces 01 et 02.

### À vérifier sur Android et iPhone réels

Suivi sous VER-17 et VER-18.

Inertie et précision du doigt, coexistence des gestes de roue et de vue,
encarts et barre d’accueil réels en PWA installée, absence effective du
clavier virtuel, TalkBack et VoiceOver, rendu des polices système.

### Constat sur le rendu actuel

Dans la reproduction, le panneau du menu « … » actuel déborde de 8 px à
gauche à 390 px : `min-inline-size: 100%` de `.calendrier-menu` l’emporte
sur la largeur de `.calendrier-menu-mobile`. À confirmer sur
l’application réelle (VER-19). Rien n’est modifié dans l’application.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI), de Codex et
de Claude Code (Anthropic).
