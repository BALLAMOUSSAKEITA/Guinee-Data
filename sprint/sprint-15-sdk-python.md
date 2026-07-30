# Sprint 15 — Client SDK Python

## Informations générales

| Attribut | Valeur |
|----------|--------|
| **Durée** | 2 semaines |
| **Phase** | Phase 3 — API & Interopérabilité |
| **Priorité cahier des charges** | P2 |
| **Dépendances** | Sprint 13, 14 (API stable et documentée) |

## Objectif du sprint

Développer et publier un client SDK Python officiel (inspiré de `datagouv-client`) pour faciliter l'accès programmatique au catalogue Data Guinée.

## User Stories

### US-15.1 — Package Python `dataguinee-client`
**En tant qu'** data scientist Python,  
**Je veux** un SDK officiel,  
**Afin de** interroger le catalogue sans gérer HTTP manuellement.

**Tâches :**
- Package : `/sdk/python/dataguinee/` (ou repo séparé)
- Client : `DataguineeClient(base_url, api_key=None)`
- Méthodes :
  - `list_datasets(page=1, q=None, theme=None, organization=None)`
  - `get_dataset(slug)`
  - `download_resource(dataset_slug, resource_id, path)`
  - `list_organizations()`
  - `get_organization(slug)`
- Typage Python 3.11+ (TypedDict ou Pydantic models)
- Gestion pagination automatique (iterators)

### US-15.2 — Gestion erreurs et retry
**En tant qu'** développeur,  
**Je veux** une gestion d'erreurs claire,  
**Afin de** déboguer facilement.

**Tâches :**
- Exceptions : `DataguineeError`, `NotFoundError`, `RateLimitError`, `AuthenticationError`
- Retry automatique sur 429 et 5xx (backoff exponentiel, max 3)
- Timeout configurable (default 30s)

### US-15.3 — Tests et CI SDK
**En tant qu'** mainteneur,  
**Je veux** des tests automatisés,  
**Afin de** garantir la qualité du SDK.

**Tâches :**
- Tests unitaires avec mocks (pytest)
- Tests intégration contre API staging (opt-in)
- GitHub Actions : lint (ruff), test, build
- Couverture ≥ 90 %

### US-15.4 — Publication PyPI
**En tant qu'** utilisateur,  
**Je veux** installer via pip,  
**Afin de** utiliser le SDK facilement.

**Tâches :**
- Configuration `pyproject.toml` (Hatch ou Poetry)
- Publication PyPI : `pip install dataguinee-client`
- Versioning semver (v0.1.0 initial)
- README avec exemples

### US-15.5 — Documentation SDK
**En tant qu'** développeur,  
**Je veux** une doc SDK dédiée,  
**Afin de** découvrir toutes les méthodes.

**Tâches :**
- Doc sur portail `/developers/python`
- Exemples Jupyter notebook
- Référence API auto-générée (mkdocs ou sphinx)

## Critères d'acceptation

- [ ] `pip install dataguinee-client` installe le package
- [ ] `client.list_datasets()` retourne les jeux publiés
- [ ] `client.download_resource(...)` télécharge le fichier localement
- [ ] Rate limit 429 déclenche retry puis `RateLimitError` si épuisé
- [ ] Le SDK fonctionne avec et sans clé API
- [ ] Tests CI passants sur Python 3.11 et 3.12
- [ ] Package publié sur PyPI (ou TestPyPI pour MVP)
- [ ] README avec exemple complet en < 20 lignes

## Livrables

- Package Python `dataguinee-client`
- Tests pytest + CI
- Documentation et notebooks exemples
- Publication PyPI
- Intégration doc portail développeur

## Exemple d'utilisation cible

```python
from dataguinee import DataguineeClient

client = DataguineeClient("https://data.gouv.gn/api/v1")

for dataset in client.datasets.search(q="santé", theme="sante"):
    print(dataset.title, dataset.organization.name)

client.download_resource("indicateurs-sante-2025", resource_id=1, path="./data.csv")
```
