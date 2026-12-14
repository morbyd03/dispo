# diSPo · Galerie comparative C6

Le lot C6.2-A prépare la navigation et les mécanismes de comparaison pour
six espaces. C6.2-B ajoute la comparaison des frises hebdomadaires dans
l'espace 01. Les autres espaces utilisent l'échantillon commun. B08 est
la référence graphique prioritaire. Le responsable retient la proposition
C6 pour les frises PC avec les arbitrages G1 à G5 et G11 consignés au
registre. Il a validé la contre-recette finale C6.2-B et clôturé O01 et
O02. C6.2-C ajoute dans l'espace 02 la comparaison des commandes et de
la navigation PC. Le responsable a validé sa recette et arbitré G6,
G8, G10 et G15, désormais valeurs de référence de la proposition C6.
C6.2-D ajoute dans l'espace 03 la comparaison des calendriers mobiles et
le sélecteur intégré Date / Heure / Minute. Le responsable a validé sa
recette et arbitré G7, G16 et G17, désormais valeurs de référence.
C6.2-E ajoute dans l'espace 04 la comparaison des composants
administratifs ; le responsable a validé sa recette et arbitré G9, G11
adapté et G12.
C6.2-F ajoute dans l'espace 05 les cinq matrices comparées, leurs
réglages et leurs jeux de charge. Le responsable retient la proposition
C6 ; C6.2-F est clôturé.
C6.2-G ajoute dans l'espace 06 la comparaison des identités de diSPo et
du centre (emblème B08, favicon, icônes PWA). Le responsable retient G13 b
et G14 b, qui deviennent les valeurs de référence ; C6.2-G et l'ensemble
de C6.2 sont clôturés. La [synthèse des décisions C6.2](SYNTHESE_C6_2.md)
prépare l'intégration applicative.
[Registre des arbitrages](../../audits/mission-05-c6/ARBITRAGES.md) ·
[Comparaison des matrices C6.2-F](MATRICES.md) ·
[Inventaire des matrices](INVENTAIRE_MATRICES.md) ·
[Comparaison des frises PC et recette humaine](FRISES_PC.md) ·
[Commandes et navigation PC](COMMANDES_NAVIGATION.md) ·
[Calendriers mobiles](CALENDRIERS_MOBILES.md) ·
[Composants administratifs](COMPOSANTS_ADMINISTRATIFS.md) ·
[Identité visuelle](IDENTITE_VISUELLE.md) ·
[Synthèse C6.2 pour l'intégration](SYNTHESE_C6_2.md)

## Ouvrir la galerie

Depuis la racine du dépôt, lancer le serveur de fichiers avec Python 3.

```bash
python3 docs/design/mission-05-c6/servir.py
```

Ouvrir [la galerie locale](http://127.0.0.1:18481/docs/design/mission-05-c6/)
dans Firefox ou un autre navigateur récent. Utiliser `--port 18482` si le
port par défaut est occupé et suivre l'adresse affichée dans le terminal.
Arrêter le serveur avec Ctrl+C.

Le serveur écoute sur la boucle locale et sert le dossier C6, les
ressources de B08, le registre d'expertise et les fichiers statiques de
diSPo. La galerie fonctionne avec un dépôt local, JavaScript natif et des
données fictives, sans Django, base de données ni CDN. Le mode adaptatif
du navigateur permet la revue sur petit format depuis ce même serveur.

## Organisation et comparaison

La navigation ouvre six espaces avec un lien direct pour chacun.

1. Frises et calendriers PC.
2. Commandes et navigation.
3. Calendriers mobiles.
4. Composants administratifs.
5. [Matrices](index.html#matrices) · les cinq matrices actuelles et la proposition C6, avec mesures et catalogues de charge.
6. [Identité visuelle](index.html#identite) · emblème, logo du centre, connexion, favicon, icônes PWA et écran d'accueil.

- **Dimensions.** « Largeur disponible » offre un aperçu fluide. Un
  format de référence donne à chaque iframe sa largeur et sa hauteur
  en pixels CSS. Le cadre garde ses dimensions lorsque la galerie est
  plus étroite et se parcourt horizontalement. À 100 % de zoom, on
  peut comparer la lisibilité et les ruptures de mise en page à taille
  réelle. Les formats du registre sont disponibles, dont 1 280 × 800
  et 1 280 × 600. Régler le DPR à 1 en mode adaptatif pour reproduire
  les essais signalés. Les iframes héritent de la densité de pixels du
  navigateur.
- **Comparaison.** Choisir deux rendus parmi B08, l'application actuelle
  et la variante de démonstration. Le mode automatique les place côte à
  côte quand les deux cadres tiennent. Il bascule entre A et B quand
  l'espace manque. Le mode manuel permet la bascule à toute largeur.
  Les deux thèmes sont appliqués au comparateur et transmis aux rendus.
- **Choix.** Le navigateur mémorise le thème, les dimensions, le mode et
  la préférence provisoire de chaque espace. La synthèse Markdown
  indique les références, les choix et leur contexte de revue. Les
  décisions validées sont consignées par le pilotage dans le registre.
  « Réinitialiser la galerie » rétablit les préférences et efface les
  choix de la galerie. La mémorisation est propre au navigateur et à
  l'adresse locale utilisée. En l'absence de stockage, la synthèse
  reste téléchargeable pendant la session.

## Fidélité des rendus

Le cadre B08 charge directement `galerie.css` de B08 avec son Inter local
et ses classes. Le cadre Application actuelle charge directement
`theme.css` de diSPo avec ses classes de surface et de commande. Les
documents distincts isolent la cascade de chaque rendu et font évaluer
les requêtes média à la largeur du cadre. La variante de démonstration
ajoute un seul ajustement d'espacement à l'échantillon. La marque de la
galerie est textuelle. L'emblème B08 et ses déclinaisons sont étudiés
dans l'espace 06 (G13 b et G14 b validés).
[Source B08](../mission-04-sexies-b/galerie.css) ·
[Source diSPo](../../../app/planning/static/planning/css/theme.css)

Pour une comparaison détaillée, partir du gabarit et de l'ordre des
feuilles du parcours réel, conserver ses classes et ses états utiles et
remplacer ses données par des exemples fictifs. Inclure les feuilles
spécialisées et les polices ou icônes locales nécessaires. Pour B08,
reprendre les classes et la structure de sa référence. Ajouter les
différences proposées dans une feuille propre à la variante, après les
feuilles de référence. Noter le commit de référence et les éventuels
écarts de reconstitution dans la fiche de la comparaison. L'échantillon
actuel vérifie le chargement des styles et l'isolation des cadres.

## Ajouter une comparaison

1. Préparer les pages HTML autonomes de la comparaison dans ce dossier,
   avec les mêmes données fictives pour tous les rendus. Les pages
   lisent `theme=light` ou `theme=dark` dans leur URL et le traduisent
   selon leur feuille de référence.
2. Dans `catalogue.mjs`, ajouter à l'espace l'entrée `comparaison` avec
   un identifiant stable, un titre, une description et au moins deux
   entrées `variantes`. Un comparatif réglable ajoute un descripteur
   `reglages` (scénarios, arbitrages, valeurs, message), comme les
   espaces 01 et 02. Chaque variante comporte `id`, `titre`, `statut`
   et `page`. L'ordre des entrées définit les rendus A et B par défaut.
   Les choix sont mémorisés avec les identifiants de l'espace et du
   comparatif. Un espace sans entrée `comparaison` utilise l'échantillon
   commun.
3. Rattacher les références du registre au champ `references`. Pour les
   futurs arbitrages propres aux matrices, ajouter leurs références
   sans renuméroter G1 à G17. Reporter les décisions dans le registre
   après validation du pilotage.
4. Vérifier les rendus côte à côte et par bascule, les deux thèmes et
   les dimensions pertinentes, avec un parcours au clavier et sur
   petit format. À taille fixe, vérifier le cadre de défilement et
   la taille effective du document embarqué.

| Fichier | Responsabilité |
|---|---|
| `index.html`, `galerie.css` | Structure et interface responsive du comparateur |
| `catalogue.mjs` | Espaces, références, dimensions et catalogue des rendus |
| `galerie.mjs` | Navigation, cadres, préférences locales et synthèse |
| `echantillon.html`, `echantillon.mjs` | Échantillon commun et feuilles d'origine chargées par variante |
| `frises.html`, `frises.mjs`, `frises.css` | Reproductions statiques des frises PC, interactions d'essai et règles de la proposition |
| `frises-donnees.mjs`, `frises-reglages.mjs` | Scénarios fictifs, projection civile et valeurs des arbitrages de l'espace 01 |
| `commandes.mjs`, `commandes.css`, `commandes-reglages.mjs` | Habillage complet de l'espace 02 (`frises.html?espace=commandes`), repli isolé du menu, mesures, scénarios et réglages G6, G10 et G15 |
| `servir.py` | Serveur statique local des ressources de la galerie, avec revalidation systématique (`Cache-Control: no-cache`) |
| `INVENTAIRE_MATRICES.md` | Inventaire et analyse de C6-O01 et C6-O02 |
| `matrices.html`, `matrices.mjs`, `matrices.css` | Espace 05, interactions, préférences, modes de travail et mesures |
| `matrices-rendus.mjs`, `matrices-dialogues.mjs` | Gabarits statiques des deux rendus et dialogues simulés |
| `matrices-donnees.mjs`, `matrices-reglages.mjs` | Jeux fictifs évolutifs de référence et de charge, réglages et préférences |
| `identite.html`, `identite.mjs`, `identite.css`, `identite-reglages.mjs` | Espace 06 : marque, connexion, planche des icônes et écran d'accueil des trois rendus, configuration fictive de l'instance, réglages G13 et G14 |
| `b08-apercu.mjs` | Ouverture de la galerie B08 originale depuis un cadre (espaces 03, 04 et 06) et rétablissement de ses préférences locales par le comparateur |
| `identite/` | Emblèmes adaptés (16 px, 24 à 32 px), icône masquable, badge monochrome et logos de centre fictifs (`IDENTITE_VISUELLE.md`) |
| `MATRICES.md`, `matrices.test.mjs`, `verifier-matrices.mjs` | Rapport, arbitrages, recette et banc de mesures Firefox (`--corrections`, `--mesures`) |

## Vérifications C6.2-A

### Validation humaine

Le responsable et le pilotage ont validé le socle C6.2-A. Les captures
examinées en thème clair et sombre sont conformes. La recette humaine
complète des mécanismes avait été reportée à C6.2-B. La validation finale
de la comparaison des frises PC est consignée dans le rapport dédié.
[Validation humaine finale C6.2-B](FRISES_PC.md#validation-humaine-finale)

### Recette automatisée

La recette locale automatisée dans Firefox a vérifié la navigation entre
les six espaces, les trois rendus, les deux thèmes, la taille effective
des cadres, les deux modes de comparaison, la persistance et l'isolation
des choix par espace, la synthèse Markdown et la réinitialisation.
Aux formats 320 × 740, 390 × 844, 1 024 × 768, 1 280 × 720 et 1 366 × 768,
la galerie n'a pas présenté de débordement horizontal global. La recette
n'a relevé aucune erreur JavaScript ni requête externe de la galerie.
Le fragment fictif de matrice a confirmé les plafonds CSS documentés
dans l'inventaire. La recette des cinq écrans métier reste à réaliser
sur les futures maquettes et lors de C6.3b.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI), de Codex et
de Claude Code.
