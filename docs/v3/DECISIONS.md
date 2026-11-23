# Shades v3 — Decisions log

> Every product or technical decision the owner makes during v3 goes here, newest first, and the
> affected section of `SHADES_V3_SPEC.md` is updated in the same phase.

| Date | Decision | Reason |
|---|---|---|
| 2026-11-24 | **I'm in / who's going is per date**; Save is per event (a weekly series stays saved and shows its next date) | Weekly going lists would otherwise grow forever; owner default |
| 2026-11-24 | **Visitors see how many are going; names and faces need sign-in**, and never include anyone blocked either way | Browsing needs no account (spec §2) while keeping people private; spec §18 rule 3. Owner default |
| 2026-11-24 | **Submissions are one-off events only**; the 5-a-day limit counts every submission (rejected ones too), per IST day | Owner default; keeps review simple. Admins can make a submission weekly when editing before approval |
| 2026-11-24 | **Venue search is for Google users and admins** (the same per-IP style limit as /geo, 60/min per person) | Owner default: only submitters and admins need it; protects the MapTiler quota |
| 2026-11-24 | **The admin pin map is a small Mapbox map on `/admin` only**; the public submit form drops its pin on the main map | Owner default. `/admin` is the one page outside the map shell, so there is still only one map on screen |
| 2026-11-24 | Cancelling an event or a date does not notify people who said they're going (yet) | Owner default; logged as N61 |
| 2026-11-24 | Occurrence ids are `<eventId>_<YYYYMMDD>` (IST start date); a bare weekly id resolves to the next date | Fits the URL id rule (≤ 40 characters, `[A-Za-z0-9_-]`), works for links, I'm in and previews |
| 2026-11-24 | An occurrence belongs to the IST date it starts on and shows while it runs (late sets appear after midnight); public lists leave out what has ended | Spec §7.4 "Today" and IST rules; tested with fixed clocks |
| 2026-11-24 | Title similarity for duplicates = Jaccard ≥ 0.5 of normalised title words without filler words ("live", "night", "the", "presents"…) | Spec §13 said "normalised token overlap"; Jaccard plus filler words keeps "Jazz Night" and "Comedy Night" apart |
| 2026-11-24 | Events and venues must be inside the Delhi NCR launch hull | Spec §1 and §19 (no cities beyond NCR) |
| 2026-11-24 | Event lengths: up to 24 h per weekly occurrence and per submission, up to 14 days for a one-off admin event; submissions up to six months ahead | Bounds the recurrence expansion and keeps listings sensible |
| 2026-11-24 | Geocoding provider switch `GEOCODING_PROVIDER=maptiler|mock`; without a key, development uses a mock list of Delhi venues and production answers 503 (the mock is refused in production) | AGENT_RULES §7 (adapter + mock, graceful missing key; nothing fake in production) |
| 2026-11-24 | Saved venues are kept in our database (picked from MapTiler search or a pin) | MapTiler's geocoding FAQ allows storing results for most uses; their Cloud terms don't mention it, so confirm before launch (NOTICED N59) |
| 2026-11-24 | `interested` moved from the Event document to an `eventgoings` collection (migration 006); deleting an account removes their going rows and their pending/rejected submissions, and unlinks approved ones | Per-date going; spec §18 rule 6 |
| 2026-11-24 | Admins get a new email type, "New event submissions (admins)", which they can switch off in settings | Spec §13 "the owner is notified"; emails stay opt-out per type (spec §10) |
| 2026-11-24 | `FEATURE_EVENT_SUBMISSIONS` is on (`.env.example` and the local `.env`) | Phase 8 prompt |
| 2026-11-23 | **Visitors read Base over REST, refreshed every 15 s** while the panel is open and the tab visible (one shared 5-second cache); only signed-in people use the socket | Cheaper than an anonymous socket per visitor (no open connections for map browsers, no anonymous socket auth, no early need for the Redis adapter). Visitors see messages up to 15 s late |
| 2026-11-23 | Posting goes over REST; the server broadcasts over the socket. New messages are emitted socket by socket, skipping sockets blocked with the author | Reuses validation and rate limits; a room-wide broadcast would deliver blocked people's messages to the browser |
| 2026-11-23 | Profanity in Base rejects the message (friendly note) rather than masking it | Same as usernames and fist-bump notes |
| 2026-11-23 | Slow mode: 1 message per 30 s per person, a server setting (`settings` collection) toggled by admins | Spec §12 |
| 2026-11-23 | Reports are counted (once per person per message) and listed for admins; no automatic hiding | The Phase 9 admin board decides on thresholds |
| 2026-11-23 | Any account (guest or Google) can post; no shade or account-age requirement | Spec §12; guest creation is already capped at 10/IP/hour |
| 2026-11-23 | 30-day retention through a MongoDB TTL index (`base_retention`) instead of a BullMQ job | Mongo's TTL monitor is the job; nothing extra to run |
| 2026-11-23 | **The Base button lives in the top bar** (next to the bell), not bottom-left as planned | Bottom-left collides with the People HUD and the Events controls on phones |
| 2026-11-23 | `BaseMessage` is its own model; the 1:1 `Message` model stays with conversations (parked behind its flag) | Different shape and lifecycle |
| 2026-11-23 | The web app shows its own message for errors that carry a code (403) and for Base/fist-bump rate limits (429); the generic toasts only appear otherwise | Avoids double messages ("muted" plus "no permission") |
| 2026-11-23 | `FEATURE_BASE_CHAT` is on (`.env.example` and the local `.env`) | Phase 7 prompt |
| 2026-11-23 | **Express serves the built frontend in production** (`FRONTEND_DIST_DIR`, `SERVE_FRONTEND`), with OG tags injected on `/u`, `/i`, `/e`. A separately hosted frontend must proxy those three paths to the API | Crawlers only see tags if those paths reach Express; one server is the simplest deployment |
| 2026-11-23 | **Film archetypes are rule-based only;** music and books use Gemini with MusicBrainz, Open Library and typed-in items only (closes NOTICED N27) | TMDb reserves AI uses of its data |
| 2026-11-23 | Gemini model `gemini-3.5-flash-lite` (stable, cheapest; checked 2026-11-23) through the Interactions API with an enum-constrained JSON schema; no SDK. The pick runs in the background after a shade save (~4–5 s per call) and cards never wait for it | Card renders must stay under 2 s; gemini-2.x models are deprecated or shut down |
| 2026-11-23 | Shade and all-shades cards render only for their owner; OG images carry preview-level information; Interlinked result cards are public behind a random 14-character id | Cards carry full ranked lists, which the profile gate hides from others |
| 2026-11-23 | The all-shades card shows each filled shade's top 3 and archetype name | Fits three shades on one story-sized card |
| 2026-11-23 | Interlinked: creating a test needs a filled shade; the latest result per taker is kept; the owner hears through a notification and an email (no results list this phase) | Nothing to compare without a shade; one result per pair avoids clutter |
| 2026-11-23 | `FEATURE_INTERLINKED_TEST` is on (`.env.example` and the local `.env`) | Phase 6 prompt: turn the flag on at the end of the phase |
| 2026-11-23 | Helmet: CSP off and `Cross-Origin-Resource-Policy: cross-origin` | The web app shows API-served card images cross-origin; the built SPA (served by Express) loads Mapbox workers and tiles |
| 2026-11-23 | Card fonts come from `@fontsource` packages (OFL) in the backend; the avatar sprite is copied to `backend/src/assets/avatars.svg` | satori needs font files server-side; avatars must match the web app |
| 2026-11-23 | `npm run dev:memory` runs the API on a throwaway in-memory MongoDB | Local checks without Docker; nothing touches the real local database |
| 2026-11-22 | **Gate prompt has no shared count.** It reads "Fill any shade to see what you and @x share", plus a rarity hint about their #1 item when only a few people list it (spec §7.2) | The gate only shows to viewers with no account or no filled shade, who can share nothing yet; the spec line contradicted itself |
| 2026-11-22 | "Only N people in Delhi did" appears only when N ≤ 10 **and** the shade has at least 30 people (closes NOTICED N9) | At launch almost every item is listed by ≤ 10 people, so the clause would appear on everything |
| 2026-11-22 | Production email goes through **Resend's HTTP API** (no SDK); development and tests use a console transport. Free tier: 100 emails/day, 3,000/month (checked 2026-11-22) | Smallest integration; the adapter makes switching providers a one-file change |
| 2026-11-22 | One fist bump per person per direction every 30 days; two people bumping each other connect at once | Silent ignore would mean nothing if a sender could re-bump the day after expiry; a mutual bump is consent both ways |
| 2026-11-22 | The first fist bump **requires** at least one social | Accepting a bump only reveals socials; a connection with nothing to show is a dead end |
| 2026-11-22 | Connections can be removed silently ("Remove connection"); blocking also ends them (status `ended`) | People need a way out that isn't a block |
| 2026-11-22 | "Interlinked test" and "Share" profile buttons wait for Phase 6, which builds them | No placeholder buttons that do nothing |
| 2026-11-22 | `FistBump` replaces `ConnectionRequest` (migration 005 converts pending→pending, accepted→accepted, declined→expired, then drops the old collection). `/connections` now lists accepted bumps | Spec §9 statuses (pending, accepted, withdrawn, expired) plus `ended` for removed connections |
| 2026-11-22 | "Google user" for fist bumps = a full account (role user or admin). Development demo users are role user, so two browsers can test bumps locally | Spec §4.1 roles; admins are Google users |
| 2026-11-22 | `GET /users/:username` is public. Everyone gets the preview (avatar, username, pronouns, locality, founding number, #1 per shade); full lists only with an account and a filled shade; socials only for accepted connections (closes NOTICED N17) | Spec §8: the server enforces the gate |
| 2026-11-22 | The 1:1 chat API answers 404 while `FEATURE_CHAT_1TO1` is off; the frontend `/conversations` routes redirect to Connections (pages parked) (closes NOTICED N36) | Spec §9: "Chat · coming soon"; the backend stays |
| 2026-11-22 | Socket.io (MIT) on the same HTTP server, JWT checked on connect, one room per user; `socket.io-client` (~13 kB gzipped) is loaded only after sign-in | Live notifications now, Base chat in Phase 7; visitors never download it |
| 2026-11-22 | Map label priority uses match scores fetched for people in view when the camera settles (≤ 200 per request, kept for the session); scored people come first, best match first | Spec §7.2; no requests while moving |
| 2026-11-22 | Matching formula and weights as written in spec §6.2 (tuned against the calibration tests) | Spec §6.2 asks for the final formula to be recorded |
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
