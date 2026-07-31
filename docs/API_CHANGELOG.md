# Changelog API — Data Guinée

Toutes les modifications breaking de l'API publique sont documentées ici.

## v1.0.0 (Sprint 13)

Première version stable de l'API REST publique.

### Endpoints

| Méthode | Chemin | Description |
|---------|--------|-------------|
| GET | `/api/v1/datasets` | Liste paginée des jeux publiés |
| GET | `/api/v1/datasets/{slug}` | Détail métadonnées (JSON ou `?format=dcat`) |
| GET | `/api/v1/datasets/{slug}/resources` | Liste des ressources |
| GET | `/api/v1/datasets/{slug}/resources/{id}/download` | Téléchargement |
| GET | `/api/v1/organizations` | Liste organisations |
| GET | `/api/v1/organizations/{slug}` | Détail organisation |
| GET | `/api/v1/themes` | Thématiques |

### Authentification

- Lecture publique sans authentification
- Clé API optionnelle : `Authorization: Bearer dg_live_…`
- Quotas : 100 req/min (anonyme), 1000 req/min (clé API)

### Versioning

- Version dans l'URL : `/api/v1/`
- Header optionnel : `Accept-Version: v1`
- Breaking changes → nouvelle version `/api/v2/`

### Formats

- JSON par défaut (`application/json`)
- DCAT JSON-LD : `GET /api/v1/datasets/{slug}?format=dcat`

### Rate limiting

Headers de réponse :
- `X-RateLimit-Limit`
- `X-RateLimit-Remaining`
- `X-RateLimit-Reset`
- HTTP 429 avec `Retry-After` si quota dépassé
