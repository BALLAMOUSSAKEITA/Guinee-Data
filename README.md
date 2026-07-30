# Data Guinée

Plateforme nationale des données publiques de la République de Guinée.

> « La transparence des données publiques est un levier de développement. »

## Stack

| Couche | Technologie |
|--------|-------------|
| Front-end | Next.js 16, React, TypeScript, Tailwind CSS v4 |
| Back-end | FastAPI, SQLAlchemy, Alembic |
| Base de données | PostgreSQL 16 + PostGIS |
| Cache | Redis |
| Stockage | MinIO (S3-compatible) |

## Démarrage rapide (< 30 min)

### Prérequis

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (recommandé)
- Ou : Node.js 20+, Python 3.12+, PostgreSQL avec PostGIS

### Option 1 — Docker Compose (recommandé)

```bash
# Cloner le dépôt
git clone <url-du-repo>
cd "Guinee Data"

# Copier les variables d'environnement
cp .env.example backend/.env
cp frontend/.env.example frontend/.env.local

# Démarrer tous les services
docker compose up --build
```

Services disponibles :

| Service | URL |
|---------|-----|
| Front-end Next.js | http://localhost:3000 |
| API FastAPI | http://localhost:8000 |
| Swagger / OpenAPI | http://localhost:8000/docs |
| MinIO Console | http://localhost:9001 |
| PostgreSQL | localhost:5432 |

Compte admin seed (dev) : `admin@data.gouv.gn` / `admin123!`

### Option 2 — Développement local

**Infrastructure :**

```bash
docker compose up db redis minio minio-init -d
```

**Backend :**

```bash
cd backend
python -m venv .venv
# Windows : .venv\Scripts\activate
# Linux/Mac : source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
python -m app.seeds.run
uvicorn app.main:app --reload
```

**Frontend :**

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

## Structure du monorepo

```
├── frontend/          # Next.js (App Router)
│   ├── src/app/       # Pages et routes
│   ├── src/components/# UI Ventriloc + layout
│   └── src/lib/       # Client API typé
├── backend/           # FastAPI
│   ├── app/
│   │   ├── api/       # Routes
│   │   ├── models/    # SQLAlchemy
│   │   ├── schemas/   # Pydantic
│   │   ├── services/  # Logique métier
│   │   └── seeds/     # Données de dev
│   ├── alembic/       # Migrations
│   └── tests/
├── sprint/            # Planification agile
├── docker-compose.yml
└── .github/workflows/ # CI/CD
```

## Design system Ventriloc

Page de démonstration : http://localhost:3000/design-system

- Palette monochrome + Ember Orange (`#FF682C`)
- Cartes asymétriques (`border-radius: 6px 0 0 0`)
- Navigation en pilule
- Polices : Space Grotesk (titres) + Inter (corps)

## Tests & qualité

```bash
# Backend
cd backend && pytest -v && ruff check app tests

# Frontend
cd frontend && npm run lint && npm run build
```

CI GitHub Actions : lint + tests + build sur chaque push vers `main` / `develop`.

## Staging

Pour déployer en staging (HTTPS avec Let's Encrypt) :

1. Provisionner un VPS (Ubuntu 22.04+)
2. Installer Docker et Docker Compose
3. Cloner le dépôt et configurer `.env` production
4. Utiliser un reverse proxy (Caddy ou Nginx + Certbot)
5. Pointer le domaine (ex. `staging.data.gouv.gn`) vers le serveur

Documentation détaillée à venir en Sprint 1.

## Prochaines étapes

- **Sprint 1** : Authentification JWT et gestion des utilisateurs
- Voir [sprint/README.md](./sprint/README.md) pour le plan complet

## Licence

Projet Data Guinée — Ministère du Numérique, République de Guinée.
