#!/bin/sh
# Restauration PostgreSQL depuis une sauvegarde pg_dump
# Usage: ./scripts/restore.sh ./backups/20260101_120000

set -e

BACKUP_PATH="$1"
if [ -z "${BACKUP_PATH}" ] || [ ! -f "${BACKUP_PATH}/postgres.dump" ]; then
  echo "Usage: $0 <répertoire_backup>" >&2
  echo "Le répertoire doit contenir postgres.dump" >&2
  exit 1
fi

POSTGRES_USER="${POSTGRES_USER:-dataguinee}"
POSTGRES_DB="${POSTGRES_DB:-dataguinee}"
POSTGRES_HOST="${POSTGRES_HOST:-db}"

echo "[restore] ATTENTION: restauration sur ${POSTGRES_HOST}/${POSTGRES_DB}"
echo "[restore] Source: ${BACKUP_PATH}/postgres.dump"
read -p "Continuer ? (oui/non) " CONFIRM
if [ "${CONFIRM}" != "oui" ]; then
  echo "Annulé."
  exit 0
fi

PGPASSWORD="${POSTGRES_PASSWORD:-dataguinee}" pg_restore \
  -h "${POSTGRES_HOST}" -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" \
  --clean --if-exists "${BACKUP_PATH}/postgres.dump"

echo "[restore] PostgreSQL restauré."

if [ -d "${BACKUP_PATH}/minio" ] && command -v mc >/dev/null 2>&1; then
  MINIO_ALIAS="${MINIO_ALIAS:-local}"
  MINIO_BUCKET="${MINIO_BUCKET:-dataguinee}"
  mc mirror "${BACKUP_PATH}/minio/" "${MINIO_ALIAS}/${MINIO_BUCKET}" --overwrite --quiet
  echo "[restore] MinIO restauré."
fi

echo "[restore] Terminé."
