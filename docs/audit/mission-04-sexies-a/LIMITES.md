# Couverture et limites

L’unité de l’inventaire est un écran, une variante significative, un panneau, un fragment, une action ou une ressource exposée dans un parcours. La colonne **Limites et méthode** donne le périmètre réellement observé par identifiant. Le statut **Audité** valide la configuration de référence de la fiche. Le statut **Partiel** laisse une branche particulière à vérifier. [Inventaire par interface](interfaces.tsv) · [Définition des configurations et contrôles](RAPPORT.md)

## Entrées sans PNG autonome

| Entrée | Preuve et raison |
| --- | --- |
| CON-06 | Déconnexion réelle vérifiée par le retour à `/connexion/`. La page de destination figure dans CON-01. |
| CON-09 | Message de récupération reçu par console et lien ouvert. Code d’adresse lu dans le répertoire fictif prévu par diSPo et utilisé par le navigateur. Les messages texte et un client de messagerie ne constituent pas une page diSPo. |
| PRF-16 et AGN-16 | Réponses JPEG contrôlées dans Firefox, et photos rendues dans PRF-01 et AGN-04 ou AGN-05. |
| DIS-11 | Réponse JSON contrôlée en session opérationnelle. Aucun gabarit d’écran autonome. |
| HAB-14 | L’entrée fonctionnelle rend la matrice de gestion déjà représentée par HAB-03. |
| CSV-05 | Les deux modes d’export renvoient un téléchargement CSV. Les écrans de choix figurent sous CSV-04. |
| ERR-07 | Le GET sur la déconnexion renvoie 405 et un en-tête `Allow: POST, OPTIONS`. Le corps est vide. |
| DJA-17 | JavaScript de traduction reçu, et accès sans cible au service d’autocomplétion refusé. Ce dernier contrôle ne constitue pas un essai d’autocomplétion autorisée. |

Les entrées Django DJA-25 et DJA-33 affichent le journal diSPo après redirection. Les images identiques sont partagées entre fiches. Le lien technique `/admin/r/<content_type_id>/<object_id>/` et les historiques propres à chaque modèle n’ont pas été exercés de manière autonome. La confirmation de suppression d’un groupe ordinaire et le refus pour un groupe géré ont été capturés. Les accès interdits par les modèles en lecture seule ont été identifiés dans `admin.py`. Les fichiers JSON, téléchargements et redirections sont contrôlés par leur réponse HTTP.

## États partiels

- Les droits ont été éprouvés avec un agent ordinaire, un administrateur diSPo, un superutilisateur technique, un compte de lecture opérationnelle, un délégataire de qualifications, une assistance aux comptes, un lecteur indépendant du journal et des comptes peu renseignés ou soumis au changement de mot de passe. Les droits exacts et l’accès à une cible protégée restent vérifiés côté serveur. Les combinaisons possibles d’habilitations et de profils ne sont pas toutes représentées.
- Les états visible, actif et désactivé ont été observés. L’archivage concerne les référentiels et profils d’habilitation. Les sources ne prévoient pas de statut d’agent « archivé » distinct du compte désactivé.
- Le jeu de départ couvre notamment les dossiers simples et groupés, les conflits de situation, les réservations, l’acceptation, le refus, l’acceptation partielle et l’annulation. Le refus d’une seconde confirmation et une annulation effective ont été reproduits dans Firefox. Le journal est peuplé de traces fictives et d’événements produits par la vraie application. Les mécanismes de revalidation inconnue ou expirée, chaque combinaison de retrait de droits et chaque validation de données ne sont pas tous joués. Les limites par interface sont explicites dans l’inventaire.
- Les pages 500 et 503 ont été effectivement servies par les gabarits diSPo de référence après déclenchement dans une configuration locale dédiée. Une réponse de maintenance en texte brut existe pour certains accès aux référentiels. Ni contention SQLite ni perte réseau au milieu d’une écriture n’ont été provoquées pour en capturer les variantes. Le corps d’erreur technique du navigateur reste hors de l’habillage diSPo.
- Le planning et les disponibilités sont observés dans la version existante, avec jours alimentés ou vides et horaires qui traversent minuit. Les règles historiques éventuelles, la couverture et la refonte métier n’ont pas fait l’objet d’une recette opérationnelle.
- L’annulation administrative d’une décision, la future PWA et les notifications push sont en dehors des parcours disponibles pour sexies A. Les enseignements graphiques les concernant sont des pistes de préparation.
- Les écrans sont rendus sous Firefox 161.0 sur AsthePC avec géométrie CSS imposée et densité de pixels 1. Le clavier virtuel, le zoom système, la navigation avec lecteur d’écran, les autres moteurs, la taille du texte augmentée et le smartphone physique sont des validations distinctes. L’examen d’accessibilité cherche des problèmes de repérage, de clavier et de contraste. Il ne constitue pas une certification.
- Les rapports de contraste sont des exemples calculés sur la couleur effective et le fond de l’élément. Les cases textuelles de la grille reflètent des mesures DOM, des preuves de parcours et les observations éditoriales. Un contrôle automatique de libellé demandé à la grille est un point à vérifier, car certains contrôles sont nommés par contexte ou widget natif.
- Les PNG de page entière sont choisis quand le contenu déborde nettement de la zone visible et reste dans la limite de taille du protocole. Les doubles défilements ont été observés dans les fenêtres de test et illustrés par captures de défilement. Les images identiques dans des variantes légitimes référencent un fichier unique.
- Le contrôle d’intégrité de la recette compare le dépôt, l’index, le conteneur, les images et les métadonnées du volume avant et après. Le cahier des charges exclut toute ouverture du volume actif. Son contenu SQLite et ses médias n’ont donc fait l’objet d’aucune lecture technique ou empreinte dans cet audit.

Travaux réalisés avec la collaboration de ChatGPT (OpenAI) et Codex.
