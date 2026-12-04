# Lumina Smart Home (PFA)

Lumina est une plateforme de maison connectée basée sur une architecture microservices.
Elle permet de gérer des équipements, d'automatiser des règles, de les contrôler à la voix et d'obtenir des recommandations grâce à l'intelligence artificielle.

## Architecture

Chaque service est développé dans sa **propre branche** :

| Branche/Dossier                     | Rôle |
| `symfony`/`pfa_symfony3`            | API principale : utilisateurs et authentification.
| `dotnet` | `pfa__.net`              | Équipements, règles d'automatisation, commande vocale. 
| `springBoot`/`pfa__springBoot`      | Gestion des paiements et consultation de leur historique par l'administrateur.
| `angular` | `pfa_Angular3`          | Interface web.
| `ai-microservice`/`ai-microservice` | Microservice d'IA en Python pour proposer des recommandations aux utilisateurs "allumer ou éteindre un équipement". 
| `main`/`docker-compose.yml`         | Configuration pour lancer l'ensemble.

Les services communiquent entre eux via des API REST.

## Fonctionnalités principales

- Authentification sécurisée par JWT: pour protéger l'accès aux API.
- Gestion des équipements de la maison.
- Règles d'automatisation (tâches planifiées selon des conditions).
- Reconnaissance vocale avec le modèle Vosk.
- Intelligence artificielle: un microservice Python utilise un modèle de machine learning (Random Forest) pour proposer des recommandations à partir des données de la maison et des retours utilisateurs.
- Gestion des paiements et suivi de l'historique côté administrateur.

## Technologies

- Frontend : Angular
- Backend : Symfony (PHP), ASP.NET Core (C#), Spring Boot (Java)
- IA : Python (API REST, scikit-learn, RandomForest)
- Authentification : JWT
- Déploiement : Docker / Docker Compose

