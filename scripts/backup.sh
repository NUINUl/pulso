#!/usr/bin/env bash
# Daily PostgreSQL backup to Oracle Object Storage.
# Authenticates as the VM itself (instance principal): no API keys stored on the server.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/bin:$PATH"   # where the OCI CLI installer puts `oci`

BUCKET="${BACKUP_BUCKET:-pulso-backups}"
STAMP="$(date -u +%Y-%m-%dT%H%M%SZ)"
FILE="/tmp/pulso-${STAMP}.sql.gz"

# Dump inside the db container (pipefail makes the script fail if pg_dump fails)
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner' | gzip > "$FILE"

# Never upload an empty dump
if [ "$(gzip -dc "$FILE" | head -c 1 | wc -c)" -eq 0 ]; then
  echo "$(date -u) ERROR: empty dump, nothing uploaded" >&2
  rm -f "$FILE"
  exit 1
fi

oci os object put --auth instance_principal \
  --bucket-name "$BUCKET" --file "$FILE" --name "$(basename "$FILE")" --no-multipart

rm -f "$FILE"
echo "$(date -u) OK: uploaded $(basename "$FILE")"
