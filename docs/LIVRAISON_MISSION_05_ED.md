# Livraison mission 05 · lot E, ED — Parcours « Supprimer dates »

Réalisé le 27 décembre 2026 sur `fonctionnalite/lot-e`, après le commit
de EC bis (`efbb903`, CI « Tests Dispo » réussie).

**ED est clos.** Validation visuelle acquise le 27 décembre 2026 ; commit
et push sur `fonctionnalite/lot-e` autorisés. EE n’est pas lancé : la
recette globale reprendra à la disponibilité du responsable du projet. Méthode de validation
du 27 décembre 2026 : tests automatisés ciblés, contrôles visuels
automatisés sur PC et mobile émulé, captures de l’interface réellement
intégrée. Suites globales et recette sur téléphone physique réservées à
EE ; la recette humaine commune à EB, EC et ED ouvre EE.

## Principe appliqué

Consigne du lancement : priorité au calendrier, aux informations
essentielles et à l’action principale ; avertissements concis et
secondaires, sans affaiblir les protections métier.

## Réalisation

### Parcours

- Commande distincte « Supprimer dates » (Q1), placée après « Copie
  dates » dans la barre PC (modale) et dans le menu « … » mobile. Elle
  apparaît selon les droits d’écriture.
- Un seul calendrier de sélection (composant EA, usage `suppression`),
  dans une modale resserrée à 48 rem sur PC. Mobile : deux étapes,
  Dates puis Aperçu ; en-tête « Supprimer dates », rubrique « Mes
  dispos ».
- Sélection libre, date par date : clic, semaine ISO, « Du… au… », clic
  glissé, Maj + clic, appui long, clavier. Navigation sur plusieurs mois
  et années. Aucun filtre par statut ; journées passées non
  sélectionnables. Ouverture sur le mois du contexte, sans présélection.
- Une ligne d’aide : « Toutes les déclarations des journées choisies
  seront supprimées. Aujourd’hui, seules les heures à venir. » Compteur
  « N dates à vider ».

### Aperçu et confirmation

- Aperçu collectif commun (EC), titre « Aperçu de la suppression »,
  action « Confirmer la suppression ».
- La synthèse porte l’essentiel : « 8 journées modifiées sur
  11 journées sélectionnées, 2 mois. Elles deviennent non renseignées,
  sans statut d’indisponibilité. »
- Vider les journées est l’effet demandé, pas une réserve. La seule
  alerte est « aujourd’hui : heures passées conservées », repliée. Une
  sélection sans effet n’affiche aucun bloc d’avertissement.
- La journée en cours est libellée « Suppression partielle ».
- Retour après confirmation : « Dates supprimées. ».

### Mutualisation

- La partie « aperçu et confirmation » de `copie_dates.mjs` devient le
  module commun `parcours_collectif.mjs`, déplacée sans changement de
  logique. Elle couvre l’aperçu serveur, la confirmation chiffrée dans
  l’onglet, les réponses 200, 409, 400, 403 et incertaines, et la
  reprise. Copie et suppression l’utilisent ; seuls les libellés et
  sélecteurs propres à chaque opération sont paramétrés.
- Le serveur réutilise la commande existante `supprimer_jours`, déjà
  protégée par le moteur. Les journées passées sont refusées (nouveau
  message explicite) et la journée en cours est limitée aux heures à
  venir. Plafond de 1 500 journées. Preuve, conflits, rejeu et
  journalisation inchangés.

## Tests

| Contrôle | Résultat |
|---|---|
| JS (`node --test`) | 146/146 |
| Django, 12 modules liés à la copie, à la suppression, à l’aperçu, aux écritures et à la navigation | 204 OK, 6 ignorés |
| Concurrence (`settings_concurrence`) : sécurité, SQLite, transactions | 11 OK |
| Scénario visuel ED (PC 1440 × 900, mobile 390 × 844, clair et sombre) | 35/35, aucune erreur JS |
| Non-régression de la copie après l’extraction du module commun : scénarios EB, EC, EC bis | 57/57, 99/99, 51/51 |

`test_supprimer_dates` (9 tests) couvre :

- la page et la commande ;
- l’aperçu et la confirmation : aujourd’hui partiel, jours futurs,
  témoin intact, aucune indisponibilité créée, rejeu ;
- une journée vide sans avertissement ;
- le refus d’une journée passée ;
- les sélections vides, invalides et au-delà du plafond ;
- le conflit 409 sans suppression ;
- les droits sur les disponibilités d’autrui.

Les scénarios EB et EC ont été alignés sur les libellés validés
depuis leur écriture (EB-O04 « copies », ECbis-O02) ; aucun écart de
comportement.

## Captures

`docs/captures/mission-05-ed/` :

| Capture | Contenu |
|---|---|
| `ed-pc-selection-clair` / `-sombre` | Modale resserrée, jour, glissé et semaine sélectionnés |
| `ed-pc-apercu-clair` / `-sombre` | Aperçu sur deux mois, synthèse, réserve unique repliée |
| `ed-pc-apres-suppression-clair` | Calendrier actualisé, « Dates supprimées. » |
| `ed-mobile-selection-clair` / `-sombre` | Étape Dates, « Du… au… » |
| `ed-mobile-apercu-clair` / `-sombre` | Étape Aperçu, calendrier visible sans défilement |

## Limites

- Recette sur téléphone physique et suites globales : en EE.
- Mise à jour du mode d’emploi des agents à regrouper en EE avec la
  documentation de clôture du lot E.

## Validations attendues

Aucune pour ED. Prochaine étape, sur décision du responsable : EE
(recette humaine commune à EB, EC et ED, suites globales, recette sur
téléphone physique, documentation, DEC-08).

Réalisation avec Claude (Anthropic), sur la conception menée avec
ChatGPT (OpenAI) et Codex.
