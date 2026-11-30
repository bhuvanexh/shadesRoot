#!/usr/bin/env bash
# Nightly database backup to S3 (Phase 13). The server's IAM role (shades-backup-writer) gives it
# access, so no keys are stored here. The bucket deletes copies after 14 days (lifecycle rule).
#   ./deploy/backup.sh            make a backup now
# Cron (crontab -e as ubuntu):  30 3 * * * /srv/shades/deploy/backup.sh >> /home/ubuntu/backup.log 2>&1
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
ENV_FILE="deploy/.env.prod"
BUCKET="$(grep -E '^BACKUP_BUCKET=' "$ENV_FILE" | cut -d= -f2-)"
[ -n "$BUCKET" ] || { echo "BACKUP_BUCKET is empty in $ENV_FILE"; exit 1; }

STAMP="$(date +%Y-%m-%d-%H%M)"
FILE="/tmp/shades-${STAMP}.archive.gz"
trap 'rm -f "$FILE"' EXIT

docker compose -f deploy/compose.prod.yml --env-file "$ENV_FILE" exec -T mongo \
  mongodump --archive --gzip --db shades > "$FILE"
SIZE="$(du -h "$FILE" | cut -f1)"
aws s3 cp "$FILE" "s3://${BUCKET}/mongo/shades-${STAMP}.archive.gz" --only-show-errors
echo "$(date -Is) backup ok: shades-${STAMP}.archive.gz (${SIZE})"
