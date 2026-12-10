# Mission 05 · C1 · Socle des calendriers personnels

C1 est définitivement validé par le responsable et ChatGPT le
10 décembre 2026. La clôture documentaire attend l’autorisation de commit.
Le point de départ de la réalisation est
`aa8cc24e22a440d24cfd5111646e3f01d42c51ef`, sur
`fonctionnalite/profils-agents`. Le relevé du conteneur local confirme
que `/data` est monté sur `dispo-local-recette-c0` en lecture-écriture,
avec l’image O02 `sha256:8ddb7e882e41d664b20861113c0fb22525604a537234b4a16846c8ca04f0d8e4`.
Les tests automatisés ont utilisé des bases fictives isolées. Le cahier
`mission5.txt` conserve son empreinte de référence.

## Navigation et mémorisation

Le contexte du calendrier est une date civile de référence, une vue
et une cible. L’URL de **Mes disponibilités** accepte `date` au format
ISO, `vue` avec `jour`, `semaine` ou `mois`, et `agent` avec le PK
d’un profil autorisé. Les liens de navigation propagent les trois
paramètres utiles. Le formulaire de saut change la date. Les liens
Jour, Semaine et Mois gardent la date et la cible. Changer d’agent
garde la date et la vue. La navigation de mois en mois ramène le
jour à la dernière date du mois cible quand il n’y figure pas.

Sans vue explicite, le serveur choisit Jour pour un navigateur
signalant un appareil mobile et Semaine dans les autres cas. Le
choix explicite reste disponible sur les deux formats. Une première
entrée ouvre aujourd’hui sur son propre calendrier. Une nouvelle
entrée depuis la navigation principale revient à son calendrier et
reprend la dernière date. Seule cette date est enregistrée en session
serveur. Le navigateur conserve le contexte complet dans l’URL.
L’identité sélectionnée et les disponibilités ne font l’objet d’aucune
mémorisation applicative persistante côté navigateur.

Les parcours transitoires d’ajout, de modification, de suppression,
de copie et de confirmation transmettent `ancre` et `vue` comme
paramètres de retour. L’agent de l’opération reste contrôlé par B2/B3.
La confirmation revient à la cible du résultat de l’opération.
Les retours de page et d’en-tête gardent le contexte.

## Lecture, présentation et habilitations

`calendrier_personnel.py` prépare les bornes civiles et la projection
du calendrier à partir du service de lecture B2/B3. Les écritures et
leur protection restent sous B1/B2/B3. L’écran de transition conserve
le rendu existant de FullCalendar. Ce rendu reçoit les événements
de la période préparée par Django. Les liens de période, un formulaire
de date et le détail des horaires restent accessibles sans JavaScript.

- **Jour.** Détails de la journée sélectionnée. Une lecture sur sa semaine
  ISO permet de calculer le bandeau. Les six autres jours transmettent
  uniquement leurs statuts, sans identifiant de créneau ni horaire.
- **Semaine.** Sept jours civils du lundi au dimanche, avec numéro et
  année ISO de l’ancre. Le déplacement d’une semaine conserve son jour relatif.
- **Mois.** Mois civil entouré des seuls jours adjacents nécessaires à
  compléter les semaines, sur au plus 42 jours. Une journée vide
  reste distincte d’une plage explicitement non mobilisable.

L’écran exécute une seule requête sur `planning_disponibilite`.
Elle impose les bornes de chevauchement en UTC. Les résultats
sont recoupés avec la portée affichée et les droits de lecture avant
leur sérialisation. La première ouverture écrit la date dans la
session. La recette vérifie un plafond de 10 requêtes Django pour une
lecture courante d’un agent ordinaire, à 15 et à 100 agents.

Le sélecteur est accessible aux seuls titulaires du droit de gérer
les disponibilités d’autrui. Il liste les agents opérationnels
actifs et réutilise la recherche et le classement de l’annuaire.
Les matricules sont conservés comme chaînes. Un délégué sans profil
personnel choisit explicitement sa cible. Une bannière identifie
la cible et le mode de consultation ou de gestion. Les anciens
parcours de fiche restent disponibles pour l’historique des agents
désactivés aux titulaires de ce droit.

Un gestionnaire dépourvu du droit historique voit, pour autrui,
toute la journée actuelle et le futur. Le droit historique seul
donne accès aux lectures prévues par B2/B3 avec un lien direct
autorisé, sans sélecteur ni commandes de gestion. Les droits et
l’état de la cible sont recontrôlés à chaque ouverture et lors des
opérations.

## Contrat réutilisable

La projection sérialisée dans `donnees-calendrier-personnel` contient
la cible, la vue et l’ancre, l’instant UTC de référence, le fuseau
et la date d’aujourd’hui. Les futures vues reprennent les mêmes
données.

| Élément | Information |
| --- | --- |
| `jours` | Date civile, début et fin UTC, durée réelle en secondes, jour actuel, autorisation de lecture, éventuelle date inexistante. |
| `transitions` | Instant UTC, heures locales immédiatement avant et après le saut, variation d’offset en secondes. Le calcul couvre le changement intrajournalier d’Europe/Paris et un saut à l’ouverture du jour. |
| `portions` | PK du créneau, PK de l’agent, deux bornes UTC et locales avec occurrence éventuelle, statut, indicateurs de passé et de créneau en cours, édition possible. Deux portions de jours différents peuvent référencer le même PK. |
| `originale` | Bornes exactes de la ligne entière lorsqu’elle est intégralement visible et que leur transmission est autorisée. Valeur absente en cas de clipping ou d’incertitude. Le formulaire continue de relire la ligne côté serveur. |
| `statut` | PK, code, libellé, couleur contrôlée, ordre, archive et caractère mobilisable. |
| `bandeau` | Dates civiles et ensemble ordonné des statuts visibles de la semaine ISO, avec autorisation de lecture. |

Les portions sont découpées aux vrais minuits locaux avec B1, sans
fusion des contigus. Les journées de 23 h et 25 h gardent une durée
exacte. Le rendu transitoire de FullCalendar utilise un axe civil
simple. Pour un intervalle dont la fin civile ne suit pas le début
civil pendant l’heure répétée, la liste détaillée donne les horaires
et les occurrences exactes. Les axes et proportions définitifs pour
ces journées relèvent de C2, C3 et C4.

## Suite du lot C

Les contrats de navigation et de données ci-dessus servent de référence
à C2, C3 et C4. C2 est le prochain sous-lot, sous réserve d’une
autorisation explicite.

- **C2** transforme la semaine ISO en vue horizontale d’ordinateur.
- **C3** reprend les mêmes portions et le bandeau pour les vues verticales
  Jour et Semaine sur smartphone.
- **C4** reprend la grille civile bornée et les statuts configurés pour le
  mois sur les deux formats. Une journée vide représente une absence de
  déclaration. La mission 07 définira la confirmation explicite.
- **C5** raccorde les interactions graphiques et l’actualisation
  automatique. Vérifier alors que seules les interactions utilisateur
  pertinentes prolongent les sessions persistantes, conformément à O02.
- **C6** harmonise les représentations puis mène la recette finale.

## Vérifications

La revue du rendu transitoire a utilisé Firefox hors ligne avec deux
pages fictives issues d’une base isolée. La capture à 1 440 × 900 px
montre la semaine personnelle. Celle à 390 × 844 px montre le jour
d’un autre agent avec son signalement, le retour à son calendrier et
le bandeau hebdomadaire. La navigation sur smartphone physique a
ensuite été validée lors de la recette humaine.

La recette automatisée a utilisé l’image O02 dans des conteneurs
temporaires sans réseau ni montage des volumes actifs. Elle a exécuté
la suite Django standard et la suite sur fichier avec
`config.settings_concurrence`.

| Vérification | Résultat |
| --- | --- |
| Django standard | 1 103 recensés, 1 066 réussis, 37 ignorés, aucun échec, 92,056 s. |
| Django sur fichier SQLite | 1 103 recensés, 1 102 réussis, 1 ignoré, aucun échec, 114,662 s. |
| JavaScript | 32 réussis, aucun échec ni ignoré, 79,781 ms. |
| Collecte statique, `check`, `makemigrations --check --dry-run` | 182 fichiers collectés et 546 post-traités. Aucun problème Django ni migration manquante. |

## Recette indépendante et validation finale

La sauvegarde préalable
`<sauvegardes-locales>/avant-c1-<horodatage>` contient
la base SQLite de 1,2 Mio et l’archive des photos. Le manifeste SHA256
a été vérifié avec la base et l’archive.

L’image `dispo-local-web:mission-05-c1`
(`sha256:920feb3128475712f119fb7c009abd724c1bd5746a48878f8638f502b9ffd198`)
a été construite en 4,4 s et activée le 10 décembre 2026 à 12:13:45.
Gunicorn était opérationnel et la réponse HTTP était 302. La collecte
a produit 182 fichiers statiques et 546 fichiers post-traités. Le
contrôle Django était conforme. Les 53 migrations étaient présentes
et aucune migration n’était à appliquer. L’intégrité SQLite et les
clés étrangères étaient conformes.

Le volume `dispo-local-recette-c0` est monté sur `/data` et le
montage de personnalisation `/branding` est en lecture seule. La base
comptait 16 comptes, 15 profils agents et 4 261 disponibilités avant
la recette humaine. Le volume `dispo-local_dispo_data` et l’image O02
ont été conservés.

| Scénario de recette humaine | Résultat |
| --- | --- |
| H01 · Navigation temporelle | Validé |
| H02 · Accès direct à une date | Validé |
| H03 · Changement de vue Jour, Semaine et Mois | Validé |
| H04 · Sélecteur et signalement du contexte d’autrui | Validé |
| H05 · Conservation du contexte au changement d’agent | Validé |
| H06 · Mémorisation selon l’arbitrage B | Validé |
| H07 · Respect des habilitations | Validé |
| H08 · Navigation sur smartphone physique | Validé |
| H09 · Conservation du contexte après modification d’un créneau | Validé |

Les neuf scénarios ont réussi, sans anomalie ni observation
supplémentaire. La recette fonctionnelle porte sur le rendu
transitoire FullCalendar. Les futures représentations graphiques
feront l’objet de leurs propres recettes en C2, C3 et C4.

## Fichiers

- Socle et raccordement · `app/planning/calendrier_personnel.py`,
  `views.py`, `navigation.py` et le paramètre de référence de la lecture dans
  `services/ecritures_disponibilites.py`.
- Interface transitoire · `mes_disponibilites.html`, les trois templates
  de formulaire, copie et aperçu, `calendrier_personnel.css` et
  `calendrier_personnel.js`.
- Recette · `test_calendrier_personnel.py`, trois fichiers de tests Django
  adaptés au calendrier borné et `tests_js/calendrier_personnel.test.js`.
- Documentation · ce rapport, la passation et la feuille de route.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
