#!/usr/bin/env bash
# Load the music, film and book index copied from the laptop (Phase 13, DEPLOY_STEPS B4).
#   ./deploy/catalog-import.sh ~/catalog.archive.gz
# Replaces the catalogue collections only (users, shades and events are untouched), then removes
# what came from local testing: typed "add as text" items and the pick/trending counts.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
FILE="${1:-}"
[ -f "$FILE" ] || { echo "Usage: $0 <catalog.archive.gz>"; exit 1; }
COMPOSE=(docker compose -f deploy/compose.prod.yml --env-file deploy/.env.prod)

echo "Restoring the catalogue from $FILE"
"${COMPOSE[@]}" exec -T mongo mongorestore --archive --gzip --drop \
  --nsInclude 'shades.catalogitems' \
  --nsInclude 'shades.catalogcoreartists' \
  --nsInclude 'shades.catalogimportartists' < "$FILE"

echo "Clearing local test data from it"
"${COMPOSE[@]}" exec -T mongo mongosh shades --quiet --eval '
  const typed = db.catalogitems.deleteMany({ provider: "text" }).deletedCount;
  const counts = db.catalogitems.updateMany(
    { $or: [{ userCount: { $gt: 0 } }, { trendingCount: { $gt: 0 } }, { mergedInto: { $ne: null } }] },
    { $set: { userCount: 0, trendingCount: 0, mergedInto: null } },
  ).modifiedCount;
  print(`removed ${typed} typed items, reset counts on ${counts}`);
  print(`catalogue now: ${db.catalogitems.estimatedDocumentCount()} items`);
'

echo "Re-running migrations so every index exists"
"${COMPOSE[@]}" run --rm --no-deps api npm run migrate -- --allow-remote
echo "Done."
