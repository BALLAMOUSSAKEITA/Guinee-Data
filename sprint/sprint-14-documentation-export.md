# Sprint 14 — Documentation API & export métadonnées

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 3 — API & Interopérabilité |
| **Priorité cahier des charges** | P0 |
| **Dépendances** | Sprint 13 (API REST) |

## Objectif du sprint

Produire une documentation développeur complète, un portail API interactif et les exports de métadonnées aux formats ouverts (JSON, CSV, XML).

## User Stories

### US-14.1 — Portail développeur
**En tant qu'** développeur,  
**Je veux** une documentation claire de l'API,  
**Afin de** démarrer rapidement mon intégration.

**Tâches :**
- Page Next.js : `/developers` ou `/api-docs`
- Sections : Introduction, Authentification, Endpoints, Exemples, Limites, Changelog
- Exemples curl, Python, JavaScript pour chaque endpoint majeur
- Lien vers Swagger UI : `/docs` (FastAPI)
- Lien vers ReDoc : `/redoc`

### US-14.2 — Export métadonnées catalogue
**En tant qu'** data scientist,  
**Je veux** exporter l'ensemble des métadonnées,  
**Afin de** analyser le catalogue offline.

**Tâches :**
- Endpoints :
  - `GET /api/v1/export/datasets.json`
  - `GET /api/v1/export/datasets.csv`
  - `GET /api/v1/export/datasets.xml`
- Export complet (tous jeux publiés) ou filtré (theme, org)
- Job async pour exports > 1000 jeux (lien téléchargement email)
- Cache export quotidien (optionnel)

### US-14.3 — OpenAPI spec publique
**En tant qu'** développeur,  
**Je veux** télécharger la spec OpenAPI,  
**Afin de** générer un client dans mon langage.

**Tâches :**
- `GET /api/v1/openapi.json`
- Validation spec OpenAPI 3.1
- Génération client TypeScript pour le front (optionnel)

### US-14.4 — Guide de démarrage rapide
**En tant qu'** nouveau développeur,  
**Je veux** un quickstart en 5 minutes,  
**Afin de** faire ma première requête API.

**Tâches :**
- Tutorial : « Récupérer la liste des jeux de données en Python »
- Tutorial : « Télécharger un fichier CSV »
- Sandbox API (environnement staging avec données fictives)

### US-14.5 — Métriques d'usage API
**En tant qu'** administrateur,  
**Je veux** voir l'usage de l'API,  
**Afin de** dimensionner l'infrastructure.

**Tâches :**
- Logging requêtes API : endpoint, status, latency, api_key_id
- Dashboard admin : `/admin/api-usage`
- Top endpoints, erreurs 4xx/5xx, latence p95

## Critères d'acceptation

- [ ] Le portail `/developers` est accessible publiquement
- [ ] Chaque endpoint documenté a un exemple curl fonctionnel
- [ ] L'export JSON contient tous les champs métadonnées des jeux publiés
- [ ] L'export CSV est importable dans Excel/LibreOffice
- [ ] L'export XML est well-formed et validable
- [ ] La spec OpenAPI est téléchargeable et valide
- [ ] Le quickstart permet une première requête en < 5 min
- [ ] Le dashboard admin affiche les stats API des 7 derniers jours
- [ ] Tests : exports formats, validation OpenAPI

## Livrables

- Portail développeur (pages Next.js)
- Exports JSON, CSV, XML
- Spec OpenAPI publique
- Guides quickstart
- Dashboard usage API admin

## Formats export CSV (colonnes minimales)

| Colonne | Description |
|---------|-------------|
| id | Identifiant unique |
| slug | URL slug |
| title | Titre |
| description | Description |
| organization | Nom organisation |
| themes | Thématiques (séparateur ;) |
| license | Licence |
| formats | Formats ressources |
| updated_at | Dernière MAJ |
| url | URL fiche web |
| api_url | URL API détail |
