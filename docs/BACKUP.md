# Sauvegarde et restauration — Data Guinée

## Vue d'ensemble

La plateforme effectue des sauvegardes quotidiennes de :
- **PostgreSQL** (métadonnées, compteurs, audit)
- **MinIO** (fichiers de données publiées)

Rétention : **30 jours**.

## Sauvegarde manuelle

```bash
# Depuis l'hôte (avec pg_dump et mc installés)
./scripts/backup.sh ./backups

# Via Docker Compose
docker compose run --rm backup
```

Les fichiers sont créés dans `./backups/YYYYMMDD_HHMMSS/` :
- `postgres.dump` — dump PostgreSQL (format custom)
- `minio/` — miroir du bucket `dataguinee`

## Restauration (environnement de développement)

```bash
# 1. Arrêter le backend pour éviter les écritures concurrentes
docker compose stop backend frontend

# 2. Restaurer
docker compose run --rm backup sh /scripts/restore.sh /backups/YYYYMMDD_HHMMSS

# 3. Redémarrer
docker compose up -d
```

## Planification quotidienne

Le service `backup` dans `docker-compose.yml` exécute la sauvegarde chaque nuit à 2h00 (UTC).

## Monitoring

- En cas d'échec, le conteneur `backup` quitte avec le code **1**
- Vérifier les logs : `docker compose logs backup`
- Intégrer une alerte (GitHub Actions, cron monitoring) sur code de sortie non nul

## Variables d'environnement

| Variable | Défaut | Description |
|----------|--------|-------------|
| `POSTGRES_USER` | `dataguinee` | Utilisateur PostgreSQL |
| `POSTGRES_PASSWORD` | `dataguinee` | Mot de passe |
| `POSTGRES_DB` | `dataguinee` | Base de données |
| `POSTGRES_HOST` | `db` | Hôte PostgreSQL |
| `MINIO_ALIAS` | `local` | Alias mc configuré |
| `MINIO_BUCKET` | `dataguinee` | Bucket MinIO |

## Test recommandé

1. Lancer une sauvegarde : `docker compose run --rm backup`
2. Créer des données de test
3. Restaurer la sauvegarde sur un env dev
4. Vérifier l'intégrité des jeux de données et fichiers
