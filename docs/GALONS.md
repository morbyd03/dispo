# Galons des grades

Les ressources SVG sont des dessins originaux simplifiés pour l’affichage
dans diSPo. Elles représentent les distinctions des sapeurs-pompiers
volontaires d’après l’annexe II, section A.1, du document officiel publié
par la DGSCGC. Les dimensions et couleurs sont adaptées à de petites
icônes à l’écran. La DGSCGC décrit aussi les variantes de port et les
détails de fabrication.
[Arrêté modifié et annexes, DGSCGC, planche des galons auto-agrippants, page 22 du PDF](https://www.securite-civile.interieur.gouv.fr/sites/securitecivile/files/medias/documents/2026-07/Arr%C3%AAt%C3%A9%20du%208%20avril%202015%20fixant%20les%20tenues%20uniformes,%20%C3%A9quipements%20et%20attributs%20des%20sapeurs-pompiers%20MODIFIE.pdf#page=22)

| Grade initial | Représentation |
| --- | --- |
| SAP2 | Support carré sombre avec la bordure de la collection, sans distinction intérieure |
| SAP1, CPL, CCH | Une, deux et trois bandes rouges obliques montantes |
| SGT, SCH | Une et trois bandes argentées obliques montantes, avec une bordure rouge |
| ADJ, ADC | Une barrette or ou argent avec une raie rouge |
| LTN, CNE, CDT | Deux, trois et quatre barrettes argentées |
| LCL | Cinq barrettes alternant argent et or |
| COL | Cinq barrettes argentées |

La migration 0025 initialise les premières associations. La migration 0026
associe le carré uni à SAP2 lorsque son champ galon est vide et conserve
les personnalisations. Le formulaire propose la collection locale ou
l’absence de galon. Une valeur historique hors collection peut être
conservée ou remplacée depuis le formulaire.
Son affichage utilise le libellé du grade et l’emplacement visuel réservé.
Un fichier peut être sélectionné pour plusieurs grades.

Le galon est purement visuel. Le libellé du grade reste visible dans
la gestion des agents, les fiches, le profil personnel et la matrice.
Le planning collectif privilégie le nom et les déclarations, pour
limiter la densité de la grille hebdomadaire.

La validation visuelle couvre le catalogue des grades, la gestion des
agents, la matrice des qualifications et le profil. Vérifier la lisibilité
du carré SAP2 et le nombre de bandes des cinq galons de poitrine à petite
taille. Les SVG du projet sont sous AGPL-3.0.

Réalisation avec la collaboration de ChatGPT (OpenAI) et Codex.
