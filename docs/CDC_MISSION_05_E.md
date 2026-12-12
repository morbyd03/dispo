# Mission 05 — Lot E
## Copie et suppression collectives

Cadrage fonctionnel et ergonomique consolidé le 12 décembre 2026.
Réalisation maintenue dans le périmètre v0.2.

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

Sur ordinateur :

- Deux calendriers côte à côte.
- Sources à gauche, destinations à droite.
- Prévisualisation puis validation globale.

Sur smartphone :

- Premier écran : sélection des sources.
- Deuxième écran : sélection des destinations.
- Troisième écran : aperçu et validation.

Conserver les sélections lors des retours entre écrans
et des changements de mois ou d'année.

Réutiliser les composants de navigation temporelle existants.
Préremplir selon le contexte d'ouverture, sans imposer
une sélection définitive à l'utilisateur.

## 4. Présentation des calendriers

Décision ergonomique du 12 décembre 2026 :

Utiliser un calendrier de sélection compact enrichi des
mini-frises du calendrier mensuel personnel.

- Mini-frises proportionnelles sans texte imposé.
- Couleurs des statuts configurées dans l'instance.
- Distinction entre absence de déclaration et indisponibilité.
- Sélection visible sans masquer les couleurs des créneaux.
- Légende commune aux deux calendriers sur ordinateur.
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

Ne pas ajouter de commande de répétition périodique,
de fréquence ou de génération automatique d'ancres.

Si la sélection source change après la sélection de cibles,
recalculer leurs compatibilités. Ne jamais conserver
silencieusement une opération devenue ambiguë ou invalide.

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

## 8. Décalage des jours de la semaine

Autoriser la copie sur un jour de semaine différent.

Exemple : lundi source vers vendredi cible.

Afficher un avertissement explicite dans l'aperçu final,
avec identification du décalage et confirmation volontaire.

Une seule confirmation du décalage pour l'opération globale.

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
- Navigation entre les mois concernés.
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

## 11. Suppression collective

Réutiliser le calendrier de sélection enrichi des mini-frises
et le parcours d'aperçu collectif.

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

Travaux de conception réalisés avec ChatGPT (OpenAI).
