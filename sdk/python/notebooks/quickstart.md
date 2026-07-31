# Quickstart dataguinee-client

Ce notebook illustre l'utilisation du SDK Python officiel.

## Installation

```bash
pip install dataguinee-client
# ou depuis le monorepo :
# pip install -e sdk/python
```

## Exemple

```python
from dataguinee import DataguineeClient

client = DataguineeClient("http://localhost:8000/api/v1")

# Lister les jeux publiés
page = client.list_datasets(page_size=5)
print(f"{page.total} jeux au total")
for ds in page.items:
    print("-", ds.title)

# Parcourir avec pagination automatique
for ds in client.datasets.search(q="santé"):
    org = ds.organization.name if ds.organization else "—"
    print(ds.title, "→", org)
    break  # démo : premier résultat

client.close()
```

## Téléchargement

```python
from pathlib import Path
from dataguinee import DataguineeClient

client = DataguineeClient("http://localhost:8000/api/v1")
ds = client.get_dataset("mon-jeu-slug")

if ds.resources:
    rid = ds.resources[0].id
    path = client.download_resource(ds.slug, rid, Path("./export.csv"))
    print("Fichier sauvegardé :", path)

client.close()
```
