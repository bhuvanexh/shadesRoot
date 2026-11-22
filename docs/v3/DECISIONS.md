# Shades v3 — Decisions log

> Every product or technical decision the owner makes during v3 goes here, newest first, and the
> affected section of `SHADES_V3_SPEC.md` is updated in the same phase.

| Date | Decision | Reason |
|---|---|---|
| 2026-11-22 | **People mode opens at zoom 10** (taste labels); Events keeps 10.6. Tier thresholds 10.5 / 13.5, max zoom 15, all in `frontend/src/map/people/config.js` | At 10.6 the first view would be the dot cloud; the taste labels are the identity of the globe (spec §7.2) |
| 2026-11-22 | In development the HUD count includes demo users and says so ("dev: includes N demo"); production counts real users only | Locally every dot is a demo user, so the honest production rule would show "0 dots lit" over 60 dots |
| 2026-11-22 | The dots payload carries pronouns and locality, so tapping a dot needs no extra request. Phase 5 can add a preview endpoint for the match line | A few kB at 2,000 people (payload 45 kB gzipped); taps feel instant |
| 2026-11-22 | Area items: in groups of 5+ people an item needs 2+ people there to be ranked by distinctiveness (others only fill remaining slots); groups under 5 rotate through all their items (max 24) | Distinctiveness alone puts one person's obscure pick at the top of a 20-person area |
| 2026-11-22 | Tier-3 pill item: the #1 of the active shade; in "All", the #1 of their first filled shade in the order Music, Film, Books. "#1" is rank 1 of the shade's first non-empty list (Music: artist, then album, then song) | One deterministic rule for pills, previews and area rows |
| 2026-11-22 | Dependencies: `compression` (backend, MIT) gzips API responses over 1 kB; `@tanstack/react-virtual` 3.14.26 (frontend, MIT, lazy-loaded with the area sheet) | The dots budget is gzipped and the API sent nothing compressed; area lists can hold hundreds of people |
| 2026-11-22 | Founding numbers are claimed with a per-user flag, an atomic capped counter (`counters` collection) and a unique index on real users' numbers. Numbers are never reused (a deleted account leaves a gap). Demo users never take one; the dev seed gives 12 demo people badges 1–12 that don't count | Race-safe without transactions (the local database is a standalone server) |
| 2026-11-22 | The web app loads every dot once (`shade=all`) and the chips filter on the device; areas are fetched per shade. People caches (60 s) are cleared when a shade, location, username, pronouns or avatar changes, so a newly claimed dot appears at once | Instant chip switches; "claim your dot" shows the dot straight away |
| 2026-11-22 | The v1 `/globe` route is unmounted (code parked); `/people/*` replaces it | It read v1 data and is superseded |
| 2026-11-22 | Milestones after 1,000 continue every 1,000 | Spec §7.3 lists milestones up to 1,000 only |
| 2026-11-22 | **Fonts are self-hosted** with `@fontsource` (Rajdhani 600/700, Inter 400/500/600, JetBrains Mono 500, latin subsets); Google Fonts links removed | No third-party request before first paint, works offline in dev, and no visitor IP sent to Google |
| 2026-11-22 | **Every page except `/admin` opens as a panel over the one map**, including sign-in and onboarding: a ~420 px side panel on desktop, a bottom sheet with peek/half/full snap points on phones. Closing a panel returns to `/` with the map state kept | Spec §7.1: the map is never recreated. Sign-in over the map keeps the visitor in place (spec §2 principle 6) |
| 2026-11-22 | Map state lives in the URL: `?mode=events`, `?shade=music|film|books`, `?event=<id>` (defaults omitted). Each change is a history entry, so Back undoes it | Spec §7.1: every state can be linked |
| 2026-11-22 | In Events mode the shade chips map to event types on the client (Music → `music`, Film → `film-art`, Books → `books`) until Phase 8 gives events real shades | No backend change in a UI phase; replaced when events gain shade tags |
| 2026-11-22 | Map labels (places, cities) use a Mapbox-hosted font (DIN Pro) through symbol layers; Rajdhani/Inter/JetBrains Mono everywhere else | Mapbox symbol layers need glyphs served by Mapbox; drawing labels as layers instead of DOM nodes is what keeps the map within 25 DOM markers (spec §17) |
| 2026-11-22 | Lighting override is **Auto / Day / Night**. Auto follows Delhi time through dawn/day/dusk/night; the override is remembered per device | Spec §15 |
| 2026-11-22 | Places, city pins and single events are drawn as Mapbox layers. DOM event signs are capped at **22**, ranked (clusters, live now, soonest) and limited to the viewport; markers sync on `moveend`/`idle`, never per frame | Spec §17: at most 25 DOM map nodes and no work during camera movement |
| 2026-11-22 | **No backdrop blur on map chrome.** Top bar, chips and controls use near-opaque glass (93 % surface colour) instead of `backdrop-filter: blur` | Blurring a WebGL canvas that changes every frame cut the frame rate by about two thirds in measurement (20 → 60 fps at 390×844 in software GL). Modal backdrops may still blur because the map is not moving under them |
| 2026-11-22 | **Music comes from MusicBrainz, not Spotify** | Spotify's Developer Policy (May 2025) forbids "building profiles of users" from Spotify content and ingesting it "into a machine learning or AI model", which is what matching and archetypes do. Development Mode (Feb 2026) also needs the owner's Premium and caps users. MusicBrainz core data is CC0 with canonical ids |
| 2026-11-22 | **Shade embeddings are off by default** (`SHADE_EMBEDDINGS=false`); the pipeline code stays. When on, TMDb items are never embedded. "Same corner" uses genres/tags, era and language | Spotify and TMDb terms restrict AI uses of their data; deterministic signals are free and testable. Revisit with archetypes in Phase 6 |
| 2026-11-22 | MusicBrainz and Open Library requests carry a contact in the User-Agent, set by the owner in `backend/.env` (`CATALOG_CONTACT`); not committed | Both services require contact details from API clients |
| 2026-11-22 | Reordering uses `@dnd-kit` (mouse, touch, keyboard; ~18 kB gzipped, editor chunk only) plus up/down buttons | Native HTML drag-and-drop doesn't work on phones; buttons keep reordering accessible |
| 2026-11-22 | `/matching` (AI Match) and `/feed` routes are unmounted; code kept | They read v1 shade data that v3 no longer has |
| 2026-11-22 | Search falls back to items Shades users already picked when a provider is busy or down, and lists those first otherwise | MusicBrainz has no popularity ranking and a ~1 request/s limit |
| 2026-11-22 | The Atlas database in `.env` is **not** migrated by agents; owner says "migrate Atlas" if wanted | The migrations are irreversible on a shared remote cluster |
| 2026-11-22 | **Phase branches are named `v3-phase-N-<slug>`**, not `v3/phase-N-<slug>` (AGENT_RULES §3 updated) | Git cannot hold a branch `v3/...` while a branch named `v3` exists (ref namespace clash). Renaming `v3` was avoided because it may already be pushed |
| 2026-11-22 | The old v2 `/people` page shows no people from Phase 1 until Phase 3 removes it and Phase 4 replaces it | It clustered on stored coordinates and precomputed H3 cells, which v3 deletes by design (spec §4.5). No compatibility shim |
| 2026-11-22 | **An account is created only when the profile sheet is finished** (guest: one `POST /auth/guest` with the whole profile; Google: `POST /auth/google` returns `needsProfile`, then the same call with the profile) | No half-made accounts or junk guests; the 18+ confirmation is part of creation (spec §4.2, §4.4) |
| 2026-11-22 | **Location is optional at sign-up** ("Skip for now"). Skipping shows a warning that the dot won't be placed on the globe until a location is added; Settings can add, change or remove it | People outside NCR need a way in, and nobody should be forced to share a location to browse or fill shades (spec §4.5, §7.3) |
| 2026-11-22 | Session lengths: **guests 365 days**, Google users and admins **30 days** (was 7) | For a guest the token is the account; losing it loses the dot. Google users can sign back in with one tap |
| 2026-11-22 | Google One Tap is shown **only on the sign-in sheet**, never automatically on the map | Visitors browse without being nagged (spec §2 principle 6) |
| 2026-11-22 | `GOOGLE_AUTH_MOCK=true` (backend) and `VITE_GOOGLE_AUTH_MOCK=true` (frontend dev) allow fake Google tokens `mock:<sub>:<email>` in development and tests; the server refuses to start with it in production | Smoke tests and local work run without a real OAuth client |
| 2026-11-22 | Guest creation is limited to **10 per IP per hour** | Guests cost nothing to create; limits per account alone can't stop new-guest spam (NOTICED N10) |
| 2026-11-22 | Admin promotion (CLI) accepts Google users only (and dev demo users); guests must save their dot with Google first | Spec §4.1: admins are Google users |
| 2026-11-22 | Deleting an account also pulls the user from event "interested" lists and deletes reports they filed. Reports **about** them and events they created as admin are kept | "Removes everything" of theirs (spec §18 rule 6); reports about them belong to the reporter and moderation, events to the public calendar. Owner may revisit (NOTICED N14) |
| 2026-11-22 | Locality names come from MapTiler's neighbourhood for the **cell centre**, falling back to the nearest of 26 curated NCR localities (≤ 6 km), then the city, then "Delhi NCR" | Works without a MapTiler key and never reverse-geocodes a user's real point |
| 2026-11-22 | The NCR check uses the 14-point launch hull from the v2 prototype (documented in `backend/src/constants/ncr.js`), not the administrative NCR region | Matches the launch cities in spec §1; the administrative region includes districts out of scope for launch |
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
| v1 people clustering (`/globe`) | backend `modules/globe`, frontend `api/globe.js` | Route unmounted in Phase 4 (replaced by `/people/*`); only parked frontend code imports the API file |
| Profile drawer | frontend `components/data-display/ProfileDrawer.jsx`, `components/layout/{Bottom,Side}Drawer.jsx` | Used only by the parked list view; profiles open as panels at `/u/:username` since Phase 3 |
