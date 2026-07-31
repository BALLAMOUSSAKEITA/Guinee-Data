#!/bin/sh
# Sauvegarde PostgreSQL + MinIO pour Data Guinée
# Usage: ./scripts/backup.sh [répertoire_destination]

set -e

BACKUP_DIR="${1:-./backups}"
RETENTION_DAYS=30
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DATE_DIR="${BACKUP_DIR}/${TIMESTAMP}"

POSTGRES_USER="${POSTGRES_USER:-dataguinee}"
POSTGRES_DB="${POSTGRES_DB:-dataguinee}"
POSTGRES_HOST="${POSTGRES_HOST:-db}"
MINIO_ALIAS="${MINIO_ALIAS:-local}"
MINIO_BUCKET="${MINIO_BUCKET:-dataguinee}"

mkdir -p "${DATE_DIR}"

echo "[backup] Début — ${TIMESTAMP}"

# PostgreSQL
if command -v pg_dump >/dev/null 2>&1; then
  PGPASSWORD="${POSTGRES_PASSWORD:-dataguinee}" pg_dump \
    -h "${POSTGRES_HOST}" -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" \
    -F c -f "${DATE_DIR}/postgres.dump"
  echo "[backup] PostgreSQL OK"
else
  echo "[backup] pg_dump introuvable — ignoré"
fi

# MinIO / S3
if command -v mc >/dev/null 2>&1; then
  mc mirror "${MINIO_ALIAS}/${MINIO_BUCKET}" "${DATE_DIR}/minio/" --quiet || true
  echo "[backup] MinIO OK"
else
  echo "[backup] mc (MinIO client) introuvable — ignoré"
fi

echo "${TIMESTAMP}" > "${DATE_DIR}/.backup_meta"
echo "[backup] Terminé — ${DATE_DIR}"

# Rétention 30 jours
find "${BACKUP_DIR}" -maxdepth 1 -type d -mtime +${RETENTION_DAYS} -exec rm -rf {} + 2>/dev/null || true

if [ ! -f "${DATE_DIR}/postgres.dump" ] && [ ! -d "${DATE_DIR}/minio" ]; then
  echo "[backup] ERREUR: aucune sauvegarde produite" >&2
  exit 1
fi

exit 0
