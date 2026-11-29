# Progressive Web App — diSPo

## Stratégie

La PWA constitue la solution mobile principale
et durable de Dispo.

Les applications natives ne seront étudiées
que si une limitation concrète le justifie.

Les fondations PWA font partie du livrable v0.2.0.

## Identité graphique

Le logo diSPo représente un dragon héraldique blanc
dans un bouclier bleu marine sur fond rouge.

Variantes disponibles :

- or : production, variante par défaut ;
- bleu-acier : développement et préproduction ;
- historique : ancien calendrier.

La variable DISPO_LOGO_VARIANT sélectionne la variante.

Un serveur de secours assurant le rôle de production
doit utiliser l'identité visuelle de production.

Le logo personnalisé DISPO_LOGO reste prioritaire
dans l'interface web.

Les icônes PWA utilisent la variante générique sélectionnée.

La couleur ne remplace pas le bandeau de préproduction.

## Composants techniques

- Manifest dynamique : /manifest.webmanifest
- Service Worker : /service-worker.js
- Icône Apple : /apple-touch-icon.png
- Ressources : app/planning/static/planning/pwa/

HTTPS est nécessaire en utilisation distante.
Localhost permet les essais de développement.

## Fonctionnement actuel

Le Service Worker ne crée aucun cache applicatif
de données métier.

Les navigations GET interceptées demandent une
récupération réseau sans recours au cache HTTP.

Cette mesure ne constitue pas une garantie globale
d'effacement de l'historique ou des données
conservées par le navigateur.

Une page générique informe l'utilisateur lorsque
la connexion au serveur est indisponible.

Aucune modification hors connexion n'est mise
en attente ni automatiquement retransmise.

## Notifications

Le livrable v0.2.0 prévoit un centre de notifications
manuelles avec thèmes et destinataires configurables.

Le service sera réutilisable par les futurs modules
et automatismes.

Les notifications Web Push nécessitent le consentement
des utilisateurs.

Un historique interne doit permettre de retrouver
les notifications indépendamment de leur réception push.

Les notifications ne constituent pas un système
de déclenchement opérationnel des secours.

## Consultation hors connexion future

La consultation hors connexion devra prévoir :

- Un périmètre de données autorisé.
- Une séparation stricte entre les comptes.
- Une durée de conservation limitée.
- Un effacement lors de la déconnexion.
- Un avertissement permanent sur les données obsolètes.
- La date de dernière synchronisation.

Une révocation distante ne peut pas être détectée
immédiatement par un appareil hors connexion.

Les interfaces administratives sensibles ne devront
pas être mises en cache pour consultation hors connexion.

Les modifications hors connexion restent hors périmètre.

## Validation du 29 novembre 2026

- Manifest et icônes accessibles.
- Service Worker activé sous Firefox.
- Absence de cache CacheStorage constatée.
- Page hors connexion validée.
- Sept tests PWA réussis.
- Suite globale : 779 tests.
- 766 tests réussis, 13 ignorés.
- Aucun échec ni erreur.
- Aucune migration supplémentaire.

## Validations restantes

- Installation physique sur Android et iOS.
- Fonctionnement derrière HTTPS et Traefik.
- Mise à jour du Service Worker.
- Sécurité de la connexion persistante.
- Notifications Web Push.
