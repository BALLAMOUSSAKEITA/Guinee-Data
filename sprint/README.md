# Plan de Sprints — Data Guinée

Plateforme des Données Publiques de la République de Guinée.

## Stack technique retenue

| Couche | Technologie |
|--------|-------------|
| Front-end | **Next.js** (App Router, React, TypeScript) |
| Back-end | **FastAPI** (Python 3.11+) |
| Base de données | **PostgreSQL 16** + **PostGIS** |
| Recherche | PostgreSQL full-text (MVP) → Elasticsearch (Phase 3) |
| Authentification | JWT + OAuth 2.0 (SSO préparé) |
| Stockage fichiers | S3-compatible (MinIO en dev) |
| CI/CD | GitHub Actions |
| Design system | Ventriloc (monochrome + Ember Orange `#FF682C`) |

## Vue d'ensemble

| Phase | Sprints | Durée | Objectif |
|-------|---------|-------|----------|
| **Phase 0 — Fondations** | Sprint 0 | 2 semaines | Infrastructure, design system, monorepo |
| **Phase 1 — MVP** | Sprints 1 à 8 | 16 semaines (~4 mois) | Catalogue, recherche, téléchargement, back-office |
| **Phase 2 — Communauté** | Sprints 9 à 12 | 8 semaines (~2 mois) | Réutilisations, discussions, modération |
| **Phase 3 — API & Interop** | Sprints 13 à 16 | 8 semaines (~2 mois) | API publique, SDK, intégrations |
| **Phase 4 — Maturité** | Sprints 17+ | Continu | Géolocalisation, analytics avancés, webhooks |

**Durée totale estimée (Phases 0–3) : ~9 mois** (aligné avec le cahier des charges : MVP 3 mois + Communauté 2 mois + API 2 mois, avec marge pour les fondations).

## Liste des sprints

| Sprint | Fichier | Titre | Priorité cahier des charges |
|--------|---------|-------|----------------------------|
| 0 | [sprint-00-fondations.md](./sprint-00-fondations.md) | Fondations & Infrastructure | — |
| 1 | [sprint-01-auth-utilisateurs.md](./sprint-01-auth-utilisateurs.md) | Authentification & Gestion des utilisateurs | P0 |
| 2 | [sprint-02-organisations.md](./sprint-02-organisations.md) | Gestion des organisations | P0 |
| 3 | [sprint-03-publication-donnees-partie1.md](./sprint-03-publication-donnees-partie1.md) | Publication de données — Métadonnées & ressources | P0 |
| 4 | [sprint-04-publication-donnees-partie2.md](./sprint-04-publication-donnees-partie2.md) | Publication — Versions & workflow | P1 |
| 5 | [sprint-05-catalogue-recherche.md](./sprint-05-catalogue-recherche.md) | Catalogue public & recherche | P0 |
| 6 | [sprint-06-fiche-jeu-donnees.md](./sprint-06-fiche-jeu-donnees.md) | Fiche jeu de données & téléchargement | P0 |
| 7 | [sprint-07-backoffice-validation.md](./sprint-07-backoffice-validation.md) | Back-office producteur & validation | P1 |
| 8 | [sprint-08-statistiques-tableau-de-bord.md](./sprint-08-statistiques-tableau-de-bord.md) | Statistiques & tableaux de bord | P0/P1 |
| 9 | [sprint-09-reutilisations.md](./sprint-09-reutilisations.md) | Réutilisations & galerie | P1 |
| 10 | [sprint-10-discussions-signalements.md](./sprint-10-discussions-signalements.md) | Discussions, commentaires & signalements | P1/P2 |
| 11 | [sprint-11-moderation-administration.md](./sprint-11-moderation-administration.md) | Modération & administration | P1 |
| 12 | [sprint-12-notifications-abonnements.md](./sprint-12-notifications-abonnements.md) | Notifications & abonnements | P2 |
| 13 | [sprint-13-api-rest-publique.md](./sprint-13-api-rest-publique.md) | API REST publique | P0 |
| 14 | [sprint-14-documentation-export.md](./sprint-14-documentation-export.md) | Documentation API & export métadonnées | P0 |
| 15 | [sprint-15-sdk-python.md](./sprint-15-sdk-python.md) | Client SDK Python | P2 |
| 16 | [sprint-16-api-donnees-webhooks.md](./sprint-16-api-donnees-webhooks.md) | API de données & webhooks | P2/P3 |
| 17 | [sprint-17-geolocalisation-analytics.md](./sprint-17-geolocalisation-analytics.md) | Géolocalisation & analytics avancés | P2 |
| 18 | [sprint-18-maturite-continue.md](./sprint-18-maturite-continue.md) | Maturité & amélioration continue | Continu |

## Conventions

- **Durée d'un sprint** : 2 semaines (10 jours ouvrés)
- **Priorités** : P0 (bloquant MVP), P1 (important), P2 (souhaitable), P3 (future)
- **Definition of Done (DoD)** commune à tous les sprints :
  - Code revu et mergé sur la branche principale
  - Tests unitaires et d'intégration passants
  - Documentation API mise à jour (si applicable)
  - Accessible en HTTPS en environnement de staging
  - Conforme au design system Ventriloc
  - Pas de régression sur les fonctionnalités existantes

## KPIs cibles (1 an)

| Indicateur | Cible |
|------------|-------|
| Jeux de données publiés | 200+ |
| Organisations actives | 30+ |
| Téléchargements mensuels | 5 000+ |
| Réutilisations référencées | 50+ |
| Visiteurs uniques mensuels | 20 000+ |
| Disponibilité (uptime) | 99,9 % |
| Satisfaction utilisateurs | 85 %+ |

## Glossaire

| Terme | Définition |
|-------|------------|
| **Jeu de données** | Ensemble structuré de données (dataset) |
| **Ressource** | Fichier ou URL contenant les données d'un jeu |
| **Producteur** | Organisation qui publie des données |
| **Réutilisation** | Application, visualisation ou service créé à partir de données ouvertes |
| **Licence Ouverte** | Licence autorisant la libre réutilisation sous mention de la source |
