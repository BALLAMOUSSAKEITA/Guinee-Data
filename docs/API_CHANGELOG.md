# Changelog API — Data Guinée

Toutes les modifications breaking de l'API publique sont documentées ici.

## v1.4.0 (Sprint 18 — Maturité continue)

### Ajouts

- **Cache Redis** : stats catalogue, facets et stats globales (TTL 5 min, invalidation à la publication)
- **Score qualité** : `quality_score` (0-100) et badge « Données de qualité » (≥ 80) sur les jeux
- **Validation upload** : CSV (en-têtes + lignes) et JSON valide à l'upload
- **Rapport obsolescence** : `GET /producteur/stale-datasets` — jeux non MAJ depuis > 1 an
- **Actualités** : `GET /news`, `GET /news/{slug}` — blog et success stories
- **Admin actualités** : CRUD `/admin/news`
- **Observabilité** : `GET /metrics` (format Prometheus), health enrichi avec statut Redis
- **Sous-portails** frontend : `/sante`, `/education`, `/economie`

### Notes

- Sprint 18 = cadre d'amélioration continue (Phase 4)
- Prochains cycles : i18n, SSO, SDK JS, Elasticsearch si > 10k jeux

---

## v1.3.0 (Sprint 17)

### Ajouts

- `GET /catalog/datasets?bbox=lon_min,lat_min,lon_max,lat_max` — filtre spatial PostGIS
- `GET /catalog/geo-datasets` — marqueurs cartographiques des jeux géolocalisés
- `GET /geo/regions` — contours administratifs Guinée (GeoJSON)
- Extraction automatique bbox à l'upload GeoJSON
- `POST /reuses/{slug}/like` — liker / unliker une réutilisation (auth)
- Tri galerie réutilisations : `sort=popular|recent`
- Champ `scheduled_publish_at` sur les jeux — publication automatique planifiée
- Historique versions public avec métadonnées auteur
- Dashboard admin `GET /admin/analytics/advanced` — entonnoir, top recherches, heatmap

### Notes

- Analytics : IP hashée (SHA-256), pas de PII
- Bbox jeu exposée dans `DatasetResponse.bbox`

---

## v1.2.0 (Sprint 16)

### Ajouts

- `GET /api/v1/datasets/{slug}/data` — données JSON paginées avec filtres colonne=valeur
- Jeux catalogue API : `catalogue-organisations`, `catalogue-thematiques`, `catalogue-datasets`
- Type ressource `api` pour proxy URL externe
- CRUD `/api/v1/webhooks` avec signature HMAC-SHA256 (`X-DataGuinee-Signature`)
- Événements : `dataset.published`, `dataset.updated`, `resource.updated`
- UI `/mon-compte/webhooks` et doc `/developers/webhooks`

---

## v1.1.0 (Sprint 14)

### Ajouts

- Exports catalogue : `/api/v1/export/datasets.json`, `.csv`, `.xml`
- Export asynchrone pour catalogues > 1000 jeux (`?async=true`)
- Polling statut export : `GET /api/v1/export/jobs/{id}`
- Journalisation usage API et dashboard admin `/admin/api-usage`
- Portail développeur enrichi : `/developers`, `/developers/quickstart`

### Endpoints export

| Méthode | Chemin | Description |
|---------|--------|-------------|
| GET | `/api/v1/export/datasets.json` | Export JSON complet |
| GET | `/api/v1/export/datasets.csv` | Export CSV |
| GET | `/api/v1/export/datasets.xml` | Export XML |
| GET | `/api/v1/export/jobs/{id}` | Statut export async |

---

## v1.0.0 (Sprint 13) — détail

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
