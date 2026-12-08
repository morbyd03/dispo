# diSPo · Galerie 04 sexies B

Galerie de référence pour le socle P2/C2 et les parcours opérationnels.
Les corrections B-R01 à B-R10 complètent les conventions. Tous les
agents, paramètres et créneaux présentés sont fictifs. Conserver la
galerie complète comme référence de conception pour les futures
missions. Les fonctionnalités métier sont réalisées dans diSPo.

## Consultation sur PC

Depuis la racine du dépôt, lance le serveur de fichiers de la galerie.

```bash
python3 -m http.server 18480 --bind 127.0.0.1 --directory docs/design/mission-04-sexies-b
```

Ouvre [la galerie dans Firefox](http://127.0.0.1:18480/). La **Bibliothèque de composants** est accessible dans le menu latéral ou dans la page **Menu** sur mobile. Les **Réglages de la galerie** donnent accès aux trois ensembles d’habilitations simulés, aux thèmes et à la réinitialisation.

## Consultation sur smartphone

Connecte le PC et le smartphone au même réseau local. Lance le serveur
avec l’adresse IPv4 locale du PC.

```bash
read -r -p 'Adresse IPv4 locale du PC : ' adresse_galerie
python3 -m http.server 18480 --bind "${adresse_galerie:?Saisir une adresse IPv4 locale}" --directory docs/design/mission-04-sexies-b
```

Ouvre `http://ADRESSE_IPV4_DU_PC:18480/` dans Firefox mobile en
remplaçant le nom d’hôte par cette adresse. Si le réseau local filtre
ce port, le mode responsive de Firefox sur PC reste utilisable avec
la première commande. Arrête le serveur au terme de la consultation
avec Ctrl+C.

## Code et ressources

| Fichier | Responsabilité |
| --- | --- |
| `index.html`, `galerie.css`, `galerie.mjs` | Page d’entrée, styles, navigation et règles de démonstration |
| `interface.mjs`, `donnees.mjs`, `filtres.mjs` | Primitives, données fictives, recherche, filtres et tris |
| `calendriers.mjs`, `declaration.mjs`, `plages.mjs`, `collectif.mjs` | Calendriers, formulaire commun, roues, opérations sur plages et aperçus collectifs |
| `matrices.mjs`, `pages.mjs`, `bibliotheque.mjs` | Matrices, pages de référence et bibliothèque |
| `ressources/embleme.svg` | Emblème fictif créé pour la galerie |
| `ressources/Inter.ttf` | Inter variable, version distribuée par Google Fonts, sous SIL Open Font License 1.1 |
| `ressources/lucide.svg` | Sélection des SVG de lucide-static 0.468.0 regroupés en symboles, sous licence ISC et notices MIT pour les icônes dérivées de Feather |
| `verification/` | Assertions sur les plages et vérification automatisée avec Firefox |
| `captures/` | Dix captures des parcours de référence et du correctif |

Le navigateur charge tous les fichiers depuis le dossier de la galerie. Les licences tierces accompagnent les ressources. [Inter et licence OFL](ressources/Inter-OFL.txt) · [Lucide et licences](ressources/Lucide-LICENSE.txt)

## Documentation

[Conventions ergonomiques](CONVENTIONS.md) · [Références des missions 05, 06, 08 et 09](REFERENCES_OPERATIONNELLES.md) · [Rapport et état de reprise](RAPPORT.md) · [Recette humaine](RECETTE.md)

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
