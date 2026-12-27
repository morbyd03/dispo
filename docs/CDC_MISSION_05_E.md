# Mission 05 — Lot E
## Copie et suppression collectives

Cadrage fonctionnel et ergonomique consolidé le 12 décembre 2026.
Réalisation maintenue dans le périmètre v0.2.
Cadrage technique clôturé le 27 décembre 2026 : les arbitrages de la
section 0 prévalent sur les dispositions contraires des sections suivantes,
qui ont été actualisées en conséquence.

## 0. Arbitrages du 27 décembre 2026

Décisions du responsable du projet à l'issue du cadrage du lot E.

| Réf. | Décision |
|---|---|
| Q1 | Deux commandes distinctes : **« Copie dates »** et **« Supprimer dates »**. Composants, mécanismes de sélection et d'aperçu mutualisés au maximum ; libellés, commandes et confirmations propres à chaque opération. |
| Q2 | Aucune présélection de date source ou cible, quelle que soit la vue d'origine. Le calendrier source s'ouvre sur le mois correspondant au contexte de navigation. |
| Q3 | « Copie dates » est conservée. L'ancienne commande « Copier une journée » du panneau du mini-calendrier n'existe plus dans l'application (retirée en C6.4b et C6.4c). Le code transitoire devenu inutile est retiré pendant E, sans supprimer les composants mutualisés encore nécessaires. |
| Q4 | Confirmation explicite obligatoire du décalage des jours de la semaine, contrôlée côté serveur. |
| Q5 | Route existante `copier-journee/` (nom `copier_journee`) conservée. |
| DEC-08 | Correction des mentions obsolètes de l'échéance de janvier 2027 lors de la clôture du lot E. |

Conséquences à rendre particulièrement explicites dans l'aperçu et la
confirmation : l'effacement d'une cible par une journée source vide et
le remplacement intégral des journées cibles renseignées.

Précision ergonomique du responsable (27 décembre 2026), pour
l'intégration de EB, EC et ED :

- Sur PC, une **modale large** contient les deux calendriers côte à côte
  (sources et cibles), sans onglets, chacun avec sa navigation mensuelle
  indépendante.
- **Prévisualiser** ouvre la prévisualisation dans la même modale, sur
  plusieurs mois si nécessaire.
- Revenir à la sélection conserve les choix. Seule la confirmation
  finale déclenche l'écriture.
- Sur mobile, parcours séquentiel adapté (sources, cibles, aperçu).
- Les composants EA sont réutilisés ; les règles métier arbitrées sont
  inchangées.
- Aucune légende permanente (G8), y compris sur PC.
- Les compteurs et la commande « Tout désélectionner » du composant EA
  sont conservés.
- Dans les interfaces définitives de EB et ED, aucun cadre « Dates sélectionnées » ni liste exhaustive des dates
  sélectionnées. Les compteurs du composant (total, dates hors du mois
  affiché, nombre par mois) et les indications visuelles du calendrier
  suffisent. La liste n'appartient qu'au support de recette EA.

Arbitrage du 27 décembre 2026, après la validation de EC : le
dépassement de la période cible constaté avec « Du… au… » sur les cibles
est exclu. Le sous-lot **EC bis — Répétition bornée des motifs** est
engagé avant ED (section 6, « Répétition bornée »). L'option consistant
à supprimer la sélection par période sur les cibles n'est pas retenue.

Organisation validée : découpage EA à EE (section 16), branche dédiée
`fonctionnalite/lot-e` créée au lancement du développement, recette
physique Android intermédiaire après EA, tests ciblés pendant la
réalisation, suites globales et consolidation à la clôture de E. Aucune
anticipation du lot F ni de la mission 06.

## 1. Références contractuelles

- ROADMAP.md, mission 05, lot E.
- PASSATION_HISTORIQUE_2026-12-07.md, copie et suppression collective.
- AUDIT_MISSION_05_A.md, décisions A01 à A10.
- LIVRAISON_MISSION_05_B1.md.
- LIVRAISON_MISSION_05_B2_B3.md.
- LIVRAISON_MISSION_05_B4.md.
- Livraisons C1 à C6 et D disponibles à l'ouverture du lot.

Les décisions historiques restent applicables sauf lorsqu'une
décision ultérieure les précise ou les remplace explicitement.

Ne pas recommencer les arbitrages métier déjà validés.
Ne pas recréer les moteurs de calcul et d'écriture existants.
Vérifier leurs contrats réels à l'ouverture du lot.

## 2. Périmètre

Un outil universel de copie, accessible depuis les différentes
vues du calendrier personnel, pour soi ou pour un autre agent
lorsque les habilitations le permettent.

La source et la destination concernent toujours le même agent.

Hors périmètre v0.2 :

- Copie entre agents.
- Modèles personnels ou collectifs réutilisables.
- Récurrences automatiques.
- Programmation de copies futures.
- Commandes supplémentaires de répétition automatique.

## 3. Parcours de copie

Point d'entrée : commande « Copie dates » des vues du calendrier
personnel, selon les droits d'écriture, à la place existante
(barre PC, menu « … » mobile).

Sur ordinateur :

- Modale large, sans onglets (précision du 27 décembre 2026).
- Deux calendriers côte à côte, à navigation mensuelle indépendante.
- Sources à gauche, destinations à droite.
- Sélection volontaire des sources, puis des destinations.
- Prévisualisation calculée côté serveur, dans la même modale.
- Retour à la sélection sans perte des choix.
- Confirmation explicite de la copie et de ses conséquences ;
  seule la confirmation finale écrit.

Sur smartphone :

- Premier écran : sélection des sources.
- Deuxième écran : sélection des destinations.
- Troisième écran : aperçu et confirmation explicite finale.

Conserver les sélections lors des retours entre écrans
et des changements de mois ou d'année.

Réutiliser les composants de navigation temporelle existants.
Aucune date source ou cible n'est présélectionnée, quelle que
soit la vue d'origine (Q2). Le calendrier source s'ouvre sur le
mois correspondant au contexte de navigation.

## 4. Présentation des calendriers

Décision ergonomique du 12 décembre 2026 :

Utiliser un calendrier de sélection compact enrichi des
mini-frises du calendrier mensuel personnel.

- Mini-frises proportionnelles sans texte imposé.
- Couleurs des statuts configurées dans l'instance.
- Distinction entre absence de déclaration et indisponibilité.
- Sélection visible sans masquer les couleurs des créneaux.
- Aucune légende permanente, conformément à G8 (arbitrage de clôture de EA,
  27 décembre 2026).
- Compatibilité avec les thèmes clair et sombre.
- Navigation sur plusieurs mois et années.
- Conservation des sélections hors du mois affiché.

Privilégier la mutualisation des composants existants.
Ne pas créer un moteur de calendrier indépendant.

## 5. Sélection des sources

Sélection libre de journées consécutives ou non.

Interactions retenues :

- Clic ou appui simple : sélectionner ou désélectionner un jour.
- Ordinateur : clic glissé pour sélectionner une période.
- Ordinateur : Maj + clic pour étendre une sélection.
- Smartphone : appui long puis glissement.
- Numéro de semaine ISO : sélection des sept jours sources.

Le glissement porte sur l'ensemble des dates comprises
entre les deux extrémités, pas uniquement les cases traversées.

Le geste peut également désélectionner une période.
L'état initial de la première case détermine son intention.

Prévisualiser le résultat du geste avant son achèvement.
Revenir en arrière pendant le geste réduit la période,
sans altérer les autres sélections préexistantes.

Ne pas compromettre le défilement naturel sur smartphone.
Prévoir une alternative accessible par appuis simples
et clavier, sans imposer la maîtrise des gestes avancés.

Les modalités techniques des gestes tactiles devront être
éprouvées sur smartphone physique.

Les sources passées sont autorisées dans la limite des
droits de consultation historique de l'utilisateur.

## 6. Sélection des destinations

La première date source sélectionnée chronologiquement
définit l'origine du motif.

Conserver les écarts calendaires entre les dates sources.

Exemple :

- Sources : 4, 5, 7 et 9.
- Ancre cible : 14.
- Destinations effectives : 14, 15, 17 et 19.

Chaque clic cible positionne automatiquement une occurrence
complète du motif source.

Un nouveau clic sur une ancre sélectionnée retire
l'occurrence correspondante.

Un clic sur un numéro de semaine cible ancre le motif
au lundi de cette semaine.

Distinguer visuellement :

- Les ancres explicitement sélectionnées.
- Les journées cibles calculées automatiquement.
- Les dates de départ incompatibles.

Interdire préventivement toute nouvelle ancre produisant
une collision entre les journées effectivement copiées.

Le serveur reste responsable du contrôle définitif.

Les déclarations déjà présentes en destination ne constituent
pas un obstacle : leur remplacement est prévu.

Les destinations sont autorisées à partir de demain uniquement.

Le chevauchement entre sources et destinations est autorisé.
Le calcul utilise un instantané préalable de toutes les sources.

Ne pas ajouter de commande de répétition périodique ni de
fréquence configurable. Seule exception : la répétition bornée
ci-dessous (EC bis).

Si la sélection source change après la sélection de cibles,
recalculer leurs compatibilités. Ne jamais conserver
silencieusement une opération devenue ambiguë ou invalide.

### Répétition bornée (EC bis, arbitrage du 27 décembre 2026)

Sur le calendrier des cibles, « Du… au… », le clic glissé, Maj + clic,
Maj + flèche et l'appui long définissent une **période de répétition**,
et non une suite d'ancres.

- Rythme de répétition égal à l'**étendue calendaire du motif source**
  (de la première à la dernière source incluses), sans arrondi à la
  semaine ni fréquence configurable. Il est affiché explicitement.
- Répétition à partir du **début** de chaque période ; les espacements
  des motifs discontinus sont conservés.
- **Aucun dépassement** : une journée au-delà de la fin n'est jamais
  copiée. Le dernier motif peut donc être **incomplet** ; il est
  signalé dans la sélection et dans l'aperçu. Garantie serveur : la
  commande porte les périodes, le serveur recalcule les journées cibles
  et refuse toute journée hors de sa période.
- Les **collisions** sont refusées explicitement, jamais résolues en
  silence : période chevauchant une autre période ou une copie
  manuelle, au poste comme au serveur. Un changement de sources qui
  crée une collision la signale et bloque la prévisualisation.
- Les périodes figurent dans une **liste compacte** sous le calendrier
  des cibles, avec retrait individuel explicite. Un clic sur une
  journée couverte ne retire pas la période.
- Les ancres manuelles (clic, appui simple) et le numéro de semaine
  sont inchangés. Le plafond de 1 500 journées cibles compte les
  journées réellement copiées.
- Le changement de jour de semaine des occurrences reste soumis à
  l'accusé explicite (Q4).
- Les calendriers des sources et le parcours « Supprimer dates » (ED)
  conservent la sélection par période date par date.

## 7. Règles de remplacement

Chaque journée cible est intégralement remplacée par
la projection de sa journée source correspondante.

- Source sélectionnée et renseignée : reproduction des créneaux.
- Source sélectionnée mais vide : effacement de la cible.
- Date source non sélectionnée : cible correspondante intacte.

Pas de choix entre fusion et remplacement.
Pas de priorité entre occurrences concurrentes.
Pas de regroupement des créneaux contigus distincts.

Conserver les portions hors des journées effectivement ciblées.

Dans une période de répétition (section 6), les journées sources
au-delà de la fin de la période ne sont pas copiées : seules les
journées comprises dans la période sont remplacées.

Rendre particulièrement explicites, dans l'aperçu et la
confirmation, l'effacement des cibles correspondant à des
sources vides et le remplacement intégral des cibles renseignées.

## 8. Décalage des jours de la semaine

Autoriser la copie sur un jour de semaine différent.

Exemple : lundi source vers vendredi cible.

Afficher un avertissement explicite dans l'aperçu final,
avec identification du décalage et confirmation volontaire.

Une seule confirmation du décalage pour l'opération globale.
Cette confirmation est contrôlée côté serveur (Q4) : une
opération comportant un décalage est refusée sans accusé
explicite. Réalisation EB : case obligatoire dans l'aperçu,
champ `accuse_decalage` vérifié à la confirmation sur le plan
recalculé, refus 400 sans écriture.

Conserver la possibilité de corriger les ancres.
Le recalage proposé par le moteur ne doit jamais être
appliqué automatiquement.

Aucun avertissement de ce type lorsque les jours
de semaine correspondent.

## 9. Statuts archivés

Si une source contient un statut archivé :

- Afficher un avertissement dans le parcours d'aperçu.
- Demander un statut actif de remplacement pour chaque
  statut archivé distinct.
- Réutiliser la palette graphique existante.
- Ne présélectionner aucun remplacement.
- Appliquer le choix à toutes les occurrences concernées.
- Actualiser l'aperçu avant validation.
- Bloquer la validation tant qu'un choix manque.
- Ne jamais modifier les déclarations sources.

Ce traitement exceptionnel ne doit pas ajouter un écran
ou des réglages permanents au parcours courant.

## 10. Prévisualisation collective

Aperçu obligatoire avant toute écriture.

Décision ergonomique du 12 décembre 2026 :

Présenter le calendrier mensuel prévisionnel correspondant
à l'état qui résulterait de l'opération.

- Vue après opération affichée par défaut.
- Bascule Avant / Après.
- Mise en évidence des journées cibles.
- Navigation entre les mois concernés ; sur PC, affichage de plusieurs
  mois dans la modale si nécessaire.
- Consultation du détail journalier avant/après au clic.
- Représentation explicite des journées devenues non renseignées.
- Identification des remplacements et corrections.
- Synthèse globale de l'ensemble de l'opération.

Conserver les capacités de consultation détaillée prévues
historiquement : détail par semaine ISO repliable et
possibilité de masquer les journées inchangées.

Intégrer ces capacités sans multiplier inutilement les
commandes ou les informations redondantes.

La représentation mensuelle ne remplace pas le détail exact
des créneaux, notamment pour les frontières éditables,
les fragments courts et les changements d'heure.

L'aperçu doit provenir du calculateur serveur.
Ne pas reconstruire un résultat métier approximatif en JS.

Les avertissements et substitutions nécessaires sont
intégrés à cet aperçu.

La validation porte sur l'opération entière,
indépendamment du mois actuellement affiché.

Réalisation EC (27 décembre 2026), arbitrage validé : tous les mois
concernés sont affichés ensemble, sans navigation mensuelle
supplémentaire. Sur PC : un mois agrandi, deux mois équilibrés, jusqu'à
trois mois par ligne au-delà ; empilés sur mobile. Les avertissements
présentent une synthèse toujours visible et un détail dépliable. Voir la
[livraison EC](LIVRAISON_MISSION_05_EC.md).

## 11. Suppression collective

Commande distincte **« Supprimer dates »** (Q1), placée à côté
de « Copie dates » selon les droits d'écriture : barre PC et
menu « … » mobile, conformément à G6, G7 et B-R05.

Réutiliser le calendrier de sélection enrichi des mini-frises
et le parcours d'aperçu collectif, avec des libellés, commandes
et confirmations propres à la suppression.

- Sélection libre des journées, semaines et périodes.
- Navigation sur plusieurs mois et années.
- Aucun filtre par statut.
- Journées passées non sélectionnables.
- Aujourd'hui : supprimer uniquement les portions futures.
- Journées futures : suppression intégrale des déclarations.
- Journées non sélectionnées : inchangées.
- Aperçu avant/après obligatoire.
- Confirmation globale unique.

La suppression produit une absence de déclaration,
et non une déclaration du statut système Indisponible.

Réalisation ED (27 décembre 2026), selon le principe ergonomique
rappelé au lancement : priorité au calendrier, aux informations
essentielles et à l'action principale ; avertissements concis et
secondaires, protections inchangées.

- Un seul calendrier, au premier plan, dans une modale resserrée sur PC ;
  sur mobile, deux étapes (Dates, Aperçu).
- Sélection du composant commun inchangée : clic, semaine ISO,
  « Du… au… », clic glissé, Maj + clic et appui long, date par date.
- Aperçu collectif commun (EC). La synthèse indique que les journées
  deviennent non renseignées, sans statut d'indisponibilité. Vider les
  journées est l'effet demandé : ce n'est pas un avertissement. Seule
  réserve affichée : « aujourd'hui : heures passées conservées ».
- Aperçu et confirmation partagés avec la copie
  (`parcours_collectif.mjs`) : preuve, conflits 409, réponses
  incertaines et rejeu inchangés.

## 12. Temps civil et changements d'heure

Réutiliser les règles validées dans A et B1.

- Transposition des horaires civils locaux.
- Conservation des frontières exactes des journées.
- Conservation des secondes et fractions pertinentes.
- Conservation des occurrences d'heures répétées
  lorsque la destination le permet.
- Seconde occurrence par défaut pour une borne
  devenue ambiguë, avec information.
- Correction explicite des heures inexistantes
  selon la durée réelle du saut.
- Refus global des intervalles invalides ou superposés
  après conversion.
- Refus des dates civiles entièrement inexistantes.

Ne pas effectuer la copie par simple addition
d'une durée UTC de 24 heures par jour.

## 13. Droits, intégrité et concurrence

Réutiliser les contrats métier et transactionnels existants.

- Contrôle des droits de lecture des sources.
- Contrôle des droits d'écriture des destinations.
- Protection absolue du passé.
- Identification explicite de l'agent concerné.
- Présentation persistante du mode gestion d'autrui.
- Revalidation des droits et statuts à la confirmation.
- Contrôle des modifications concurrentes des sources
  et des destinations, y compris les journées vides.
- Détection des modifications suivies d'un retour
  à l'état initial (ABA).
- Acceptation des changements réellement disjoints.
- Aperçu renouvelé en cas de conflit pertinent.
- Nouvelle confirmation intentionnelle après conflit.
- UUID d'opération et rejeu idempotent.
- Traitement explicite des réponses réseau incertaines.
- Aucune écriture automatique hors ligne.
- Transaction unique avec journal et reçu.
- Aucun enregistrement partiel du lot.
- Conservation des lignes intactes et de leurs identifiants
  selon les contrats du moteur.

Réutiliser les protections de cycle de vie, de navigation
et de confirmation développées dans les lots C5 et D,
lorsqu'elles sont applicables.

## 14. Volumes et performances

Références provisoires établies dans B4 :

- Plafond technique de 1 500 journées selon
  les contrats existants.
- Preuve d'aperçu valable 20 minutes.

Conserver ces valeurs initialement.
Réexaminer seulement si les mesures ou la recette le justifient.

Lever la limitation transitoire de 100 destinations
de l'ancien formulaire.

Ne pas imposer d'horizon métier arbitraire.

Mesurer les sélections denses et dispersées,
les aperçus volumineux et le rendu sur smartphone.

Préserver une validation atomique même lorsque
l'aperçu est chargé par mois ou par semaine.

Inclure une année bissextile et plusieurs ancres
dans les scénarios de recette.

## 15. Réalisation et recette

Avant tout développement :

- Inventorier les composants UI réutilisables.
- Vérifier les contrats actuels du calculateur B1
  et des services B2/B3.
- Identifier les limites et raccordements transitoires.
- Présenter un découpage de réalisation raisonnable.
- Identifier les éventuelles divergences documentaires,
  sans rouvrir les décisions métier acquises.

Recette minimale :

- Sélection simple, multiple, semaine ISO et glissement.
- Sélection conservée sur plusieurs mois et années.
- Motifs discontinus et plusieurs ancres.
- Blocage préventif des collisions.
- Chevauchement source/cible avec instantané.
- Source vide et date source omise.
- Remplacement de journées renseignées.
- Décalage hebdomadaire volontaire.
- Substitution d'un ou plusieurs statuts archivés.
- Aperçu mensuel et détail exact avant/après.
- Suppression sélective et protection du passé.
- Aujourd'hui avec créneau en cours.
- Changements d'heure dans les deux sens.
- Droits révoqués et agent désactivé.
- Concurrence sur source, cible et journées vides.
- Double confirmation et réponse incertaine.
- Opération sans effet.
- Atomicité et intégrité SQLite.
- Volumes annuels et sélections dispersées.
- PC et smartphones, clair et sombre.
- Accessibilité clavier et gestes tactiles.
- Non-régression des calendriers et de l'éditeur existants.
- Conservation du contexte après retour ou validation.

La réalisation du lot E reste postérieure à C5.4, C6 et D.
Ce document ne constitue pas une autorisation de développer
ni de modifier les données de l'instance.

Les vérifications préalables ci-dessus ont été réalisées lors
du cadrage du 27 décembre 2026 (section 16).

## 16. Cadrage technique et découpage (27 décembre 2026)

### Constats sur les sources de `5e71840`

- Le calculateur B1 et les services B2/B3 couvrent déjà la copie
  multi-sources et multi-ancres (`motif_copie`,
  `CalculateurDisponibilites.copier`), la suppression par journées
  (`supprimer_jours`, commande du même nom), les substitutions
  obligatoires, l'avertissement `decalage_jour_semaine` avec recalage
  proposé, le plafond de 1 500 journées, la preuve de 20 minutes, le
  contrôle ABA, les reçus et le rejeu. Aucune migration n'est prévue.
- Évolution serveur attendue : contrôle de l'accusé de décalage (Q4).
- Raccordements transitoires à remplacer : vue `copier_journee_disponibilites`,
  gabarit `copier_journee.html` (une seule source), `CopieJourneeForm`
  (limite de 100 dates), libellé « Copier une journée » de `navigation.py`.
  Le gabarit `base_copie_integree.html` n'est plus référencé.
- Aucune interface n'emploie encore la commande `supprimer_jours`.
- Le calendrier mensuel personnel est rendu côté serveur : une lecture
  en lecture seule des mini-frises par mois, avec contrôle des droits et
  période bornée, sera probablement nécessaire pour conserver les
  sélections pendant la navigation.

### Découpage validé

| Sous-lot | Contenu |
|---|---|
| EA | Calendrier de sélection mutualisé : mini-frises, navigation sur plusieurs mois et années, clic, semaine ISO, clic glissé, Maj + clic, appui long, clavier ; lecture mensuelle des mini-frises. Recette physique Android intermédiaire. |
| EB | Parcours « Copie dates » PC et mobile : motif, ancres, collisions, ouverture sur le mois du contexte sans présélection, substitutions, accusé de décalage (Q4), remplacement du formulaire transitoire et retrait du code inutile (Q3). |
| EC | Aperçu collectif : calendrier mensuel Avant / Après, détail journalier, semaine ISO repliable, journées inchangées masquables, synthèse, conséquences explicites, conflits et réponses incertaines. |
| EC bis | Répétition bornée des motifs sur les cibles de copie (section 6), arbitrée le 27 décembre 2026 après la validation de EC. |
| ED | Parcours « Supprimer dates » réutilisant EA et EC (section 11, réalisation du 27 décembre 2026). |
| EE | Recette (changements d'heure, concurrence, volumes, PC et Android), suites globales, documentation, DEC-08, clôture de B9 et B10 de T01. |

Travaux de conception réalisés avec ChatGPT (OpenAI) et Claude (Anthropic).
