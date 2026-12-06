#!/usr/bin/env bash
# Small admin tasks on the server (Phase 13).
#   ./deploy/admin.sh promote <username>      make a Google-signed-in user an admin
#   ./deploy/admin.sh logs [api|worker|...]   follow logs
#   ./deploy/admin.sh shell                   MongoDB shell on the production database
#   ./deploy/admin.sh restore <s3-file-name>  restore a backup (REPLACES the current data)
#   ./deploy/admin.sh seed-guests [--apply|--refresh|--remove]
#                                             seed guest dots (dry run without a flag)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
ENV_FILE="deploy/.env.prod"
COMPOSE=(docker compose -f deploy/compose.prod.yml --env-file "$ENV_FILE")

case "${1:-}" in
  promote)
    [ -n "${2:-}" ] || { echo "Usage: $0 promote <username>"; exit 1; }
    "${COMPOSE[@]}" exec api node scripts/promote-admin.js "$2" --confirm-production
    ;;
  logs)
    "${COMPOSE[@]}" logs -f --tail 100 "${2:-api}"
    ;;
  shell)
    "${COMPOSE[@]}" exec mongo mongosh shades
    ;;
  restore)
    [ -n "${2:-}" ] || { echo "Usage: $0 restore <file name in s3://BUCKET/mongo/>"; exit 1; }
    BUCKET="$(grep -E '^BACKUP_BUCKET=' "$ENV_FILE" | cut -d= -f2-)"
    read -r -p "This REPLACES the production database with $2. Type 'restore' to continue: " ok
    [ "$ok" = "restore" ] || { echo "Cancelled."; exit 1; }
    aws s3 cp "s3://${BUCKET}/mongo/$2" - | "${COMPOSE[@]}" exec -T mongo mongorestore --archive --gzip --drop
    echo "Restored $2. Restarting the API and worker."
    "${COMPOSE[@]}" restart api worker
    ;;
  seed-guests)
    # The made-up guest dots from backend/scripts/data/seed-guests.json (DECISIONS 2026-12-06).
    # No flag: dry run. --apply creates them, --refresh keeps them on the globe (guests are hidden
    # after 14 days without activity), --remove deletes them all.
    "${COMPOSE[@]}" exec api node scripts/seed-guests.js ${2:-} --allow-remote
    ;;
  *)
    sed -n '2,8p' "$0"
    exit 1
    ;;
esac
