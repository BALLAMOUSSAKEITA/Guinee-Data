# dataguinee-client

Client Python officiel pour l'API REST publique [Data Guinée](https://data.gouv.gn).

## Installation

```bash
pip install dataguinee-client
```

Depuis les sources (développement) :

```bash
cd sdk/python
pip install -e ".[dev]"
```

## Démarrage rapide

```python
from dataguinee import DataguineeClient

client = DataguineeClient("http://localhost:8000/api/v1")

# Parcourir tous les jeux (pagination automatique)
for dataset in client.datasets.search(q="santé", theme="sante"):
    org = dataset.organization.name if dataset.organization else "—"
    print(dataset.title, org)

# Détail d'un jeu
dataset = client.get_dataset("mon-jeu")
print(dataset.description)

# Télécharger une ressource
client.download_resource("mon-jeu", resource_id="00000000-0000-0000-0000-000000000001", path="./data.csv")

# Avec clé API (quota 1000 req/min)
client = DataguineeClient("https://data.gouv.gn/api/v1", api_key="dg_live_VOTRE_CLE")
```

## API

| Méthode | Description |
|---------|-------------|
| `client.list_datasets(page=1, ...)` | Liste paginée |
| `client.datasets.search(...)` | Itérateur sur tous les jeux |
| `client.get_dataset(slug)` | Détail métadonnées |
| `client.download_resource(slug, resource_id, path)` | Téléchargement fichier |
| `client.list_organizations(page=1)` | Liste organisations |
| `client.get_organization(slug)` | Détail organisation |

## Gestion des erreurs

```python
from dataguinee.exceptions import NotFoundError, RateLimitError, AuthenticationError

try:
    client.get_dataset("inexistant")
except NotFoundError:
    print("Jeu introuvable")
```

Le client retente automatiquement les requêtes en cas de HTTP 429 ou 5xx (backoff exponentiel, 3 tentatives max).

## Licence

MIT — République de Guinée, Open Data.
