# Shades v3 — Noticed log

> Running list of things noticed during phases but deliberately **not** done (out of scope for that
> phase). Every phase report's "Noticed, not done" items land here. When an item is fixed, move it to
> **Resolved** with the phase and commit that fixed it. The owner decides when (or whether) open items
> get scheduled.
>
> Severity: **High** = can break production or leak data · **Medium** = real bug or debt that will bite
> · **Low** = cleanup.

## Open

| # | Found | Area | Severity | Item | Suggested fix / owner phase |
|---|---|---|---|---|---|
| N1 | Phase 0 | backend | High | `src/config/redis.js` imports `ioredis-mock` (a devDependency) whenever `NODE_ENV !== 'production'`. A deploy that forgets `NODE_ENV=production`, or installs without dev deps, crashes or silently uses an in-memory Redis | Make the mock opt-in (`REDIS_MOCK=true`) instead of the default; decide before deployment |
| N2 | Phase 0 | both | Low | ESLint warnings left after Phase 0: backend 6 (`no-unused-vars`); frontend 44 (15 `no-unused-vars`, 16 `react-refresh/only-export-components` from lazy routes in `router/index.jsx`, 8 `react/no-unescaped-entities`, 5 `react-hooks/exhaustive-deps`) | Fix files as phases rewrite them; turn rules back to `error` once counts reach 0 |
| N3 | Phase 0 | frontend | Medium | `react-hooks/exhaustive-deps` in `map/MapView.jsx:226` (`userLocation`) and `pages/home/index.jsx:144` may hide stale-closure bugs | Review in Phase 3 (map shell rewrite) |
| N4 | Phase 0 | both | Low | 14 code comments / READMEs still point to old doc paths (`docs/PRODUCT.md`, `SESSION_CONTEXT.md`, …) now under `docs/archive/v2/` | Update as files are touched |
| N5 | Phase 0 | repos | Low | Git warns "LF will be replaced by CRLF" on every commit (Windows `core.autocrlf`) | Add a `.gitattributes` (`* text=auto eol=lf`) to each repo |
| N6 | Phase 0 | both | Medium | `npm audit` reports vulnerabilities in backend and frontend; not triaged | Triage before deployment; avoid `--force` upgrades mid-phase |
| N7 | Phase 0 | root | Low | `coverage/` at the root holds old QA screenshots and a Playwright script (gitignored) | Delete when no longer useful |
| N8 | Phase 0 | frontend | Medium | Map chunk is 604 kB gzipped (was 541 kB in v2; growth from road lights). Entry chunk 165 kB is within budget | Measure and trim in Phase 3 (spec §17) |
| N9 | Phase 0 | spec | Medium | "Only N people in Delhi did" clause fires for nearly every shared item while the user base is small (N ≤ 10 is almost always true at launch) | Raise in Phase 5 plan: add a minimum shade population, like the ≥ 30 rule for rarity |
| N10 | Phase 0 | spec | Medium | Guests are free to create and can post in Base; per-user chat rate limits don't stop new-guest spam | Raise in Phase 1/7: per-IP limits on guest creation |

## Resolved

| # | Item | Fixed in |
|---|---|---|
