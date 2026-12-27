# Livraison mission 05 · lot E, EA — Calendrier de sélection de dates

Réalisé le 27 décembre 2026 sur `fonctionnalite/lot-e`, depuis
`developpement` (`5e71840`).

**EA est validé intégralement par le responsable du projet** (27 décembre
2026). La recette humaine a validé les scénarios EA-R01 à EA-R16 (16/16)
sur PC et sur OnePlus 15 (Chrome Android). La contre-recette physique de
EA-O01 est conforme pour tous les gestes, sans observation résiduelle.
Arbitrage définitif : aucune légende permanente, conformément à G8.
[Cahier des charges du lot E](CDC_MISSION_05_E.md) ·
[Architecture](ARCHITECTURE.md#évolution-mission-05--lot-e-ea)

## Réalisations

- Calendrier de sélection commun aux futurs parcours « Copie dates » (EB)
  et « Supprimer dates » (ED), avec trois usages : `source`, `cible` et
  `suppression`.
- Mini-frises du calendrier mensuel dans chaque case, avec les couleurs
  de statut de l’instance. La piste vide distingue l’absence de
  déclaration. Les statuts archivés sont hachurés, les heures répétées
  ou inexistantes sont repérées.
- Navigation par mois et par année (choix des mois, flèches d’année),
  avec un compteur de dates sélectionnées par mois dans le choix des mois.
- Sélection conservée entre les mois et les années ; compteur global
  précisant les dates hors du mois affiché.
- Interactions : clic, clic glissé (toutes les dates entre les deux
  extrémités, intention donnée par la première case, retour en arrière
  qui réduit la période), Maj + clic, numéro de semaine ISO, appui long
  puis glissement sur écran tactile, mode « Période » par deux appuis
  simples, clavier (flèches, Début/Fin, Page précédente/suivante, Espace
  ou Entrée, Maj + flèche, Échap pour annuler une période).
- Aperçu du geste avant relâchement, en pointillés.
- Aucune présélection. Ouverture sur le mois du contexte de navigation (Q2).
- Contraintes par usage :
  - sources : historique selon le droit de consultation, jamais
    l’avenir d’un agent désactivé ;
  - cibles : à partir de demain ;
  - suppression : à partir d’aujourd’hui.

  Les dates non sélectionnables restent lisibles, hachurées, avec leur
  raison annoncée.
- Lecture mensuelle bornée (six semaines ISO au plus), habilitations
  vérifiées côté serveur, sans identifiant de créneau.
- Support de recette temporaire, servi uniquement en préproduction.

## EA-O01 · Navigation horizontale mobile

Le calendrier de sélection ne changeait pas de mois par balayage
horizontal, contrairement aux calendriers harmonisés en C4/C6.

Correction : le composant applique les règles du balayage du calendrier
personnel (`calendrier_personnel.js`), avec les mêmes seuils et la même
zone mobile :
- l’axe est choisi au premier mouvement franc de 14 px, puis verrouillé ;
- le geste est horizontal si le déplacement horizontal vaut au moins
  1,5 fois le vertical ;
- il faut 45 px pour changer de mois ;
- les 18 px de bord d’écran sont laissés au système ;
- le clic qui suit un geste est neutralisé.

Ce script, propre à sa page et non modulaire, n’est pas factorisé pour
ne pas toucher aux comportements validés. Les règles sont reprises dans
les fonctions pures `axeDuGeste` et `pasDuBalayage`, testées.

| Geste | Effet |
|---|---|
| Appui simple | Sélection ou désélection de la journée |
| Appui long (450 ms) puis glissement | Sélection ou désélection de la période, mois inchangé |
| Balayage horizontal franc | Mois suivant (vers la gauche) ou précédent (vers la droite), sélections conservées |
| Balayage vertical | Défilement natif |
| Balayage court, oblique ou depuis le bord | Sans effet |

Un déplacement de plus de 10 px avant l’appui long annule la sélection
par appui long. Le balayage reste actif en mode « Période » entre les
deux appuis. Sur PC, aucun balayage : les comportements validés sont
inchangés.

## Fichiers

| Fichier | Nature |
|---|---|
| `app/planning/selection_dates.py` | Nouveau : projection mensuelle et bornes par usage |
| `app/planning/calendrier_personnel.py` | `resumer_jour_mois`, extrait de la vue et partagé |
| `app/planning/views.py` | Vues `selection_dates_mois` et `selection_dates_recette` ; `_mois_personnel` utilise le résumé partagé |
| `app/planning/urls.py`, `navigation.py` | Routes et fil d’Ariane |
| `app/planning/static/planning/js/selection_dates.mjs` | Nouveau composant |
| `app/planning/static/planning/css/selection_dates.css` | Nouveau composant |
| `app/planning/templates/planning/selection_dates_recette.html` | Support de recette temporaire, à retirer en EB avec son cadre « Dates sélectionnées », propre à la recette |
| `app/planning/test_selection_dates.py`, `tests_js/selection_dates.test.mjs` | Nouveaux tests |
| `docs/ARCHITECTURE.md`, `ROADMAP.md`, `docs/PASSATION_CODEX.md`, ce rapport | Documentation |

Aucune migration. Aucune modification du moteur ni des services d’écriture.

## Tests

| Suite | Résultat |
|---|---|
| Django ciblé, avant EA-O01 : `test_selection_dates`, `test_calendrier_personnel`, `test_navigation`, `test_preferences_calendrier`, `test_semaine_personnelle`, `test_disponibilites` | 86 réussis, 0 échec, 0 ignoré |
| JavaScript, tous les fichiers (`node --test`) | 135 réussis, dont 7 nouveaux, 0 échec |
| Scénarios automatisés Chromium (CDP) sur l’instance de recette | 30 contrôles réussis, aucune erreur JavaScript |
| EA-O01 : scénarios tactiles Chromium (390 × 844, DPR 3) et format PC | 11 contrôles réussis, aucune erreur JavaScript ; non-régression EA rejouée (30/30) |
| Django ciblé après EA-O01 : `test_selection_dates` | 11 réussis |
| Suite globale Django | Non exécutée (prévue à la clôture de E) |

Les scénarios Chromium couvrent :
- 1 440 × 900 en thème clair et sombre, et 1 024 × 800 ;
- 390 × 844 et 320 × 568 en tactile (DPR 3), en thème clair et sombre ;
- l’appui court, l’appui long puis le glissement, et le glissement rapide
  sans sélection ;
- la gestion d’autrui sans droit d’historique.

Aucun débordement horizontal n’a été relevé. Sur mobile, toutes les
cases mesurent 44 px de haut.

Défauts trouvés et corrigés pendant la réalisation :
- un Maj + clic juste après un glissé était ignoré ;
- le numéro du jour courant était illisible lorsque ce jour n’était pas
  sélectionnable ;
- la barre d’outils mobile occupait trois lignes.

## Décisions techniques

- `mini_calendrier.js` n’est pas réutilisé tel quel : il est lié à son
  panneau, à son positionnement et à la navigation par lien. Le
  composant reprend ses classes d’en-tête et de choix des mois et les
  mini-frises du calendrier mensuel.
- Les jours hors du mois affiché sont visibles et sélectionnables, pour
  permettre un glissé à cheval sur deux mois.
- Une plage qui traverse des mois non chargés applique les bornes de
  l’usage. Les dates inexistantes et les refus de consultation de ces
  mois restent contrôlés par le serveur à l’aperçu.
- Maj + clic étend la sélection depuis la dernière date activée ou la
  fin du dernier geste.
- Appui long : 450 ms. Un déplacement de plus de 10 px avant ce délai
  laisse le défilement natif.
- En EA, le numéro de semaine sélectionne ou désélectionne les sept
  jours. EB pourra ancrer le motif au lundi avec `data-semaine="evenement"`.
- Les mois lus restent en mémoire le temps de la page. Le serveur reste
  seul juge à l’aperçu.

## Limites et points à confirmer

- **Légende** : aucune légende permanente, conformément à G8. Cette
  décision, prise à la clôture de EA, remplace la légende commune
  prévue au CDC E §4.
- À 320 px, les cases mesurent 44 px de haut mais 34 px de large :
  huit colonnes ne tiennent pas autrement. C’est comparable au
  calendrier mensuel mobile existant.
- Les gestes tactiles, vérifiés en émulation, ont été validés sur
  smartphone physique (EA-R08, EA-R09, EA-R16).
- Le lecteur d’écran réel n’a pas été vérifié.

## Instance de recette

- Image candidate distincte `dispo-local-web:mission-05-ea-candidate`,
  conteneur et volume dédiés. L’instance active, sa base et son image
  `latest` n’ont pas été modifiées. Le conteneur, son volume de données
  fictives, son exposition réseau et l’image candidate ont été supprimés
  après la contre-recette.
- HTTP sur un port dédié, publié sur l’interface locale du poste et sur
  le réseau local pour la durée des essais. Préproduction activée.
- Jeu fictif du générateur B4 : 15 agents, de janvier 2025 à
  décembre 2027, avec les changements d’heure. S’y ajoutent trois
  comptes fictifs :
  - un agent ;
  - un gestionnaire avec le droit de gestion d’autrui, sans historique ;
  - un gestionnaire avec gestion d’autrui et historique.
- Page : `/disponibilites/selection-dates/recette/`, avec les usages
  Sources, Cibles et Suppression, et le paramètre `agent` pour la
  gestion d’autrui.

## Scénarios de recette humaine

| N° | Scénario | Appareil |
|---|---|---|
| EA-R01 | Ouvrir la page : aucune date sélectionnée, mois courant, mini-frises lisibles et cohérentes avec le calendrier mensuel. | PC, Android |
| EA-R02 | Clic simple puis second clic sur la même date : sélection puis désélection. | PC, Android |
| EA-R03 | Clic glissé sur une période, puis retour en arrière pendant le geste : la période se réduit et les autres sélections restent. | PC |
| EA-R04 | Glissé commencé sur une date sélectionnée : désélection de la période. | PC |
| EA-R05 | Maj + clic après une sélection : extension jusqu’à la date cliquée. | PC |
| EA-R06 | Numéro de semaine : sélection des sept jours, puis désélection. | PC, Android |
| EA-R07 | Sélectionner dans deux mois et deux années différents, naviguer : sélections et compteurs conservés, nombre par mois dans le choix des mois. | PC, Android |
| EA-R08 | Appui long (environ ½ s) puis glissement : la période suit le doigt, sans défilement de la page. | Android |
| EA-R09 | Faire défiler la page en partant d’une case : défilement normal, aucune sélection. | Android |
| EA-R10 | Mode « Période » : première puis dernière date par deux appuis, y compris sur deux mois. | PC, Android |
| EA-R11 | Clavier seul : flèches, Espace, Maj + flèche, Page suivante, Échap. Le focus reste visible. | PC |
| EA-R12 | Usage Cibles : passé et aujourd’hui hachurés, non sélectionnables, raison annoncée. Usage Suppression : aujourd’hui sélectionnable. | PC, Android |
| EA-R13 | Gestionnaire sans historique, page ouverte avec `agent` : mention de gestion d’autrui, passé non sélectionnable comme source. Avec historique : passé sélectionnable. | PC |
| EA-R14 | Mars et octobre 2027 : repères d’heure inexistante et répétée dans les mini-frises. | PC, Android |
| EA-R15 | Thèmes clair et sombre, PC et smartphone : contraste, sélection visible sans masquer les couleurs. | PC, Android |
| EA-R16 | Contre-recette EA-O01 : balayage horizontal vers le mois suivant et précédent, sélections conservées ; balayage vertical qui fait défiler ; appui simple qui sélectionne ; appui long puis glissement horizontal qui sélectionne sans changer de mois ; balayage depuis le bord sans effet. | Android |

Travaux réalisés avec Claude (Anthropic), dans la continuité des travaux
de conception menés avec ChatGPT (OpenAI) et Codex.
