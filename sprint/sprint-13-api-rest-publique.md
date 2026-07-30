# Sprint 13 — API REST publique

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 3 — API & Interopérabilité |
| **Priorité cahier des charges** | P0 |
| **Dépendances** | Sprints 5, 6 (catalogue et datasets) |

## Objectif du sprint

Exposer une API REST publique documentée pour l'accès programmatique au catalogue (recherche, métadonnées, téléchargement) — fondation de l'écosystème développeur.

## User Stories

### US-13.1 — Endpoints catalogue
**En tant qu'** développeur,  
**Je veux** interroger le catalogue via API,  
**Afin d'** intégrer les données dans mes applications.

**Tâches :**
- Préfixe API publique : `/api/v1/`
- Endpoints :
  - `GET /api/v1/datasets` — liste paginée (filtres, recherche, tri)
  - `GET /api/v1/datasets/{slug}` — détail métadonnées
  - `GET /api/v1/datasets/{slug}/resources` — liste ressources
  - `GET /api/v1/datasets/{slug}/resources/{id}/download` — téléchargement
  - `GET /api/v1/organizations` — liste organisations
  - `GET /api/v1/organizations/{slug}` — détail organisation
  - `GET /api/v1/themes` — thématiques
- Réponses JSON conformes JSON Schema
- Pagination : `page`, `page_size` (max 100)

### US-13.2 — Authentification API (clés)
**En tant qu'** développeur,  
**Je veux** une clé API pour les quotas élevés,  
**Afin de** accéder de manière identifiée.

**Tâches :**
- Accès public anonyme : rate limit 100 req/min
- Clé API optionnelle : rate limit 1000 req/min
- Modèle `ApiKey` : user_id, key_hash, name, created_at, last_used
- Header : `Authorization: Bearer {api_key}`
- Génération clé dans `/mon-compte/api`

### US-13.3 — Versioning API
**En tant qu'** développeur,  
**Je veux** une API versionnée,  
**Afin de** garantir la stabilité de mes intégrations.

**Tâches :**
- Version dans URL : `/api/v1/`
- Header `Accept-Version: v1` (optionnel)
- Politique : breaking changes = nouvelle version v2
- Documentation des changements (CHANGELOG API)

### US-13.4 — Rate limiting & CORS
**En tant qu'** administrateur,  
**Je veux** protéger l'API contre les abus,  
**Afin de** garantir la disponibilité.

**Tâches :**
- Rate limiting par IP et par clé API (Redis)
- CORS configuré pour domaines autorisés
- Headers : `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`
- HTTP 429 avec `Retry-After`

### US-13.5 — Compatibilité DCAT / schema.org (base)
**En tant qu'** intégrateur international,  
**Je veux** des métadonnées interopérables,  
**Afin de** fédérer avec d'autres portails open data.

**Tâches :**
- Endpoint : `GET /api/v1/datasets/{slug}?format=dcat` (JSON-LD DCAT-AP inspired)
- Champs mappés : title, description, publisher, license, distribution

## Critères d'acceptation

- [ ] `GET /api/v1/datasets` retourne la liste paginée des jeux publiés
- [ ] Les filtres API reflètent ceux du catalogue web (q, theme, organization, format)
- [ ] Le téléchargement via API incrémente le compteur
- [ ] Rate limiting actif : 101e requête/min sans clé → HTTP 429
- [ ] Une clé API valide augmente le quota
- [ ] L'API est accessible sans authentification pour la lecture
- [ ] Temps de réponse médian < 200 ms (catalogue, 1000 jeux)
- [ ] Tests contractuels (schemathesis ou équivalent) passants
- [ ] CORS autorise les requêtes depuis origines configurées

## Livrables

- API REST v1 complète (catalogue)
- Système clés API
- Rate limiting Redis
- Export DCAT JSON-LD (base)
- Tests contractuels API

## Stack

- FastAPI routers séparés `/api/v1/`
- Pydantic schemas de réponse stricts
- OpenAPI 3.1 auto-généré
