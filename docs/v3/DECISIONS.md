# Shades v3 — Decisions log

> Every product or technical decision the owner makes during v3 goes here, newest first, and the
> affected section of `SHADES_V3_SPEC.md` is updated in the same phase.

| Date | Decision | Reason |
|---|---|---|
| 2026-11-22 | Feature flags live in the backend (`FEATURE_*` env vars) and reach the frontend through `GET /api/v1/config`. All flags start `false`: `chat1to1`, `eventSubmissions`, `pasteImport`, `interlinkedTest`, `baseChat`. Each flag is wired in the phase that owns its feature (1:1 chat shows "coming soon" in a later phase) | One source of truth; flipping a flag needs a restart, not a rebuild. Wiring flags in Phase 0 would change behaviour in a phase that must leave the app as it was |
| 2026-11-22 | The whole backend and frontend codebases are formatted with Prettier once, in a single isolated commit per repo | v3 touches most files; one mechanical commit now keeps later diffs readable |
| 2026-11-22 | ESLint rules that the existing code breaks are set to `warn` (not `error`) for now | `npm run lint` must pass without hand-refactoring in Phase 0. Tighten as phases rewrite code |
| 2026-11-22 | The owner pushes all repositories and creates remotes themselves; agents do not push | Owner preference |
| 2026-11-22 | Old docs are archived under `docs/archive/v1`, `docs/archive/v2` and `docs/archive/briefing-2026-11` | Keep history; build only from `docs/v3/` |

## Parked

Kept in the code, not developed, and unreachable from the UI. Do not build on these without a new
decision.

| Feature | Where it lives | How it is kept unreachable |
|---|---|---|
| AI Match | backend `modules/matching`, frontend `pages/matching`, `api/matching.js` | Frontend route removed in Phase 0; no links. Backend route stays mounted (covered by the smoke test) |
| List view | frontend `src/parked/ListView.jsx`, `api/feed.js` | Not routed or imported |
| 2D map | frontend `src/map2d/` | Not routed or imported |
| Feed | backend `modules/feed` | No frontend caller in any route |
| Letterboxd / Goodreads import | backend `services/external/{letterboxd,goodreads}.js`, their queues and workers; frontend `shades/*/…LinkInput.jsx` | `hasExternalLink: false` in the frontend shade registry hides the "drop a link" option |
| v1 people clustering (`/globe`) | backend `modules/globe` | **Still live**: it powers the v2 `/people` page until Phase 3/4 replace it |
