# Delhi NCR areas and places (Phase 14)

Builds the areas and places lists the app ships in `backend/src/seed/data/` (loaded by
`npm run places:seed`, which `deploy/deploy.sh` runs on every deploy without touching admin edits).

Sources: Overture Maps places and divisions (permissive licences; the area layer is OpenStreetMap-based,
so the app credits "© OpenStreetMap contributors, Overture Maps Foundation") and Wikipedia's
Delhi Metro / NCR railway station articles.

Rebuild (Python 3.12 with `duckdb` and `shapely`, plus Node):

1. `python pull.py ncr.parquet` · `python div.py .` · `python areas_poly.py .` · `python wp.py wp_stations.json`
   (downloads the NCR slice of the latest Overture release and the station list; update the release
   date in the scripts first)
2. `python build.py` → `out/areas.json`, `out/places.json`, review CSVs (`out/*.csv`, with Google Maps
   check links); `python check.py` prints famous-place hits and samples per kind
3. `node export.cjs` → trimmed `backend/src/seed/data/ncr-areas.json` and `ncr-places.json`

The large downloads (`*.parquet`) are not kept in git. Edits made in the admin Places tab survive a
rebuild and reseed (the seed skips anything an admin edited or hid).
