# Inventaire des composants techniques et graphiques

Le relevé couvre les composants utilisés par l’image C4-bis finale. [Table des gabarits et dépendances](gabarits.tsv) · [Routes, vues et rattachements](routes.tsv) · [Inventaire des interfaces](interfaces.tsv)

## Socle CSS

| Source | Rôle observé | Paramètres et points de rupture |
| --- | --- | --- |
| `theme.css` | Variables de surfaces, textes, accents, succès, alerte, danger, champ, ombre et rayon. Logo, thème et bandeau de préproduction | `--bg`, `--surface`, `--primary`, `--primary-text`, `--text-muted`, `--sidebar-*`, `--input-bg`. Thème sombre par `data-theme`. Bandeau à 480 px. Réduction des animations par préférence système. |
| `base.html` | Structure du site connecté, barre latérale, barre mobile, fond et alternatives de navigation | Bascule à 800 px. Barre mobile de 56 px hors préproduction. |
| `gestion_agents.css` | Primitives de listes, filtres, cartes, états et actions administratives | Préfixes `.interface-agents`, `.bouton-agents`, `.tableau-agents`. Adaptations à 600 px. |
| `annuaire.css` | Recherche et résultats annuaire, cartes sur petits écrans | Paliers à 1 000, 1 001 et 1 200 px. Résultats réutilisés dans la réponse partielle. |
| `fiche_agent.css` | Sections de fiche, onglets, accordéons, identité, édition et barres de commandes | Bascule à 800 px et préférences de survol. Mise en page à une ou plusieurs colonnes selon contexte. |
| `profil.css` | Cartes de profil, demandes, journal, états et formulaires de compte | 900 et 700 px, règles pour pointeur grossier. Barre d’envoi fixe à 700 px ou moins avec plusieurs éléments préparés. |
| `qualifications_collectives.css` | Matrices, en-têtes et colonnes collants, cellules, sélections, dates et barre de lot | Paliers 800 et 801 px, règles pour `pointer: coarse`. Défilement interne à la matrice. |
| `habilitations.css` | Matrices de droits, provenance, panneaux de profil, droits gagnés ou perdus | Paliers 520 et 800 px, règles pour `pointer: coarse`. Réutilise les primitives de matrices. |
| `referentiels.css` | Catalogues, adaptation des listes, grille de galons et notes d’impact | Paliers 950 et 951 px. Correspondance entre tableau bureau et cartes mobile. |
| Styles intégrés aux gabarits | Disponibilités et copie, planning hebdomadaire, récupération, erreur, formulaires anciens, import/export et mots de passe | Planning collectif à 800 px, calendrier personnel à 760 px, changement de mot de passe à 600 px. Les pages autonomes de disponibilité et d’erreur possèdent leurs propres règles. |
| FullCalendar et Django Admin | Calendrier et contrôles natifs de FullCalendar. Langage graphique technique Django | Dépendances locales embarquées. Les thèmes de Django Admin utilisent une convention distincte. |

La palette principale emploie notamment `#f1f3f5` et `#fff` en clair, `#121316` et `#1e2025` en sombre. Le rouge principal `#b91c1c` reste identique entre thèmes, tandis que le texte accentué devient `#f87171` en sombre. Les menus gardent un fond foncé dans les deux modes. Les erreurs utilisent une palette séparée avec une action bleue. Le catalogue des statuts fournit aussi des couleurs métier propres à l’installation. [OBS-010 et OBS-028](index.html#synthese)

La plupart des écrans diSPo emploient une pile système sans serif. Les formulaires autonomes de disponibilité et la suppression laissent le navigateur afficher des titres en serif. Les tailles, graisses et espacements varient entre les feuilles communes et les styles de pages. [DIS-03 et DIS-05](index.html#resultats)

## Composants visibles

| Composant | Variantes attestées | Mutualisation envisageable et particularités |
| --- | --- | --- |
| Navigation globale | `base.html`, `_navigation.html`, `_indicateur_navigation.html`, liens et groupes repliables, tiroir mobile, compteur de dossiers | Une attribution de rubrique explicite serait commune aux chemins directs et aux liens de menu. La présence des groupes et actions dépend des droits. |
| Thème | `_theme_head.html`, `_bouton_theme.html`, préférence du profil et thème du système. `erreur.html` lit la préférence avec son propre style | Traiter commutateur, état actif, nom accessible et persistance comme un ensemble. Préserver la capacité de l’erreur à se rendre sans contexte de requête. |
| Identité | Avatar partagé, photo privée, logo générique, grade et galon, puces de fonction, nom long | `_avatar_agent.html`, `_galon.html`, `_grade.html`, `_contact_agent.html` et variantes de fiche. Les coordonnées et la photo restent conditionnées au rôle et à la cible. |
| Boutons et actions | `.bouton-agents`, `.bouton-agents-principal`, `.bouton-danger-fiche`, `.btn`, commandes natives FullCalendar et Django | Définir hiérarchie, état désactivé, surface tactile et verbes communs. Créer, archiver, réactiver, supprimer et confirmer restent des intentions distinctes. |
| Icônes | Logo et galons SVG, glyphes de chevron et crayon, symboles d’état, hamburger, indicateur de notification et pictogrammes FullCalendar | Le catalogue de navigation définit aussi des glyphes non employés par les liens rendus. Arbitrer les usages avant d’enrichir le vocabulaire. Conserver l’équivalent textuel des états. |
| Formulaires | Champs Django, widgets natifs, champs de sécurité intégrés, filtres de listes, dates en tableau, galons radio et recherche dans des choix | Partager groupes, labels, aide, erreurs, tailles et alignements. Les meilleures largeurs peuvent différer entre formulaire de connexion et tableau de saisie. |
| Fiche, panneaux et accordéons | `fiche_agent.html`, `_fiche_*.html`, profil de droits dans un `dialog`, dates avec `dialog`, copie via iframe, disponibilité via overlay | Formaliser le choix entre page, panneau, dialogue et accordéon. Vérifier la restitution du focus et l’URL de secours par composant. |
| Cartes et tableaux | Cartes d’identité, demandes par élément, annuaire tableau ou cartes, catalogues, journal et matrices | Réutiliser les surfaces et en-têtes selon le type de donnée, sans imposer une transformation en cartes des tableaux qui exigent des comparaisons entre colonnes. |
| Matrices | Fonctions, qualifications, profils attribués, habilitations individuelles, gestion des profils | `_resultats_matrice.html` et `_table_habilitations.html` partagent les primitives de styles mais ont des protocoles et sélections différents. Rapprocher repères de défilement, légende et état du lot. |
| Confirmations | Pages dédiées de disponibilités et référentiels, aperçus CSV, matrice et habilitation, formulaire de décision, aperçu imbriqué de fiche | Standardiser la séquence des actions et la structure avant/après. Le traitement par élément, le retrait sensible, la confirmation personnelle et les droits cumulés exigent des libellés dédiés. |
| Messages et alertes | `_messages_profil.html`, messages Django, `.profil-message`, `.errorlist`, `.erreur`, sorties dédiées et alertes de dialogue | Mutualiser niveau, titre, aide de reprise, annonces dynamiques et place du message. Certains handlers doivent conserver un rendu minimal sans état de session. |
| États métier | Qualification attribuée, expirée, proche, archivée, dates inconnues. Compte, traitement d’une demande, source de droits, statut de disponibilité | `_etat_qualification.html`, `_etat_demande.html`, `_etat_profil_habilitation.html`, `_etiquette_statut_disponibilite.html`. Comparer rendu texte, symbole et couleur en état normal, inactif et préparé. |
| Barres fixes et collantes | Barre mobile, récapitulatif de lot, commandes d’édition, barre d’envoi de demandes, bandeau de préproduction | Mesurer l’occupation combinée, le cas zéro modification et les marges de sécurité pour clavier virtuel, bas de page et futurs écrans installés. |
| Recherche, filtre et pagination | `_recherche_annuaire.html`, `_recherche_matrice.html`, `_filtres_referentiels.html`, formulaire du journal, résultats et `_pagination.html` | Partager emplacement, commande de réinitialisation et annonce des résultats. Les recherches qui masquent des opérations doivent préserver les sélections et signaler leur portée. |

## JavaScript

| Fichier | Responsabilité | Stockage ou mécanisme |
| --- | --- | --- |
| `menu_lateral.js` | Ouverture et fermeture, focus et groupes du menu | Préférence locale des groupes, gestion du tiroir et de son fond. |
| `fiche_agent.js` | Onglets et accordéons du même document, sections et actions de fiche | Lien entre fragment d’URL et rubrique. Supports communs à l’agent et au responsable. |
| `recherche_dynamique.js` | Recherche temporisée et actualisation des résultats dans annuaire, matrices, demandes et journal | `X-Dispo-Resultats`, gestion de réponses arrivant en retard, état de chargement, URL et contexte. |
| `filtres_choix.js` | Recherche dans les listes de champs d’un formulaire | Filtrage distinct de la recherche serveur. Les choix déjà cochés restent traitables. |
| `qualifications_collectives.js` | Préparation et reprise des opérations de fonctions/qualifications, dates, chargement des cellules | `sessionStorage`, prévisualisation serveur, état et nombre d’opérations masquées. |
| `matrices_habilitations.js` | Préparation de lots, création transitoire, sources de droits et panneau de profil | Lot par mode dans `sessionStorage`, échange partiel et formulaire de confirmation. |
| `nouvelle_demande.js` | Changement de type de demande dans le profil | `X-Dispo-Formulaire-Demande`, réinitialisation du panneau, alternative avec soumission serveur. |
| `demandes_groupees.js` | Opérations préparées, dates et filtres, contrôles et compteurs de décision | État lié au formulaire, boutons de décision collective, seuil de deux éléments pour la classe de barre fixe. |
| `protection_saisie.js` | Avertissements de départ et protection de la soumission | Progression utilisateur et verrou visuel pendant le POST. |
| Scripts intégrés de calendrier et de copie | Vue calendrier, clic créneau, ouvertures modales, sélection de journées et soumissions | FullCalendar local, formulaire modal, iframe et récupération après fermeture. |
| `_theme_head.html` | Lecture de la préférence, application de `data-theme` et choix système | `localStorage` et événement de stockage, sans synchronisation par compte. |

Le catalogue [gabarits.tsv](gabarits.tsv) recense 95 fichiers. Le fragment `planning/filtres_agents.html` a été lu et aucune inclusion ni utilisation dans une vue n’a été retrouvée dans les sources du dépôt. Les parcours actifs disposent d’autres formulaires de filtre. Il est donc inventorié comme composant sans entrée visuelle identifiée. Les pages natives d’administration sont référencées dans l’inventaire par leurs gabarits Django. La disponibilité du comportement de sauvegarde repose sur les vues et services, en plus de l’état du bouton.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
