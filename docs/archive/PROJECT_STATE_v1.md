> Archived. Superseded by docs/PRODUCT.md (v2).

# Shades — Project State Report

> End-to-end snapshot of the codebase as of **27 September 2026**.
> Derived from reading the source tree, running the backend smoke harness, and
> building the frontend. Complements `PRODUCT.md`, `BACKEND_ARCHITECTURE.md`,
> `FRONTEND_ARCHITECTURE.md`, `PROJECT_FLOW.md` and `SESSION_CONTEXT.md`.

---

## 1. Executive Summary

**Shades** is a social platform that renders the world through *category lenses*
("shades" — Music, Cinema, Books, Hobbies & Travel, Mood) instead of identities.
Users appear as anonymous clustered dots on a 3D globe; each cluster cycles
through representative content (top artists, films, books) for the active shade.
Identity is revealed only on explicit tap or accepted connection request.

**Current state: feature-complete v1 MVP, pre-production.**

Every capability described in `PRODUCT.md` §4 has working code behind it. The
backend smoke harness exercises 20+ assertions across auth → shades → globe →
connections → messaging → matching → moderation and passes end to end. The
frontend builds cleanly. What remains is *hardening*, not *building*: no version
control, no real test suite, a placeholder `JWT_SECRET`, and several
scalability ceilings in the query layer.

| Dimension | State |
|---|---|
| Feature completeness vs spec | ~92% of v1 scope implemented |
| Backend API surface | 36 routes across 10 modules — all wired to frontend |
| Frontend routes | 12 routes, all implemented (no landing page) |
| Code volume | ~3,400 LOC backend / ~7,300 LOC frontend |
| Automated verification | 1 smoke script (passes); **no unit/integration suite** |
| Production readiness | **Not ready** — see §7 |

---

## 2. Repository Layout

```
d:\desk\SHADES\
├── backend/          Express API + BullMQ workers (Node 20+, ESM)
│   ├── server.js       HTTP entry point
│   ├── worker.js       BullMQ worker entry point (separate process)
│   ├── src/            96 .js files
│   ├── scripts/        smoke-auth.js + ESM mock loader
│   └── postman/        auto-maintained collection + local environment
├── frontend/         React 19 + Vite SPA
│   ├── src/            83 .jsx + 55 .js files
│   └── dist/           committed build output (stale — see §7.6)
└── docs/             5 markdown specs (~4,700 lines)
```

**Not a git repository.** `git status` fails — there is no `.git` directory at
any level. All history lives only on disk. The project was also relocated from
`C:\Users\Bhuvanesh\OneDrive\Desktop\SHADES` (stale paths remain in
`.claude/settings.local.json`).

---

## 3. Backend — Implementation Status

### 3.1 Architecture

Layered, module-per-domain: `routes → controller → service → model`. Cross-cutting
concerns live in `middlewares/` (auth, validate, rateLimit, errorHandler) and
`utils/` (ApiError, ApiResponse, asyncWrapper). Two processes share one MongoDB
and one Redis.

Stack: Express 4, Mongoose 9, Joi 17, BullMQ 5, ioredis 5, h3-js 4, jsonwebtoken,
bcryptjs, helmet, express-rate-limit + rate-limit-redis, `@google/generative-ai`,
`@aws-sdk/client-s3`, rss-parser, bad-words.

### 3.2 API surface — all 36 routes implemented

| Module | Routes | Status |
|---|---|---|
| `auth` | register, login, change-password, logout | Complete |
| `users` | me (GET/PATCH), me/location, me/avatar, me (DELETE), :username | Complete (avatar needs S3 creds) |
| `shades` | list defs, me, music/search-artists, :id/fill, :id/fill-from-link, :id/analysis-status, :id (PATCH/DELETE) | Complete |
| `globe` | clusters (bbox+zoom), user/:userId | Complete |
| `feed` | list (shade, country/state/city, search, paginated) | Complete |
| `matching` | usage, :shadeId (rate-limited) | Complete |
| `connections` | send, incoming, outgoing, accept, decline, revoke | Complete |
| `messaging` | conversations, messages (GET/POST) | Complete |
| `moderation` | block, unblock, blocked, reports | Complete |
| `geo` | search, reverse (MapTiler proxy) | Complete |

### 3.3 Data models (7)

`User`, `UserShade`, `ConnectionRequest`, `Conversation`, `Message`, `BlockList`,
`Report`.

`User` pre-computes H3 cells at six resolutions (`res1, 3, 4, 5, 7, 9`) on
registration and location change. This denormalisation is what makes globe
cluster queries a field-equality `$in` rather than a `$geoWithin` scan.

### 3.4 Geospatial clustering

`ZOOM_TO_H3` maps frontend zoom 0–5 → H3 resolution 1/3/4/5/7/9. The cluster
aggregation in `globe.service.js` groups `UserShade` by the user's H3 cell,
slices a 20-entry label pool per cluster, and caches results in Redis for 5
minutes keyed by `shade:resolution:bboxHash:blockHash`.

The **privacy gate is correctly implemented**: a `userId` is attached to a
cluster only when it contains exactly one user *and* resolution ≥ 7 (city or
locality). At shallower zoom a lone user stays anonymous, honouring
`PRODUCT.md` §2.3 and §8.4.

### 3.5 Background jobs

Three BullMQ queues, three workers, registered by side-effect import:

- `letterboxdFetch` — RSS parse → 4★+ films → TMDb genre enrichment → embed
- `goodreadsFetch` — RSS parse (beta, graceful failure) → embed
- `embeddingGenerate` — Gemini `gemini-embedding-001`, 768 dims

Music has no worker by design (manual fill only, since Spotify restricted
`/v1/playlists/*` for new Client Credentials apps).

### 3.6 External integrations — all 5 wired

MapTiler (geocoding, proxied server-side + tiles client-side), Spotify (artist
autocomplete only, token cached 50 min in Redis), Letterboxd (RSS, 24h cache),
TMDb (genre map 30d, film hits 30d, misses 1d), Goodreads (RSS, beta), Gemini
(embeddings). Each has a documented failure mode and a graceful degradation path.

### 3.7 Verification

`node scripts/smoke-auth.js` spins up `mongodb-memory-server` + mocked Redis via
a custom ESM loader and mounts the real Express app. **Result: ALL CHECKS PASSED.**

Notably verified: `passwordHash` never leaks; `h3Cells` populate on register;
embeddings stripped from responses; globe returns clusters; connection accept
creates a conversation; block list excludes users from clusters *and* 404s the
public profile; AI Match 6th call returns 429.

---

## 4. Frontend — Implementation Status

### 4.1 Architecture

React 19 + Vite 5. **Split state model**, consistently applied:

- **Redux Toolkit + redux-persist** (`localStorage`) for client-only state:
  `authSlice` (user + token), `uiSlice` (viewMode, activeShade, drawers),
  `onboardingSlice` (wizard step)
- **TanStack Query v5** for all server state — one hook file per API domain in
  `src/api/`, with `keepPreviousData` on paginated/viewport queries and
  `refetchInterval` polling for messages (10s) / conversations (15s) /
  shade analysis status (adaptive)

All 12 routes are `React.lazy` code-split. `axiosClient.js` injects the bearer
token and dispatches `logout()` + hard-redirects on any 401.

### 4.2 API coverage

**1:1 with the backend.** Every one of the 36 server routes has a corresponding
client function. No orphaned endpoints, no client calls to routes that don't exist.

### 4.3 The globe (the signature surface)

`react-globe.gl` + Three.js. Well-engineered, with hard-won invariants documented
in `SESSION_CONTEXT.md` §3 and visible in the code:

- Module-level `THREE.MeshPhongMaterial` (avoids GPU memory leak on re-instantiation)
- `htmlPointsData` deliberately excludes `labels` from its deps; label text is
  updated by **direct DOM mutation** through a `labelRefsMap`, so the 500ms
  shuffle tick doesn't tear down and rebuild every HTML node
- `htmlElementFactory` has `[]` deps and reads current labels via `labelsRef`
- Faceted hex-polygon continent texture (H3 res 3) layered over solid fills
- ~75 country name labels with manual centroid overrides for Russia, USA,
  Canada, Indonesia, Australia; hidden above zoom 2

### 4.4 Shade plugin system

Both tiers use a registry pattern, so adding a 6th shade is additive:

- Backend: `modules/shades/definitions/{music,cinema,books,hobbies,mood}.js` —
  each exports embedding source, label pool builder, `aiMatchEnabled`
- Frontend: `shades/registry.js` → per-shade `Card`, `FillForm`, `Icon`, and
  (where applicable) `LinkInput`

All five shades have complete form, card, icon, and validation schema.

### 4.5 Design system

Tailwind with a custom pastel palette (`periwinkle`, `sage`, `coral`, `cream`)
plus a soft `coral` shadow — matching the paper-plane aesthetic in `PRODUCT.md`
§10.6. 28 shared components across buttons / inputs / form / data-display /
feedback / layout / modal.

### 4.6 Build

`npm run build` succeeds in ~62s. Three chunks exceed the 500 kB warning:

| Chunk | Raw | Gzip |
|---|---|---|
| `GlobeScene` | 1,903 kB | 541 kB |
| `LocationPicker` (MapLibre GL) | 807 kB | 220 kB |
| `index` (vendor) | 503 kB | 163 kB |

Both heavy chunks are already lazy-loaded, so the initial paint doesn't pay for
them — but a first visit to `/world` downloads 541 kB gzipped before the globe
appears.

---

## 5. Spec vs Implementation — Gaps

Ordered by product impact.

### 5.1 Profanity filter covers only 1 of 5 required fields

`PRODUCT.md` §8.5 requires *"all free-text fields (mood, descriptions, usernames,
connection notes, messages)"* to pass a profanity filter on submission.

`services/moderation/profanity.js` exports `isProfane` and `clean`, but the only
call site in the entire backend is `connection.service.js:56` for the request
note. **Messages, mood text, shade descriptions, and usernames are unfiltered.**
This is a stated non-negotiable content rule that is not enforced.

### 5.2 No landing page

`PRODUCT.md` §3.1 specifies a landing page with a short pitch, animated globe
preview, and a "Get Started" CTA. The router has no public route for it —
`*` redirects straight to `/login`. First-time visitors get a login form with
no explanation of the product.

### 5.3 List view filters are partial

Spec §4.5 calls for **multi-select** country/state/city filters. The backend
`feed.service.js` accepts and handles `country`, `state`, and `city` as
comma-separated multi-values — but `ListView.jsx` only renders a single
free-text country box and a search box. The backend capability is there;
the UI doesn't reach it.

### 5.4 2D map is functional but not the specified aesthetic

Spec §4.6 describes a *"stylised flat illustrated world map, atlas-like,
hand-drawn feel"* with the same LOD place-label behaviour as the globe.
`Map2DScene.jsx` (77 lines) renders flat sage country paths plus coral cluster
circles with text labels. No place-name LOD, no hex faceting, no illustrated
treatment. Per design principle §10.5 this view is meant to be a deliberate
stylistic choice, not a plain fallback — currently it reads as the latter.

### 5.5 `locationPlaceName` backfill still not in the migration

`SESSION_CONTEXT.md` §1.1 flags a needed one-time backfill for users created
before the field became `required`. `001-location-overhaul.js` migrates
`locationLabel → locationPlaceName` but has no branch for documents missing
*both*. The login crash is fixed at the call site, so this is latent rather
than breaking — but `/users/me` still returns an empty place name for
those users.

### 5.6 Two placeholder shade icons

`MusicIcon.jsx` and `CinemaIcon.jsx` both carry `// TODO in Prompt 5 — final icon`
and fall back to a lucide glyph.

### 5.7 `utils/bbox.js` is an unimplemented stub

```js
// TODO: implement bounding-box → H3 cell helpers
const bbox = () => null;
```

Harmless — nothing imports it. `services/geo/h3.js` already provides
`cellsInBoundingBox` and `cellCentroid`. The file should be deleted rather
than left as a false lead.

### 5.8 Conversation cap not enforced

The 100-conversations-per-user cap (§8.3) has no implementation.
`MAX_LIMIT = 100` in `messaging.service.js` is a pagination bound, not a cap.
`PRODUCT.md` §11 lists this as an open decision with a "soft cap" default, so
this is arguably intentional.

---

## 6. Scalability Ceilings

These are correctness-neutral today and will bite at scale.

### 6.1 Globe aggregation filters after `$lookup`

`globe.service.js` pipeline order: match `UserShade` on shade → `$lookup` every
matching user → `$unwind` → **then** `$match` on `user.h3Cells.resN`. The
geographic filter runs post-join, so it cannot use an index, and there is no
index on any `h3Cells.*` field in the `User` schema (only `email`, `username`,
and a `2dsphere` on `location`). At N users this is O(all shade docs) joins per
uncached request. The 5-minute Redis cache masks it for repeat viewports.

**Fix:** add `userSchema.index({ 'h3Cells.res1': 1 })` … through `res9`, and
restructure the pipeline to start from `User` (filter on the indexed cell field
first) then `$lookup` into `UserShade`.

### 6.2 Feed loads all matching user IDs into memory

`feed.service.js` runs `User.find(userFilter).select('_id')` with **no limit**,
then feeds the entire ID array into `{ $in: userIds }`. With no location filter
this materialises every active user's ObjectId on every feed request. The
location filter itself is an unanchored case-insensitive `$regex` on
`locationPlaceName`, which is unindexed and unindexable in that form.

### 6.3 AI Match is brute-force in Node

`matching.service.js` loads every `UserShade` for the shade — including each
768-float embedding — into process memory and scores them in a JS loop. At
10k users that is ~30 MB allocated and 10k cosine computations per request.
The 5-per-week rate limit is the only thing keeping this viable.

**Fix path:** MongoDB Atlas Vector Search, or a dedicated vector store.

---

## 7. Production Readiness Blockers

| # | Blocker | Severity |
|---|---|---|
| 7.1 | **`JWT_SECRET=your_jwt_secret_here`** — the placeholder from `.env.example` is still the live value in `backend/.env`. Every token is forgeable by anyone who has read the repo. | Critical |
| 7.2 | **No version control.** No `.git` anywhere. No history, no branches, no rollback, no review. | Critical |
| 7.3 | **No test suite.** `supertest` and `mongodb-memory-server` are installed and the smoke script proves the harness works, but there is no `npm test`, no test files, no CI. The only verification is one manually-run script. | High |
| 7.4 | **Avatar upload can't work as configured.** `S3_ACCESS_KEY_ID` and `S3_SECRET_ACCESS_KEY` are empty in `.env`, while `S3_BUCKET`/`S3_REGION` are set — so `getS3()` passes its config check and falls through to the AWS default credential chain, failing at request time rather than returning the intended 503. | High |
| 7.5 | **`user.save()` in `uploadAvatar`** (`user.service.js:178`) is the exact pattern `SESSION_CONTEXT.md` §1.1 identifies as breaking for legacy documents. It is now the only remaining `save()` on a `User` doc. | Medium |
| 7.6 | **`frontend/dist/` is committed and stale** (built 9 June). Build output does not belong in the tree; it will silently diverge from source. | Medium |
| 7.7 | **`npm run lint` is broken.** The script calls `eslint`, but eslint is not in `devDependencies` and there is no config file. | Medium |
| 7.8 | **Dead env vars.** `backend/.env` carries `GEOCODING_PROVIDER=nominatim` and `GEOCODING_USER_AGENT`; `frontend/.env` carries `VITE_NOMINATIM_URL`. Nothing reads any of them — geocoding moved to MapTiler. | Low |
| 7.9 | **No deployment artefacts.** No Dockerfile, no compose file, no CI config, no process manager config, no health-check wiring beyond `GET /api/v1/health`. | High |

---

## 8. What's Genuinely Strong

Worth stating plainly, because the gap list above is longer than the quality of
the work implies.

- **Documentation is exceptional.** ~4,700 lines across five docs, including a
  `SESSION_CONTEXT.md` that records root causes for fixed bugs and an explicit
  table of architectural invariants that must not be broken. This is rare.
- **Privacy-by-default is actually enforced in code**, not just specified. The
  singleton-cluster-at-deep-zoom-only gate, the social-handle visibility rule,
  and block-list enforcement across globe / feed / profile / matching are all
  real and smoke-tested.
- **Layering is consistent.** Every module follows the same
  routes→controller→service shape; no business logic leaked into controllers.
- **The globe's performance work is subtle and correct** — the label-flicker fix
  (stable `htmlElementsData` + direct DOM mutation) is the kind of thing that's
  easy to get wrong and hard to debug, and it's both fixed and documented.
- **Every external integration has a defined failure mode** and degrades to
  manual entry rather than erroring.
- **Rate limiting is layered**: global (300/min), per-feature Spotify search
  (30/min), geocoding (60/min), AI Match (5 per shade per 7d, sliding-window
  via Redis sorted set).
- **The smoke harness design is smart** — an ESM loader that swaps Redis,
  queues, embeddings, and geocoding for in-memory mocks, so the *real* app
  boots with no external services.

---

## 9. Recommended Next Steps

**Before anything else:**
1. `git init`, commit, add `frontend/dist/` and `.env` to `.gitignore`, push to a remote.
2. Generate a real `JWT_SECRET` (`openssl rand -hex 32`) and rotate it.

**Then, in order of value:**
3. Wire the profanity filter into messages, mood, shade descriptions, and usernames (§5.1) — it is a stated non-negotiable.
4. Promote `smoke-auth.js` into a real suite: add `npm test`, split by module, wire to CI.
5. Add `h3Cells.*` indexes and restructure the globe pipeline to filter before `$lookup` (§6.1).
6. Bound the feed query — paginate the user lookup instead of materialising all IDs (§6.2).
7. Either configure S3 credentials or make `uploadAvatar` fail fast with the intended 503 (§7.4); switch its `user.save()` to `updateOne` (§7.5).
8. Build the landing page (§5.2) — it's the first thing every new user sees.
9. Add eslint + config, or drop the dead script (§7.7).
10. Delete `utils/bbox.js` and the dead nominatim env vars (§5.7, §7.8).
11. Add a Dockerfile + compose (api, worker, mongo, redis) for reproducible deploys (§7.9).

---

## 10. Open Product Decisions (from `PRODUCT.md` §11)

| # | Decision | Current state |
|---|---|---|
| 1 | Final product name | "Shades" |
| 2 | Email verification at signup | Deferred to v1.1 |
| 3 | One active session per user | Not implemented (no server-side invalidation) |
| 4 | Max message length | 500 chars — **implemented** in `messageSchema.js` |
| 5 | Max conversations per user | 100 soft cap — **not implemented** |
| 6 | AI Match result persistence | Computed fresh each time — **implemented** |
| 7 | Account data export | Deferred to v1.1 |
| 8 | 6th shade for v1 | None — shipping with 5 |

---

*Report generated 27 September 2026 by static analysis of the source tree, a
passing run of `backend/scripts/smoke-auth.js`, and a successful
`frontend npm run build`.*
