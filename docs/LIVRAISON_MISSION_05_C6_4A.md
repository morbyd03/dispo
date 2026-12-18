# Mission 05 · C6.4a — Frises PC communes, lecture et éditeur

Base validée `07caa80` sur `developpement`, synchronisée avec GitHub.
Travaux sur `fonctionnalite/c6-4a`, avec la collaboration de ChatGPT
(OpenAI) et Codex.

| Étape | Objet | État |
|---|---|---|
| C6.4a-1 | Glissières et accessibilité de l’éditeur hebdomadaire | Clôturée après validation humaine |
| C6.4a-2 | Rendu PC commun et repères | Autorisée |
| C6.4a-3 | Libellés et intégration de l’éditeur | Planifiée |

## C6.4a-1 · Glissières et accessibilité

Le rapport C6.3a établit que le rendu désactive les deux glissières
pendant la projection. Le navigateur retire alors leur focus.
Le correctif doit distinguer cette attente des cas de lecture seule
et conserver la précision des bornes et des occurrences. Le décalage
d’annonce entre les champs exacts et les glissières au quart d’heure
est suivi sous C52C-O02.
[Rapport C6.3a](LIVRAISON_MISSION_05_C6_3A.md#c63a-o01--glissières-de-léditeur-hebdomadaire)

### Correctif

L’attente de projection conserve le focus des glissières et des
sélecteurs d’occurrence éditables. Leur état temporaire
`aria-disabled` est accompagné d’un verrou au clavier et au pointeur.
Les gestionnaires gardent le contrôle d’éditabilité et rétablissent
la valeur affichée si le navigateur émet un événement pendant
l’attente. Tab et Maj+Tab restent disponibles. Les bornes en lecture
seule conservent leur désactivation native. Le brouillon continue de
traiter une seule projection à la fois et d’ignorer les réponses
arrivées après annulation.

Pour C52C-O02, l’annonce distingue la position au quart d’heure et
l’heure exacte quand elles diffèrent. Par exemple, « Curseur 11:15 ·
Borne de début 11:17 ». Pour une heure répétée, elle précise l’occurrence
de la borne. Les contrôles sont reliés au message d’état et aux erreurs
de saisie. La piste reprend la bordure de contrôle et le contour de
focus de C6.3a. En contraste forcé, elle utilise les couleurs système.

Fichiers concernés : `editeur_hebdomadaire.mjs`,
`editeur_hebdomadaire.css`, `_editeur_hebdomadaire.html` et
`editeur_hebdomadaire.test.mjs`.

### Vérifications ciblées

| Vérification | Résultat |
|---|---|
| Chromium, référence `07caa80` | Défaut reproduit sur Début et Fin. Pendant la réponse retardée, chaque glissière devient désactivée et perd le focus. La valeur native de 11:15 est la seule annoncée pour une borne à 11:17. |
| Chromium, correction | Focus conservé sur Début et Fin pendant la projection. Appuis répétés, Fin et clic neutralisés. Tab quitte la glissière et la réponse ne reprend pas le focus. Une seule requête est envoyée pour chaque ajustement accepté. Saisie et focus conservés après erreur réseau et refus. Réponse tardive ignorée après abandon de la saisie. |
| Chromium, bornes et contraste | Début d’un créneau entamé désactivé nativement, fin à 24:00 acceptée. Passage de la première à la seconde occurrence de 02:17 sans perte de précision ni du focus du sélecteur. Les événements reçus pendant l’attente ne modifient ni la borne ni son occurrence. Contour de focus contrôlé en contraste forcé émulé. |
| Firefox sans interface, correction | Les deux glissières restent focalisées pendant la réponse retardée et leur valeur reste stable sous les appuis répétés. Le banc déclenche `change` après l’événement clavier natif `input`, car la fenêtre ne possède pas le focus système. La tabulation et la perte de focus native de référence sont établies dans Chromium pour cette campagne. |
| JavaScript | 22 tests réussis, aucun ignoré, dans les fichiers de l’éditeur et de composition. Un nouveau cas couvre l’annonce hors quart d’heure, l’occurrence et 24:00. |
| Django | 4 tests réussis, aucun ignoré. Rendu de l’éditeur et statuts configurés, bornes exactes de l’heure répétée, projection sur les deux occurrences et rejet du saut, protection du passé quand l’horloge avance. Le premier lancement avait repris l’horloge figée du navigateur de recette. Les quatre cas ont été rejoués avec le réglage de test sans cette horloge. |

Les contrôles ont utilisé un serveur et une base SQLite fictive dédiés.
Les suites complètes sont réservées à la clôture du lot.
La restitution effective de l’annonce et du verrou temporaire avec un
lecteur d’écran réel reste **ouverte**. Le contraste forcé sous Windows
réel reste suivi au registre.

### Recette humaine · 2 à 3 minutes

Le responsable valide la recette humaine et clôture C6.4a-1.
La restitution avec un lecteur d’écran réel reste à vérifier.

Utiliser la semaine fictive du 19 au 25 octobre 2026, avec l’horloge
de recette placée le lundi 19 à midi, heure du centre.

1. **Mardi 20, environ 1 min.** Sélectionner le créneau 11:17–14:00.
   Cliquer dans le champ Début, passer à sa glissière par Tab et appuyer
   deux fois sur la flèche droite en laissant chaque ajustement se
   calculer. Le contour reste sur la glissière. Faire de même depuis
   le champ Fin, puis quitter la glissière avec Tab.
2. **Lundi 19, environ 30 s.** Sélectionner le créneau 11:00–15:00.
   Cliquer dans le champ Fin, puis appuyer sur Maj+Tab. Le focus rejoint
   le champ Début en sautant sa glissière désactivée. Fin reste utilisable.
3. **Dimanche 25, environ 30 s.** Sélectionner le créneau qui commence à
   02:17. Passer de la première à la seconde occurrence du début.
   Le champ affiche toujours 02:17 et le sélecteur reste focalisé.
   Abandonner le brouillon pour rétablir les valeurs de départ.
