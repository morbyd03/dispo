# C6.1-T01 · Inventaire des observations ouvertes (rapport en lecture seule)

## Identification

- **Auteur de l'analyse** : Claude Code, Opus 5.5.
- **Date de l'analyse** : nuit du 12 au 13 décembre 2026.
- **Commit de référence** : `a8ced73c12af4a1e19d2edb51e7ce933281eb736`.
- **Branche** : `fonctionnalite/profils-agents`.
- **Méthode** : analyse statique en lecture seule.
- **Statut** : rapport d'expertise, non contractuel.
- Les recommandations ne constituent pas des décisions métier ou techniques
  définitivement validées.

[Index de l'expertise](README.md) · [Registre des arbitrages](ARBITRAGES.md)

> **Note d'archivage.** Texte reproduit sans modification à partir du
> fichier de travail dans lequel le rapport T01 a été rédigé et soumis
> pendant la session. Les « 4 éléments non suivis » cités correspondent à
> quatre entrées de `git status`, soit sept fichiers : le dossier
> `maquettes-c3-pc/` en contient quatre. Les corrections ultérieures sont
> consignées dans le [registre des arbitrages](ARBITRAGES.md#corrections-et-errata).

## Contexte

Mission de cadrage C6 (mission 05), tâche T01 uniquement. Le but est de recenser
les observations ouvertes, reportées, partiellement corrigées ou à vérifier
depuis le début du projet, et de proposer pour chacune une classe A/B/C/D
avant que le responsable arrête le périmètre de C6. Ce document est le
livrable : il n'y a aucune modification à faire. T02 à T04 ne sont pas commencées.

## État du dépôt (vérifié au début et à la fin)

- Branche `fonctionnalite/profils-agents`, HEAD `a8ced73c12af4a1e19d2edb51e7ce933281eb736` : conforme.
- Index vide, aucune modification suivie. Il y a 4 éléments non suivis, auxquels je n'ai pas touché :
  la capture de la racine, `maquettes-c3-pc/`, `docs/captures/mission-05-c2/selecteur-mois-1440-sombre.png`
  et `docs/captures/mission-05-d/roues-320-sombre.png`.
- Aucun test, aucun Docker, aucun accès à Morbox, aucun fichier écrit dans le dépôt.

## Décisions de référence C6 (commit a8ced73)

- C6 = consolidation graphique, ergonomique et fonctionnelle. Elle passe avant E, F, la clôture de la mission 05, puis la mission 06 (l'anticipation 06-A est annulée).
- B08 est la référence graphique prioritaire. Les choix structurants, dont l'emblème et le logo, restent soumis à validation.
- D-O07, la fin de la recette physique de D et les corrections résiduelles de D sont affectées à C6.
- V02-UI-01 : C6 pose la direction graphique et corrige les composants communs retenus. La vérification transversale finale reste dans le jalon v0.2.
- Avant de fixer le périmètre : faire le bilan de la présentation du 13/12/2026, puis l'inventaire (cette tâche), avec trois échéances (C6 / avant v0.2 / ultérieur).

Pour rester lisible, chaque ligne regroupe les colonnes 4 et 5 (état vérifiable et correction déjà réalisée).
Nature : **F** fonctionnelle, **E** ergonomique, **T** technique, **Doc** documentaire, **S** sécurité.
Cx = complexité relative, NR = risque de non-régression (f/m/é = faible/moyen/élevé).

---

## A · À traiter dans C6

| # | Réf. existante | Nature | Origine | Problème / amélioration | État vérifiable · correction réalisée | Dépendances | Cx | NR | Recommandation |
|---|---|---|---|---|---|---|---|---|---|
| A1 | **D-O07** | E/F | `LIVRAISON_MISSION_05_D.md` §Observations ; ROADMAP §Lot D et §C6 | Sur smartphone, l'appui sur le champ horaire doit ouvrir la roue sans afficher le clavier virtuel. Une commande dédiée donne accès à la saisie libre. Sur PC, la saisie libre reste prioritaire. Les deux modes restent synchronisés à la minute. | Ouverte, non bloquante, affectée à C6. Le comportement actuel (champ + roue) est livré dans `fc26ec4`. | Détection fiable du mode tactile ou pointeur ; `declaration_disponibilite.mjs` ; accessibilité (nom de la commande, focus) ; recette physique A2 | m | m (formats acceptés `653`/`6h53`, report à la fermeture, minuit) | Traiter en tête de C6. Faire valider la règle de détection PC/smartphone et l'emplacement de la commande « saisie libre » avant réalisation. |
| A2 | Recette physique D (protocole en 5 scénarios) | F/E | `LIVRAISON_MISSION_05_D.md` §Recette humaine ; ROADMAP §Lot D (case non cochée) | Recette tactile sur smartphone physique en HTTPS : commencée, mais résultats par scénario non consignés et validation finale absente. | Ouverte. Couvre aussi D-O03, OBS-002 (volet déclaration), OBS-019 et OBS-029 (voir A3). | Préproduction D ; D-O07, à réaliser avant la reprise de la recette pour ne pas la jouer deux fois | f | — | Rejouer après D-O07 et les corrections C6 qui touchent le formulaire. Consigner les résultats scénario par scénario. |
| A3 | **D-O03**, **OBS-002** (volet déclaration), **OBS-019**, **OBS-029** | E | Rapport D ; `SUIVI_OBSERVATIONS_MISSION_04_SEXIES_D.md` | Fermeture et report de valeur des roues au toucher réel ; présentation unifiée du formulaire ; largeur du dialogue à 320 px et focus ; restitution du focus du dialogue calendrier. | Corrigées techniquement (Firefox 320/390, émulation Chromium). Seule manque la confirmation sur appareil physique. | A2 | f | f | Clore par A2. C'est le même statut répété dans quatre références (doublon documentaire). |
| A4 | Protections de fermeture C5.2-C | F | `LIVRAISON_MISSION_05_C5_2_C.md` l.123 | « Les protections de fermeture restent à vérifier manuellement sur les navigateurs utilisés par les agents. » | Partiellement couverte : navigation C5.4 à 8/8 sur Firefox et Chromium (PC), scénario 5 de D. Aucune preuve sur navigateur mobile physique. | A2 | f | f | Ajouter un contrôle explicite au protocole A2 (Chrome Android). |
| A5 | Harmonisation C6 · barre temporelle mobile | E | C4 §Observations reportées ; ROADMAP §C6 | Réduire la hauteur de la barre temporelle mobile. | Ouverte depuis C4. | T02 (comparaison B08) ; navigation commune C4 | m | m (gestes C4-R02/H13, cibles de 44 px) | C6, à rapprocher de la comparaison B08. |
| A6 | Harmonisation C6 · indicateurs de vue | E | C4 ; ROADMAP §C6 | Rapprocher les trois indicateurs de vue du libellé de période sans réduire les cibles tactiles. | Ouverte depuis C4. | A5 | f | m (zones de balayage distinctes période/vue) | Traiter avec A5 dans le même sous-lot. |
| A7 | Harmonisation C6 · légende unifiée | E | C3 §Points reportés ; CONVENTIONS §C3 ; ROADMAP §C6 | Remplacer les légendes redondantes par une légende intégrée au calendrier, affichée ou masquée par un bouton unique. | Ouverte depuis C3. Les aperçus D ont leur propre légende « Non déclaré » (D-O06). | Composant commun ; T02 ; légende des aperçus D | m | f | C6 : en faire un composant partagé (calendriers + aperçus). |
| A8 | Harmonisation C6 · libellés horaires (+ **OBS-022**, volet 05) | E | C3 ; ROADMAP §C6 ; Suivi OBS-022 | Repères horaires et libellés de créneau partiellement tronqués pendant le défilement en mode détaillé. Lecture des statuts sur les plages étroites. | Ouverte. C2-02 (libellés adaptatifs) traite une partie. | `frise_civile.js` ; A7 | m | m (frises PC et mobiles) | C6. Rattacher le volet 05 d'OBS-022 à cette ligne (doublon). |
| A9 | Recette humaine des changements d'heure (C2-H07) | F | C2 l.12 ; C3 ; C4 ; PASSATION l.549 ; ROADMAP §C6 | La validation humaine complète des représentations aux passages heure d'été / heure d'hiver est reportée à C6 depuis C2. | Partielle : H07 joué en partie (25/10/2026). Couverture technique C5.4 et D. | Jeux fictifs B4/C0 ; E (recette DST) ; F (tests 23/25 h) | f–m | f | C6 pour la recette humaine des calendriers et du formulaire D. Délimiter clairement avec E et F (voir contradictions). |
| A10 | Identité visuelle (emblème, variantes du logo, favicon, icône PWA) · **E-A02** | E/Doc | ROADMAP §C6 ; `LIVRAISON_MISSION_04_SEXIES_E.md` (E-A02 → PWA) ; ROADMAP §PWA | Valider l'emblème et les variantes, harmoniser l'identité, réexaminer le favicon, anticiper l'icône PWA. | Ouverte. Choix du logo non validé. Aucun favicon trouvé dans les gabarits (`grep` sans résultat). Rappel du 404 favicon (quinquies C1 ter). | T03 ; arbitrage du responsable ; montage `/branding` | m | f | Trancher en C6 l'identité et le favicon. Laisser à la PWA les icônes d'installation et le manifeste, sauf arbitrage contraire. |
| A11 | Harmonisation B08 | E | ROADMAP §C6 ; CONVENTIONS (en-tête) | Proportions des frises, hiérarchie, typographie, espacements, densité, commandes, formulaires, navigation, panneaux, usage de l'espace. | Non instruite : c'est l'objet de T02. | T02, T03 ; préserver R17 (pleine largeur mobile, `+` flottant) | é | é | Périmètre à fixer après T02. Soumettre les choix structurants avant réalisation. |
| A12 | **V02-UI-01** (volet composants communs) | E | ROADMAP §Préparation ; PASSATION l.144 | Corriger dans C6 les composants communs retenus au cadrage. | Ouverte. Onglets des référentiels « partiellement » conformes (C5.2-B). | A11 ; T02 | m | m | C6 pour les composants partagés seulement. Le volet transversal final est en B1. |
| A13 | Suites complètes après D-O06 | T | Rapport D l.168-172 et l.304-306 | Les suites globales consignées datent de D-O01 à D-O05. D-O06 a été validé avec 5 tests ciblés. Les suites complètes n'ont pas été relancées à la clôture du commit `fc26ec4`. | Vérification à faire. Aucune anomalie connue. | Aucune | f | — | Absorbée par la validation globale de clôture C6 (deux configurations Django + JS). |

## B · À traiter avant la v0.2, hors C6

| # | Réf. | Nature | Origine | Problème | État · correction réalisée | Dépendances | Cx | NR | Recommandation |
|---|---|---|---|---|---|---|---|---|---|
| B1 | **V02-UI-01** (volet transversal) | E | ROADMAP §Jalon | Vérification finale de la cohérence graphique de toute l'application, dont les référentiels, sur PC et smartphone, en clair et sombre. | Ouverte. | A11, A12 | m | m | Jalon audit final (inchangé). |
| B2 | **V02-REF-01** | F/T | ROADMAP ; PASSATION l.151 | Suppression définitive d'un statut anciennement utilisé ; rôle de `deja_utilise` ; IND. | Étude non commencée. | Journaux, reçus, déclencheurs SQLite | m–é | é | Finalisation v0.2 (inchangé). |
| B3 | **C52D-O06** | S | `LIVRAISON_MISSION_05_C5_2_D.md` ; PASSATION §Contre-expertise | Brouillon complet d'une confirmation incertaine conservé dans le stockage de l'onglet après déconnexion ou changement de compte (postes partagés, restauration de session, CSP). | Ouverte. L'orientation « confidentialité après déconnexion » reste à arbitrer. | Le formulaire D stocke aussi une preuve chiffrée (AES-GCM) dans `sessionStorage` | m | m | Audit sécurité v0.2. Suggestion : inclure explicitement le stockage du formulaire D dans le périmètre de l'audit (simple remarque, pas un nouvel audit). |
| B4 | **C52C-O02** (écart ARIA) | E/accessibilité | C5.4 §Observations historiques ; rapport D | Le curseur au pas de 15 min annonce 11:15 alors que le champ vaut 11:17. | Fonctionnel vérifié. Écart ARIA ouvert. | — | f | f | Lot F (inchangé). À envisager en C6 si l'éditeur est retouché. |
| B5 | **OBS-032** | E/accessibilité | Suivi OBS-032 ; sexies D (clavier virtuel, zoom système) | Pas d'audit WCAG global ; couverture limitée aux parcours joués. | Limite documentée. E-H03/E-H07 conformes. | F | m | f | F et audit final. |
| B6 | **OBS-036** | T/S | Suivi OBS-036 ; sexies E | Perte de réponse après écriture et double soumission dans les parcours administratifs. | Traité pour les disponibilités (D, C5.2-D). Reste ouvert pour l'administratif. | Audit | m | m | Audit final (inchangé). |
| B7 | **OBS-033** + reliquats O02 | F/S | Suivi OBS-033 ; PASSATION §B2B3-O02 | Installation PWA, permissions push, messagerie réelle. Renouvellement de session par interaction réelle et non par le polling, en PWA installée. | Reporté au jalon PWA. | Mission PWA | é | m | Jalon PWA (inchangé). |
| B8 | **OBS-022** (volet 06) | E | Suivi OBS-022 | Lecture des statuts sur le planning collectif. | Reporté à la mission 06. | Mission 06 | m | m | Mission 06. |
| B9 | **OBS-002** (volet copie), **OBS-020** (commandes de copie) | E/F | Suivi OBS-002, OBS-020 ; sexies D | Le parcours de copie autonome garde l'ancienne structure et des cibles de 22 px. | Ouvert, rattaché au lot E. | Lot E | m | m | Lot E (inchangé). |
| B10 | Temps de relecture des grands aperçus | E | `LIVRAISON_MISSION_05_B4.md` l.259 | Observer le temps humain de relecture des grands aperçus face aux preuves valables 20 min. | Ouvert. | Lot E | f | f | Lot E. |
| B11 | Mise en service HTTPS : `SESSION_COOKIE_SECURE`, cookies persistants, proxy | S | PASSATION §Contre-expertise, l.1744, l.2940 ; SECURITE_COMPTES l.283 | Vérifier ces réglages effectivement sur l'instance réelle derrière le proxy. | Code : `SESSION_COOKIE_SECURE = DISPO_HTTPS` (vrai par défaut). Préproduction HTTPS confirmée par le responsable. Validation formelle non consignée. | Mise en service | f | f | Préparation de la mise en service. |
| B12 | SMTP réel | F/T | PASSATION l.1744, l.2940 ; quinquies A l.296 ; O02 l.128 | Envoi réel des courriels (activation, récupération, vérification). | Jamais validé (courriels simulés). | DNS/SMTP du domaine | f | f | Mise en service. |
| B13 | Sauvegardes automatisées et restauration complète | T | PASSATION l.2940 ; ROADMAP §F et §Préparation | Automatiser les sauvegardes couplées base + photos ; tester une restauration complète isolée. | `SAUVEGARDES.md` fournit un exemple cron. Rien n'est consigné sur l'hôte cible. | F ; hébergement | m | f | F (restauration) et mise en service (automatisation). |
| B14 | Politique de conservation | S/Doc | `IMPORT_EXPORT_AGENTS.md` §Limites ; AUDIT A (purge des reçus) ; ROADMAP §Préparation | Purge des confirmations consommées, conservation du journal et des reçus. | À définir. | Arbitrage du responsable | m | m | Préparation de la mise en service. |
| B15 | Performances en production | T | `LIVRAISON_MISSION_05_B4.md` l.285 | Les performances du futur serveur restent à mesurer. | Ouvert. | Hôte cible | f | — | Audit final. |
| B16 | **CE-T02-03** | T | C5.4 §Vérifications | Harmoniser éventuellement les décorateurs d'exclusion des tests. | « À examiner ultérieurement ». | — | f | f | Audit final (maintenabilité). Basculable en C sur arbitrage. |
| B17 | Suivi import/export | Doc | PASSATION §Contre-expertise ; §Travaux restant import/export | Actualiser l'ancien suivi : purge désormais automatisée, limites de téléversement présentes, mais liste historique non mise à jour. | Partiellement obsolète. | — | f | — | Avant l'audit final (inchangé). |
| B18 | **E1** | Doc | PASSATION l.439 | `docs/STRATEGIE_DEVELOPPEMENT.md` l.10 indique encore « début janvier 2027 » (voir aussi PASSATION l.2715). | Ouvert. | — | f | — | Contextualisation documentaire avant publication. |
| B19 | **E3** | Doc/S | PASSATION l.444 | Documenter la politique de mots de passe peu contraignante et le risque accepté. | Ouvert. | — | f | — | Avant l'audit. |
| B20 | **E4/E5** | Doc | PASSATION l.447 | README et CHANGELOG à actualiser. Le CHANGELOG s'arrête au correctif quinquies C4-bis (rien sur sexies ni sur la mission 05). | Ouvert. | — | m | — | Avant publication. |
| B21 | **E6** | Doc | PASSATION l.448 | Dater et contextualiser les mentions historiques d'avance Git. | Ouvert. | — | f | — | Avant publication. |
| B22 | Historique collectif (14 jours glissants) | F | ROADMAP §Mission 06 ; PASSATION l.677 | Durée et configurabilité de la fenêtre à arbitrer. | Arbitrage ouvert. | Mission 06 | m | m | Mission 06 (inchangé). |

## C · Après la v0.2

| # | Réf. | Nature | Origine | Problème | État | Recommandation |
|---|---|---|---|---|---|---|
| C1 | **R10 de C4** | F | `LIVRAISON_MISSION_04_QUINQUIES_C4.md` | Annulation administrative d'une décision (étude seulement). | Reporté après v0.2, décision documentée. | Maintenir. |
| C2 | **OBS-026** | E | Suivi OBS-026 | Connexion Django Admin à 332 px pour 320. | Hors v0.2 (limite technique). | Maintenir. |
| C3 | **CE-T02-04** / test `TestsAffichageDiagnostics` / prototype de couverture | T | C5.4 ; PASSATION §Contre-expertise | Test suspendu, prototype historique conservé. | Rattachés aux missions 08/09. | Maintenir. |
| C4 | **C53-O02**, **C53-O03** | F | `LIVRAISON_MISSION_05_C5_3.md` | Retrait à l'échelle de la journée ; court intervalle inchangé à l'adaptation d'un ajout partiellement passé. | Limitations acceptées. | Aucune action prévue. À réexaminer seulement sur retour d'usage. |
| C5 | Classement des catégories par glisser-déposer | E | PASSATION §04 quinquies B | Le classement numérique est fonctionnel mais peu intuitif. | Faible priorité, explicitement hors v0.2. | Maintenir. |
| C6 | Import/export : XLSX, cellules vides | F | PASSATION §Travaux restant ; `IMPORT_EXPORT_AGENTS.md` §Limites | Étude du XLSX ; une cellule vide n'efface pas un téléphone ou une fonction. | Limites documentées. | Maintenir. |
| C7 | Date civile entièrement sautée (fuseau inhabituel) | F | AUDIT A §Détails restant à confirmer | Réponse à donner pour une journée inexistante hors Europe/Paris. | B1 : cible France ; limites documentées et refus explicites admis. | Maintenir hors v0.2. |

## D · Statut incertain, arbitrage ou vérification nécessaire

| # | Sujet | Nature | Origine | Constat | Recommandation |
|---|---|---|---|---|---|
| D1 | **Superposition du `+` sur la semaine PC** | E | ROADMAP §C6 ; C3 ; C4 l.64 ; CONVENTIONS l.172-174 **contre** C52C-O04 (CONVENTIONS §B03, C5.2-C) | C6 prévoit de superposer le `+` dans l'angle inférieur droit de la frise. Or C52C-O04, validée le 12/12, place le `+` immédiatement après Semaine/Mois dans la semaine PC éditable. Le correctif C5.2-B l'avait déjà déplacé à l'angle supérieur du panneau. | À arbitrer : l'item est peut-être devenu sans objet, ou doit être reformulé (vue Mois PC ? non éditable ?). |
| D2 | Bilan de la présentation du 13/12/2026 | F/E | ROADMAP §C6 Préparation ; PASSATION étape 1 | Les nouvelles demandes des agents ne sont pas encore connues. | Entrée à recueillir avant T04. Arbitrer chaque demande au regard du gel v0.2. |
| D3 | Frise PC à 1 024 px | E | `LIVRAISON_MISSION_05_C5_2_B.md` l.272-276 | À 1 024 px, le mini-calendrier passe en menu et le haut de la frise peut sortir de la région lors du défilement vers le panneau. | Vérifier en T02. Passer en A si l'écart reste visible. |
| D4 | **E2** (V02-SEC, V02-MAINT, V02-DOC) | Doc | PASSATION l.442 | Pistes citées une seule fois, sans définition dans le dépôt. | Le responsable doit les définir ou les abandonner. |
| D5 | **E7/E8** | Doc | PASSATION l.449-450 | E8 mentionne « trois éléments hors suivi ». Il y en a désormais quatre (`roues-320-sombre.png` du lot D, documenté dans le rapport D). | Mise à jour documentaire mineure. Aucune intervention sur les fichiers. |
| D6 | Origine des liens sans port 18000 ; `DISPO_ORIGINE` | T | PASSATION l.2943-2945 (quinquies A) | Le code accepte désormais un port dans `DISPO_DOMAIN` (`settings.py` l.105-119), ce qui semble corriger le défaut. Point jamais clos dans la documentation. | Vérifier en recette (lien de vérification local), puis clore. |
| D7 | Écrans quinquies C1 ter sur smartphone physique | E | `LIVRAISON_MISSION_04_QUINQUIES_C1_TER.md` l.107 | Changement de mot de passe, vérification d'adresse, téléphone : « validation physique reste à faire ». Probablement couverte par les recettes physiques sexies D/E, sans preuve explicite. | Confirmer dans F. Ne pas rouvrir si les grilles sexies E le couvrent. |
| D8 | Envoi Web Push en v0.2.0 | F | PASSATION l.1766-1770 (historique) **contre** AGENTS.md / ROADMAP §PWA | L'historique admet un report de l'envoi push à v0.2.1/v0.2.2. Les références actuelles le déclarent obligatoire en v0.2. | Faire confirmer la portée au cadrage PWA (hors C6). |

---

## Doublons et contradictions relevés (non corrigés)

1. **`+` PC** : C6/C3/C4/CONVENTIONS §C3 contredisent C52C-O04 et CONVENTIONS §B03 (voir D1).
2. **Favicon** : il est rattaché à trois endroits : E-A02 → PWA, ROADMAP §PWA « Icônes d'installation et favicon », ROADMAP §C6 « réexaminer le favicon ». La répartition est à arbitrer (A10).
3. **Changements d'heure** : triple couverture, C6 (recette humaine, A9), E (« Recette des changements d'heure ») et F (tests synthétiques 23/25 h). Ce n'est pas contradictoire, mais les frontières sont à délimiter.
4. **Recette physique D** : un même statut répété dans D-O03, OBS-002, OBS-019, OBS-029, ROADMAP, PASSATION et le suivi sexies (A2/A3).
5. **OBS-022 (volet 05)** et l'item C6 « affiner les libellés horaires » portent sur le même sujet (A8).
6. **PASSATION §Point de reprise technique** (l.161-171), placée sous l'orientation applicable, indique encore `903a44f` et la migration 0036. L'état réel est le HEAD `a8ced73`, le dernier commit applicatif `fc26ec4` et la migration 0037.
7. **E1** : `STRATEGIE_DEVELOPPEMENT.md` (janvier 2027) contredit ROADMAP (aucune échéance).
8. **D8** : report de l'envoi push (historique) contre push obligatoire (AGENTS.md).
9. Passation historique du 07/12 : l'avertissement mission 08 « v0.2 » est rendu caduc par le report des missions 08/09 (11/12). La décision en vigueur est claire, aucune action proposée.

Contrainte de non-régression à reprendre dans le CDC C6 (ce n'est pas une observation) : préserver la pleine largeur des calendriers mobiles et le `+` flottant (R17), ainsi que les gestes C4-R02.

Observations clôturées non rouvertes : C5.x (sauf C52C-O02, C52D-O06, C53-O02/O03), B03-O01/O02, D-O01/02/04/05/06, OBS sexies corrigées ou conservées volontairement (001, 003-018, 021, 023-025, 027, 028, 030, 031, 034, 035, 037, 038), R03 (corrigée par OBS-003), écart symbole quinquies C2 (corrigé par OBS-030/D-R01), purge automatique des imports (réalisée).

## Synthèse chiffrée

| Classe | Lignes | Détail par nature |
|---|---:|---|
| A · C6 | 13 | E 9 (dont 1 E/F, 1 E/Doc), F 3 (dont 1 F/E), T 1. Recouvre 17 références existantes (D-O07, D-O03, OBS-002, OBS-019, OBS-029, OBS-022, E-A02, V02-UI-01, C2-H07 et les 5 harmonisations C6). |
| B · avant v0.2 hors C6 | 22 | S 4, Doc 6, T 5, E 4, F 3 |
| C · après v0.2 | 7 | F 4, E 2, T 1 |
| D · incertain / arbitrage | 8 | E 3, Doc 2, T 1, F 2 |
| **Total** | **50** | 9 doublons ou contradictions documentaires signalés |

La classification respecte les échéances déjà documentées. Aucune observation clôturée n'est rouverte.

## Principales décisions à arbitrer

1. **D-O07** : règle de détection tactile/PC et forme de la commande de saisie libre (A1).
2. **`+` sur la semaine PC** : maintenir, reformuler ou retirer l'item C6 au vu de C52C-O04 (D1).
3. **Identité** : emblème, variantes, favicon, et répartition C6 / PWA des icônes (A10).
4. **Frontière C6 / E / F** pour les changements d'heure (A9).
5. **Ampleur de l'harmonisation B08 et de V02-UI-01 dans C6** : à fixer après T02 (A11/A12).
6. **Intégration des retours du 13/12** dans C6, ou report au regard du gel v0.2 (D2).
7. **Points hors C6** : sort de E2 (V02-SEC/MAINT/DOC), orientation de C52D-O06 (confidentialité après déconnexion), portée du push en v0.2.0 (D4, B3, D8).

## Vérification

- `git rev-parse HEAD` = a8ced73 ; `git status --porcelain` limité aux 4 éléments non suivis préexistants ; `git diff` et `git diff --cached` vides : dépôt inchangé.
- Fin de T01. J'attends les instructions avant T02.
