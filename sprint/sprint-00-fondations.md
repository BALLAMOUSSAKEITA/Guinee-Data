# Sprint 0 — Fondations & Infrastructure

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 0 — Fondations |
| **Équipe** | Full-stack (2), DevOps (1), UX/UI (1) |
| **Dépendances** | Aucune |

## Objectif du sprint

Mettre en place l'infrastructure de développement, l'architecture du monorepo, les environnements (dev/staging), le design system Ventriloc et les pipelines CI/CD pour permettre le développement des fonctionnalités métier dès le Sprint 1.

## User Stories

### US-0.1 — Structure du monorepo
**En tant que** développeur,  
**Je veux** un monorepo structuré avec front-end et back-end séparés,  
**Afin de** développer et déployer indépendamment chaque couche.

**Tâches :**
- Initialiser le projet Next.js (App Router, TypeScript, ESLint, Prettier)
- Initialiser le projet FastAPI (structure modulaire : `api/`, `models/`, `services/`, `schemas/`)
- Configurer Docker Compose : PostgreSQL + PostGIS, MinIO, Redis (cache/sessions)
- Fichier `.env.example` documenté pour chaque service
- README racine avec instructions de démarrage

### US-0.2 — Base de données & migrations
**En tant que** développeur,  
**Je veux** un schéma PostgreSQL versionné avec migrations,  
**Afin de** évoluer le modèle de données de manière contrôlée.

**Tâches :**
- Configurer Alembic pour les migrations FastAPI/SQLAlchemy
- Activer l'extension PostGIS
- Créer les tables de base : `users`, `roles`, `organizations` (squelettes)
- Seeds de développement (utilisateur admin, thématiques par défaut)

### US-0.3 — Design system Ventriloc
**En tant que** designer/développeur front-end,  
**Je veux** un design system implémenté dans Next.js,  
**Afin de** garantir la cohérence visuelle sur toute la plateforme.

**Tâches :**
- Configurer Tailwind CSS avec la palette Ventriloc (Graphite, Canvas White, Ash, Steel, Slate, Mist, Ember Orange, Brass)
- Intégrer les polices PolySans/Space Grotesk (titres) et Inter (corps)
- Composants de base : Button, Card (border-radius asymétrique `6px 0 0 0`), Input, Badge, Navigation pilule
- Layout principal : header, footer, navigation responsive
- Storybook ou page `/design-system` pour la documentation visuelle

### US-0.4 — CI/CD & qualité
**En tant que** équipe technique,  
**Je veux** des pipelines automatisés,  
**Afin de** détecter les régressions et déployer en staging.

**Tâches :**
- GitHub Actions : lint, tests, build front + back
- Environnement staging (VPS ou cloud)
- HTTPS/TLS configuré (Let's Encrypt)
- Health check endpoints : `GET /health` (FastAPI), page Next.js

### US-0.5 — Communication front ↔ back
**En tant que** développeur,  
**Je veux** un client API typé côté Next.js,  
**Afin de** consommer les endpoints FastAPI de manière sûre.

**Tâches :**
- Configuration CORS FastAPI
- Client HTTP (fetch/axios) avec gestion des erreurs
- OpenAPI auto-généré par FastAPI accessible sur `/docs`
- Proxy ou variable `NEXT_PUBLIC_API_URL`

## Critères d'acceptation

- [ ] `docker compose up` démarre PostgreSQL, PostGIS, MinIO, Redis, FastAPI et Next.js sans erreur
- [ ] Les migrations Alembic s'exécutent sur une base vierge
- [ ] Le design system affiche tous les composants de base avec la palette Ventriloc
- [ ] Le pipeline CI passe sur push vers `main` (lint + build + tests)
- [ ] L'environnement staging est accessible en HTTPS
- [ ] La documentation Swagger/OpenAPI est disponible sur `/docs`
- [ ] Un développeur peut cloner le repo et être opérationnel en moins de 30 minutes

## Livrables

- Monorepo fonctionnel (`/frontend`, `/backend`, `/docker`)
- Design system Ventriloc (composants + tokens)
- Docker Compose pour le développement local
- Pipeline CI/CD GitHub Actions
- Environnement staging déployé
- Documentation de démarrage (README)

## Risques & mitigations

| Risque | Mitigation |
|--------|------------|
| Complexité PostGIS en local | Image Docker `postgis/postgis` préconfigurée |
| Polices PolySans non disponibles | Fallback Space Grotesk documenté |
| Délais staging | Utiliser un VPS simple pour le MVP |

## Notes techniques

```
Architecture cible :
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│  Next.js    │────▶│   FastAPI   │────▶│ PostgreSQL   │
│  (front)    │     │   (API)     │     │ + PostGIS    │
└─────────────┘     └──────┬──────┘     └──────────────┘
                           │
                    ┌──────┴──────┐
                    │ MinIO (S3)  │
                    └─────────────┘
```
