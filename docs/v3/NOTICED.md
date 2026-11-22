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
| N10 | Phase 0 | spec | Medium | Guests can post in Base; per-user chat limits alone don't stop throwaway guests. *Guest creation is now capped at 10/IP/hour (Phase 1); Base chat itself still needs its own guards* | Phase 7: consider a minimum account age or a shade before posting |
| N11 | Phase 1 | backend | **High** | Every rate limit keys on `req.ip`. Behind a proxy or load balancer (any real deployment) all users share the proxy's IP, so one user could exhaust the 10-guests/hour limit for everyone | Set `app.set('trust proxy', …)` to match the hosting setup, before deploying |
| N12 | Phase 1 | backend | **High** | `.env` `MONGO_URI` points at a remote Atlas cluster that was never migrated. Running v3 code against it (`npm run dev`) breaks sign-in for its users and keeps their exact coordinates | Owner decides: migrate it (`node src/seed/migrations/run.js --allow-remote`), wipe it, or stop using it |
| N13 | Phase 1 | backend | Medium | The profanity filter (`bad-words`) is English-only and whole-word. Hindi/Hinglish abuse passes; disguised words (`xsh1tx`) pass. Usernames get an extra split-on-separators check | Add an Indian-language word list and leetspeak normalisation before launch |
| N14 | Phase 1 | backend | Low | Deleting an account keeps reports **about** that user and events they created as admin (DECISIONS 2026-11-22) | Owner to confirm this reading of "removes everything" |
| N15 | Phase 1 | both | Low | The NCR hull and the curated locality list are duplicated in `backend/src/constants/ncr.js` and the frontend map config | Generate one from the other, or a shared JSON, when Phase 3/4 touch them |
| N16 | Phase 1 | frontend | Low | The v2 `/people` page is still routed but shows no people (by decision) | Phase 3 removes it |
| N17 | Phase 1 | backend | Medium | `GET /users/:username` still requires a signed-in user; spec §4.1 lets visitors see previews | Phase 5 (profile gate) |
| N18 | Phase 1 | frontend | Low | Account pages still use the v2 pastel styling; the sign-in sheet is a card (bottom sheet on phones), not a panel over the map | Phase 3 (theme + map shell) |
| N19 | Phase 1 | backend | Low | `scripts/promote-admin.js` refuses to run with `NODE_ENV=production`, but spec §4.1 makes the CLI the way to appoint admins | Add a production-safe promote command with an audit line before launch (Phase 9 audit log) |
| N20 | Phase 1 | backend | Low | Mongoose warns that `{ new: true }` in `findOneAndUpdate` is deprecated (use `returnDocument: 'after'`); used across modules | Replace when touching those files |
| N21 | Phase 1 | backend | Low | `/geo/search` still accepts a `proximity` coordinate parameter. The client no longer sends it, but the server would accept one | Remove the parameter, or keep it only for event venue search (Phase 8) |
| N23 | Phase 2 | backend | Medium | MusicBrainz has no popularity ranking: bare ambiguous titles ("Blonde", "Midnights") don't surface the famous one first. Mitigated by phrase boosting, "add the artist" hints and listing Shades users' picks first | Consider a popularity source (e.g. ListenBrainz) if users struggle |
| N24 | Phase 2 | backend | Medium | MusicBrainz allows ~1 request/s per server IP, shared by every user typing at once. Caching absorbs most; bursts return "busy, add as text" | At scale: a MusicBrainz mirror or a second provider |
| N25 | Phase 2 | policy | Medium | MusicBrainz genres/tags are CC BY-NC-SA and TMDb is non-commercial only; any commercial turn needs a MetaBrainz licence and a TMDb agreement | Decide before monetising |
| N26 | Phase 2 | frontend | **High** | TMDB requires its approved logo with the attribution notice. Their logo page blocks automated download, so only the text notice ships | Owner: save the approved logo from themoviedb.org/about/logos-attribution as `frontend/public/attribution/tmdb.svg` (Credits shows it automatically) |
| N27 | Phase 2 | backend | Medium | Phase 6 archetypes send a user's items to Gemini; TMDb reserves AI uses of its data | Phase 6 plan: exclude TMDb fields or get permission |
| N28 | Phase 2 | backend | Low | Items resolved during a save that then fails validation stay in the catalogue with userCount 0 | Optional periodic prune of userCount 0, unreferenced items |
| N29 | Phase 2 | frontend | Low | On phones the editor rows truncate long titles early and can hide the "text" badge | Phase 3 restyle |
| N30 | Phase 2 | backend | Low | 4 curated fixture queries weren't found (Midnights, Nights by Frank Ocean, Gangs of Wasseypur, Kafka on the Shore) | Adjust queries when the fixtures are rebuilt |
| N31 | Phase 2 | backend | Low | The Spotify service, `SPOTIFY_*` env vars and the parked Letterboxd/Goodreads workers remain in the code but unused | Remove in a cleanup pass |

## Resolved

| # | Item | Fixed in |
|---|---|---|
| N22 | Me page listed the 5 v1 shades | Phase 2: Music, Film, Books, Other |
| N10 (part) | Unlimited guest creation | Phase 1: `POST /auth/guest` limited to 10 per IP per hour (backend `auth.routes.js`) |
