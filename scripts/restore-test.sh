#!/usr/bin/env bash
# Proves the backups work: restores the latest one into a throwaway database,
# prints row counts, then deletes it. Production data is never touched.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/bin:$PATH"

BUCKET="${BACKUP_BUCKET:-pulso-backups}"
TEST_DB="pulso_restore_test"
FILE="/tmp/pulso-restore.sql.gz"

LATEST="$(oci os object list --auth instance_principal --bucket-name "$BUCKET" --all \
  --query 'sort_by(data, &"time-created")[-1].name' --raw-output)"
echo "Latest backup: $LATEST"

oci os object get --auth instance_principal --bucket-name "$BUCKET" --name "$LATEST" --file "$FILE"

docker compose exec -T db sh -c "dropdb -U \"\$POSTGRES_USER\" --if-exists $TEST_DB && createdb -U \"\$POSTGRES_USER\" $TEST_DB"
gunzip -c "$FILE" | docker compose exec -T db sh -c "psql -q -v ON_ERROR_STOP=1 -U \"\$POSTGRES_USER\" -d $TEST_DB"

docker compose exec -T db sh -c "psql -U \"\$POSTGRES_USER\" -d $TEST_DB -c \
  'select (select count(*) from users) as users, (select count(*) from monitors) as monitors, (select count(*) from checks) as checks;'"

docker compose exec -T db sh -c "dropdb -U \"\$POSTGRES_USER\" $TEST_DB"
rm -f "$FILE"
echo "Restore test OK"
