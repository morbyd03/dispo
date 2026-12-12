# Mission 05 · C5.2-C — Composition du brouillon hebdomadaire

12 décembre 2026 · Branche `fonctionnalite/profils-agents` · Base
`48a69514036f18f9acfd3a2e3817b80b41ffc692` · Clôture fonctionnelle validée.

Réalisation avec ChatGPT (OpenAI) et Codex.

## Validation finale du 12 décembre 2026

Le responsable valide la clôture fonctionnelle de C5.2-C. La recette
humaine générale est favorable et la recette humaine ciblée finale
est validée intégralement, avec **7/7 contrôles OK**. C52C-O04 et
C52C-O05 sont résolues.

Le bilan automatisé final compte 74 tests JavaScript réussis, 65 tests
SQLite fichier réussis et 1 158 tests Django standard réussis, avec
39 tests Django standard ignorés.

C52C-O01 et C52B-O03 restent ouverts pour C5.2-D et C5.3 sur la prise
d’effet des modifications des créneaux entamés. La prochaine étape est
**C5.2-D**, l’enregistrement et le cycle de vie du brouillon.

## Parcours livré

- Le mini-calendrier de la semaine PC éditable s’ouvre sous son bouton.
  Un choix de date, un clic extérieur ou Échap le referme. La sélection
  dans la semaine synchronise le calendrier et les liens contextuels.
  La frise garde sa largeur et sa position à l’ouverture (C52B-O09).
- Le bouton **+** de la barre ouvre le formulaire classique depuis la
  date consultée (C52B-O10). **Copier une journée**, dans le panneau,
  ouvre le parcours existant avec le même contexte (C52B-O11).
- **Ajouter un créneau** choisit le premier espace utilisable ou cherche
  en priorité après le fragment sélectionné. **Insérer à l’heure cliquée**
  conserve la minute et, le cas échéant, l’occurrence. Le créneau initial
  utilise IND et se limite à la journée. Quand la journée est pleine,
  l’ajout propose un remplacement à la première borne admissible ou
  après le fragment sélectionné, suivant le contexte.
- Les poignées, le déplacement et les curseurs suivent la grille de
  quinze minutes. Les champs et leurs sélecteurs d’occurrence permettent
  la saisie à la minute, y compris les formes courtes et `24:00` en fin.
  Une erreur de saisie conserve la valeur et l’associe au champ.
- La projection conserve l’identité de chaque fragment jusqu’aux
  microsecondes. Les portions provisoires ont un contour en tirets. Les
  portions contiguës du même statut se rejoignent visuellement tout en
  conservant leurs cibles individuelles. L’animation de glissement est
  locale et la projection du serveur s’affiche au relâchement.
- **Annuler**, **Rétablir**, leurs raccourcis hors des champs et **Tout
  annuler** agissent sur les projections de la semaine entière. Une
  nouvelle action acceptée ferme la branche de rétablissement. La barre
  affiche le nombre d’actions provisoires. **Enregistrer** est désactivé.

Le client prépare une intention à la fois sur les références de la
projection acceptée. Une sélection reste possible pendant le calcul.
Annuler une préparation invalide sa réponse même si celle-ci arrive
ensuite. Une erreur laisse la dernière projection acceptée disponible.
Le navigateur utilise le contexte d’ouverture et les métadonnées des
sept journées, dont leur intervalle UTC et leur visibilité. Le serveur
compose et restaure les portions recouvertes via les routes C5.2-A.
L’historique conserve les snapshots de ce rejeu en mémoire. Les UUID
utilisent `crypto.randomUUID()` ou `crypto.getRandomValues()`.
Le signal d’activité accompagne les actions humaines qui déclenchent
une requête, dont une reprise explicite de l’ouverture.

### Point à arbitrer · Créneaux entamés

Le contrôle temporel C5.2-A utilise à la fois la référence signée à
l’ouverture et l’heure de la préparation. Sur un créneau entamé, un
raccourcissement de la fin future peut passer après écoulement du temps.
Une suppression, un déplacement ou un changement de statut qui prend
effet dès la référence d’ouverture modifie en revanche les secondes
écoulées depuis cette référence. Le serveur renvoie alors
`409 brouillon_devenu_passe`. Le parcours affiche ce refus et conserve
le brouillon précédent.

Le test HTTP fixe l’ouverture à `09:00:00.123456`, avance de trois
secondes, vérifie que la fin à `16:34` est projetée et que la suppression
est refusée. Le contrôle de temps existant a été conservé. Un arbitrage
reste nécessaire pour définir comment déplacer explicitement la borne
de prise d’effet de ces actions vers l’heure courante et rejouer les
intentions qui dépendent de la projection précédente. C52B-O03 est
donc partiellement couvert.

### Protection provisoire

Un brouillon actif ou un calcul en cours déclenche l’avertissement
natif du navigateur lorsqu’une commande quitte le document, y compris
vers le formulaire classique, la copie ou une autre semaine. Un
changement de jour dans la semaine garde le brouillon. Une bascule
vers le format mobile affiche un rappel et conserve le brouillon tant
que le document courant est ouvert. L’avertissement dépend de l’activation
utilisateur et du comportement du navigateur. La récupération après un
rechargement, la redirection contrôlée et la confirmation définitive
relèvent de C5.2-D.

## Vérifications avant les correctifs de recette

Essais sur AsthePC avec Python 3.14.10, Node 22.23.4 et Firefox 162.0.
La base SQLite, les statiques collectées et le profil Firefox étaient
isolés. Le jeu fictif contient des archives, des identifiants supérieurs
à la précision entière JavaScript, des fractions de seconde et des
journées de changement d’heure. L’horloge de la recette Firefox est
figée au 10 décembre 2026 à 10 h, heure locale. Les tests Django
couvrent aussi l’avancement de l’horloge.

| Vérification | Résultat |
| --- | --- |
| JavaScript complet | 71 réussis. Aucun échec ni scénario ignoré. |
| Django ciblé · brouillon HTTP, composition, confirmation, calendrier et frise | 94 réussis. Deux cas de concurrence sur SQLite fichier exécutés dans la passe dédiée. |
| SQLite fichier · brouillon HTTP, composition et confirmation | 64 réussis, dont les deux cas de concurrence du brouillon. |
| Django standard `test planning` | 1 157 réussis, 39 ignorés par la configuration standard, aucun échec. |
| `check`, `makemigrations --check --dry-run`, `collectstatic`, `git diff --check` | Réussis. Aucune migration générée. |
| Firefox PC · 1 024, 1 440 et 1 920 × 900 | Frises de 654, 1 070 et 1 550 px. Hauteur de 398 px et positions stables. Choix de date, Échap, clic extérieur, + classique et copie vérifiés. |
| Firefox · interactions | Insertion, deux saisies au clavier, poignée de fin, déplacement, curseur au clavier, statut, suppression, annulation et rétablissement, nouvelle branche, infobulle C52B-O08, passage à un viewport mobile puis retour. |
| Firefox · droits et temps | Passé en lecture seule, distinction du créneau entamé, édition pour autrui habilité, mode consultation pour autrui, heure inexistante et seconde occurrence. |
| Firefox · mobile | Viewport 390 × 844. Une ouverture hebdomadaire mobile conserve le bouton de déclaration mobile. Le client graphique reste inactif. |
| Effets métier de la recette Firefox | Empreintes identiques avant et après. 13 disponibilités, aucun journal métier, aucun reçu. Les 12 POST du scénario final ciblent la préparation. |

Les tests JavaScript incluent les contextes d’insertion, les espaces
trop courts, les formats de saisie, le rejeu hors ordre et la branche
de rétablissement. Django couvre la restitution des bornes au cours
de projections successives et le refus métier sur les deux transitions
horaires. La recette mobile a utilisé un viewport Firefox sur PC.
Les protections de fermeture restent à vérifier manuellement sur les
navigateurs utilisés par les agents.

## Captures Firefox

- [Composition à 1 440 px · clair](captures/mission-05-c5-2-c/composition-1440-clair.png)
- [Composition à 1 440 px · sombre](captures/mission-05-c5-2-c/composition-1440-sombre.png)
- [Heure répétée · sombre](captures/mission-05-c5-2-c/heure-repetee-1440-sombre.png)
- [Semaine mobile à 390 px · sombre](captures/mission-05-c5-2-c/semaine-mobile-390-sombre.png)

## Scénarios de la recette humaine générale

1. Sur une semaine fictive, ouvrir le mini-calendrier, choisir une date
   de la semaine, puis le rouvrir et le fermer par clic extérieur et
   Échap. Vérifier la date reprise par **+** et **Copier une journée**.
2. Essayer une journée vide, une journée pleine, un espace inférieur à
   deux heures et un fragment qui finit à minuit. Comparer **Ajouter
   un créneau** et **Insérer à l’heure cliquée** sur un même fragment.
3. Déplacer une insertion, réduire sa fin, puis la supprimer. Vérifier
   la restitution des portions couvertes. Enchaîner avec une action
   sur un second jour. Essayer l’annulation, le rétablissement et une
   nouvelle action après annulation. Vérifier le Ctrl+Z natif du champ.
4. Essayer un créneau archivé, un créneau entièrement passé et le
   raccourcissement de la fin d’un créneau entamé. Pour l’heure
   répétée, comparer les deux occurrences dans les champs et en frise.
5. Avec des actions en cours, ouvrir un formulaire classique puis
   choisir de rester dans l’éditeur. Vérifier le brouillon et le
   compteur au retour. Comparer aussi les thèmes et le format mobile.

## Périmètre du diff

Les principaux fichiers sont les modules `editeur_hebdomadaire.mjs`,
`composition_hebdomadaire.mjs` et leur intégration à la frise civile,
aux templates de semaine et aux styles du calendrier. Les suites
JavaScript et Django couvrent le client et le raccordement C5.2-A.
La feuille de route, la passation et les conventions intègrent les
ajustements validés. HEAD reste au point de reprise, et les trois
éléments hors suivi préexistants ont conservé leurs empreintes.

C52B-O05, C52A-O01, O02 et O04 sont traitées. La synchronisation de la
navigation (C52B-O06) a été vérifiée dans Firefox. C52A-O03 reste à
reprendre pour la résolution de l’issue d’une confirmation en C5.2-D.
B03-O01 et B03-O02 conservent leurs échéances C5.4 et C5.3.

## Correctifs après la première recette humaine

Les correctifs C52C-O04 et C52C-O05 ont été validés lors de la
recette ciblée finale du 12 décembre 2026.

### C52C-O04 · Déclaration classique dans la barre

En semaine PC éditable, le **+** rouge suit immédiatement **Semaine**
et **Mois**. Les trois commandes restent groupées quand la barre se
replie. En Firefox, le bouton mesure 36 px de haut, présente un rayon
de 6 px et se trouve à 8 px de **Mois**, à 1 024, 1 440 et 1 920 px.
Le libellé accessible et l’ouverture du formulaire classique avec
l’ancre consultée sont conservés. Le groupement PC est masqué sur
mobile, où le parcours de déclaration conserve son bouton dédié.

### C52C-O05 · Deux bornes éditables indépendamment

Les champs et curseurs alimentent une saisie locale rattachée au
fragment sélectionné. Une borne peut dépasser ou égaler l’autre.
Le panneau conserve les valeurs et signale l’incohérence. La frise
masque alors le fragment concerné, avec son identité et sa projection
acceptée toujours disponibles dans l’éditeur. Le texte garde sa
précision à la minute et le curseur reste sur son pas de quinze minutes.

À la sortie d’un champ, avec **Entrée**, à la fin d’un geste sur
un curseur ou au choix d’une occurrence, l’éditeur prépare une seule
intention avec l’ensemble des bornes modifiées dès qu’elles sont
cohérentes. Une borne intacte garde sa référence UTC exacte.
La protection du passé et les autres validations restent appliquées
par le serveur. L’historique reçoit uniquement la projection acceptée.
En cas de refus, la saisie reste disponible. On peut la corriger ou
relancer depuis un champ horaire avec **Entrée**.

**Abandonner la saisie horaire** restaure le fragment de la dernière
projection acceptée. Une tentative de sélection d’un autre jour ou
fragment demande de confirmer l’abandon ou de rester sur la sélection
courante. L’avertissement natif avant de quitter la page inclut désormais
une saisie locale, même quand le compteur est à zéro. Tant qu’une
saisie reste ouverte, les autres actions sur le brouillon sont en
attente, à l’exception de **Tout annuler** qui demande confirmation.
Le calcul verrouille brièvement les champs jusqu’à la réponse du
serveur. Le bouton d’abandon reste accessible pendant ce délai.
C5.2-D devra vérifier la présence de cette saisie avant toute
confirmation définitive. C52C-O01 et C52B-O03 sur la prise d’effet des
modifications des créneaux entamés restent reportées à C5.2-D et C5.3.

### Vérifications finales après correctifs

| Vérification | Résultat |
| --- | --- |
| JavaScript complet | 74 réussis. Les nouveaux tests couvrent les deux ordres, l’égalité exacte, les fractions de seconde et les heures civiles. |
| Django ciblé | 95 réussis, deux cas de concurrence exécutés dans la passe SQLite fichier. |
| SQLite fichier · brouillon HTTP, composition et confirmation | 65 réussis, dont les deux cas de concurrence. |
| Django standard | 1 158 réussis, 39 ignorés par la configuration standard, aucun échec. |
| Contrôles | `check`, `makemigrations --check --dry-run`, `collectstatic` et `git diff --check` réussis. |
| Firefox 162.0 sur une instance isolée | Géométrie du **+** en semaine personnelle et en gestion d’autrui aux trois largeurs. Formulaire classique, vue Mois et viewport mobile de 390 × 844 vérifiés. |
| Firefox · saisie et protection | Début puis fin, fin puis début, égalité, curseurs, saisie à la minute, perte de focus, abandon explicite, dialogue de sélection dans les deux sens et avertissement natif avant navigation. Refus serveur avec les valeurs conservées, occurrence répétée et heure inexistante. Annulation et rétablissement après une préparation groupée. |
| Effets métier de la recette Firefox | Quatre projections acceptées et un refus temporel, tous sur la route de préparation. Empreintes identiques pour les 13 disponibilités, le journal et les reçus. |

Les modules `editeur_hebdomadaire.mjs` et `composition_hebdomadaire.mjs`
portent la saisie locale et sa comparaison des bornes civiles. Les
templates et les styles de la semaine rapprochent les commandes et
rendent l’état de saisie accessible. Le contrat HTTP reste celui de
C5.2-A.

- [Saisie temporairement incohérente · clair](captures/mission-05-c5-2-c/correctif-bornes-incoherentes-1440-clair.png)
- [Bouton + et gestion d’autrui · sombre](captures/mission-05-c5-2-c/correctif-plus-1440-sombre.png)

### Recette humaine ciblée

Bilan validé par le responsable le 12 décembre 2026 avec **7/7
contrôles OK**. Les parcours ci-dessous servent de référence pour une
recette ultérieure.

1. Sur une semaine fictive, vérifier le **+** à côté de **Mois** dans
   son calendrier et sur le calendrier d’un agent géré.
2. Sur un créneau 05:00–10:30, saisir 14:00 au début puis passer à
   la fin. Vérifier la saisie conservée et le fragment temporairement
   masqué. Saisir 18:00 et constater une seule action dans le compteur.
   Essayer **Annuler** et **Rétablir**.
3. Repartir d’un créneau identique. Saisir une fin égale au début,
   puis avancer le début. Refaire le parcours aux curseurs. Sur une
   saisie incohérente, essayer un autre jour et choisir de rester.
   Vérifier ensuite **Abandonner la saisie horaire**.

## Décisions du 12 décembre 2026 pour le futur lot D

Ces décisions complètent le cahier des charges du lot D de la mission
05, consacré à la refonte du formulaire classique.

- Formulaire compact V2 commun sur PC et mobile.
- Dates et heures regroupées sur une même ligne.
- Sélecteurs escamotables.
- Roues horaires tactiles à défilement inertiel et saisie directe à la minute.
- Tuiles de statut harmonisées avec celles de l’éditeur hebdomadaire.
- Statut IND par défaut en création.
- Date de fin identique à la date de début par défaut, avec l’heure de fin vide.
- Préremplissage contextuel depuis les différentes vues.
- Déclarations multijours dans le même parcours que les déclarations sur une journée.
- Validation directe sans recouvrement et prévisualisation obligatoire en cas de conséquences sur d’autres créneaux.
- Confirmation explicite des suppressions.
