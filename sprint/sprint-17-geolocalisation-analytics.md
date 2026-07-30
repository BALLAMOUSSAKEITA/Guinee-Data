# Sprint 17 — Géolocalisation & analytics avancés

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 4 — Maturité |
| **Priorité cahier des charges** | P2 |
| **Dépendances** | Sprint 0 (PostGIS), Sprint 5 (catalogue), Sprint 8 (stats base) |

## Objectif du sprint

Activer la recherche géographique via PostGIS, l'historique des versions côté public, les analytics avancés et le système de notation des réutilisations.

## User Stories

### US-17.1 — Recherche par zone géographique
**En tant qu'** urbaniste ou chercheur,  
**Je veux** trouver des données par zone géographique,  
**Afin d'** analyser une région spécifique de Guinée.

**Tâches :**
- Champ `geography` (PostGIS POLYGON/MULTIPOLYGON) ou `bbox` sur Dataset
- Import contours régions/prefectures Guinée (GeoJSON admin)
- Endpoint : `GET /datasets?bbox=lon_min,lat_min,lon_max,lat_max`
- Carte interactive sur catalogue (Leaflet/MapLibre) avec filtre spatial
- Support ressources GeoJSON avec extraction bbox auto à l'upload

### US-17.2 — Historique des versions (public)
**En tant que** réutilisateur,  
**Je veux** consulter et télécharger d'anciennes versions,  
**Afin de** reproduire des analyses historiques.

**Tâches :**
- Section publique « Historique des versions » sur fiche dataset
- Timeline visuelle des versions par ressource
- Téléchargement version N via API et web
- Métadonnées version : date, auteur, changelog

### US-17.3 — Analytics avancés
**En tant qu'** administrateur,  
**Je veux** des visualisations d'usage détaillées,  
**Afin de** piloter la politique open data.

**Tâches :**
- Tracking événements : search_query, dataset_view, download, api_call
- Table `AnalyticsEvent` (ou export vers Plausible/Matomo self-hosted)
- Dashboard admin :
  - Top recherches sans résultat
  - Entonnoir : vue → téléchargement
  - Heatmap téléchargements par thématique/mois
  - Carte origine téléchargements (pays, anonymisé)
- Respect RGPD : pas de PII, anonymisation IP

### US-17.4 — Notation des réutilisations (P2)
**En tant que** visiteur,  
**Je veux** liker une réutilisation,  
**Afin de** valoriser les meilleures creations.

**Tâches :**
- Modèle `ReuseLike` : user_id, reuse_id (unique pair)
- Compteur likes sur fiche réutilisation
- Tri galerie par popularité (likes)
- Endpoint : `POST /reuses/{slug}/like`

### US-17.5 — Planification de publication
**En tant qu'** producteur,  
**Je veux** programmer une date de publication,  
**Afin de** coordonner avec une annonce officielle.

**Tâches :**
- Champ `scheduled_publish_at` sur Dataset
- Job scheduler : publication auto + notification
- Interface producteur : date/heure planification

## Critères d'acceptation

- [ ] Le filtre bbox retourne uniquement les jeux avec couverture géographique intersectante
- [ ] La carte catalogue affiche les jeux géolocalisés
- [ ] L'upload GeoJSON extrait automatiquement la bbox
- [ ] Les versions antérieures sont téléchargeables publiquement
- [ ] Le dashboard analytics affiche top 10 recherches et entonnoir conversion
- [ ] Aucune donnée personnelle identifiable dans analytics
- [ ] Un utilisateur connecté peut liker/unliker une réutilisation
- [ ] Un jeu planifié est publié automatiquement à la date prévue (± 5 min)
- [ ] Tests : requêtes PostGIS, scheduler publication

## Livrables

- Recherche géographique PostGIS + carte
- Historique versions public
- Dashboard analytics avancé
- Système likes réutilisations
- Publication planifiée

## Données géographiques Guinée

Sources recommandées :
- [GADM](https://gadm.org/) — limites administratives
- [Natural Earth](https://www.naturalearthdata.com/) — contexte régional
- PostGIS : `ST_Intersects`, `ST_MakeEnvelope` pour bbox queries
