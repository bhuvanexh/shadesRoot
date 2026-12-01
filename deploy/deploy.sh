#!/usr/bin/env bash
# Deploy or update Shades on the server (Phase 13). Run from anywhere:
#   ./deploy/deploy.sh             pull the latest code, rebuild, restart, health-check
#   ./deploy/deploy.sh --no-pull   rebuild what's on disk
# If the new version doesn't come up healthy, it switches back to the previous image.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
ENV_FILE="deploy/.env.prod"
COMPOSE=(docker compose -f deploy/compose.prod.yml --env-file "$ENV_FILE")

log() { printf '\n\033[1;36m==> %s\033[0m\n' "$*"; }

[ -f "$ENV_FILE" ] || { echo "Missing $ENV_FILE. Copy deploy/.env.prod.example and fill it in."; exit 1; }
for key in SITE_ADDRESS VITE_API_URL JWT_SECRET; do
  grep -Eq "^${key}=.+" "$ENV_FILE" || { echo "$key is empty in $ENV_FILE"; exit 1; }
done
mkdir -p deploy/certs

if [ "${1:-}" != "--no-pull" ]; then
  log "Pulling the latest code"
  git pull --ff-only
  (cd backend && git pull --ff-only)
  (cd frontend && git pull --ff-only)
fi

log "Building the image"
if docker image inspect shades-app:current >/dev/null 2>&1; then
  docker tag shades-app:current shades-app:previous
  HAD_PREVIOUS=1
else
  HAD_PREVIOUS=0
fi
"${COMPOSE[@]}" build api

log "Starting the database and Redis"
"${COMPOSE[@]}" up -d --wait --wait-timeout 120 mongo redis

log "Running database migrations"
"${COMPOSE[@]}" run --rm --no-deps api npm run migrate -- --allow-remote

log "Loading the Delhi NCR areas and places (skips anything an admin edited)"
"${COMPOSE[@]}" run --rm --no-deps api npm run places:seed -- --allow-remote

log "Starting the API, worker and HTTPS"
if ! "${COMPOSE[@]}" up -d --wait --wait-timeout 180; then
  echo "The new version did not become healthy."
  "${COMPOSE[@]}" logs --tail 80 api || true
  if [ "$HAD_PREVIOUS" = 1 ]; then
    log "Rolling back to the previous image"
    docker tag shades-app:previous shades-app:current
    "${COMPOSE[@]}" up -d --wait --wait-timeout 180 api worker caddy || true
  fi
  exit 1
fi

docker image prune -f >/dev/null
SITE="$(grep -E '^SITE_ADDRESS=' "$ENV_FILE" | cut -d= -f2-)"
log "Live: https://${SITE}  (first HTTPS certificate can take a minute)"
"${COMPOSE[@]}" ps
