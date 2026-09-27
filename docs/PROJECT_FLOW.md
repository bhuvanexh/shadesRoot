# Shades — Project Flow & Technical Reference

> How the system fits together: architecture, data flows, third-party integrations, and the
> reasoning behind each. Complement to `PRODUCT.md`, `BACKEND_ARCHITECTURE.md` and
> `FRONTEND_ARCHITECTURE.md`.
>
> **v2 document.** Shades is a playful live map of events in Delhi NCR. Where this doc and v1
> disagree, **v2 wins**. Flows marked **(Phase N)** are designed but not yet built.
> The v1 globe flows are archived with `docs/archive/PRODUCT_v1.md`.

---

## 1. System Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Browser (React 19 / Vite)                            │
│                                                                         │
│   Mapbox GL JS v3          TanStack Query        Redux Persist          │
│   (globe-projection map,   (events, plans,       (auth, active shade,   │
│    custom style, HTML       profiles, messages)   themeMode)            │
│    sticker markers)                                                     │
│                                                                         │
│   theme/  ── IST hour → dawn | day | dusk | night ──► CSS tokens + map  │
│              (fixed bands, user-overridable)           PALETTE + fog     │
└───────────┬──────────────────────────────────────┬──────────────────────┘
            │ HTTPS REST (axios)                   │ vector tiles
            ▼                                      ▼
┌──────────────────────────────────────┐    ┌──────────────────┐
│     Express API Server (Node 20+)    │    │  Mapbox tiles    │
│                                      │    │  (direct, public │
│  PUBLIC:  events                     │    │   token)         │
│  AUTH:    auth users shades plans    │    └──────────────────┘
│           connections messaging      │
│           moderation geo people      │
│  ADMIN:   admin/events (+ import)    │
│  PARKED:  globe feed matching        │
└──────┬──────────────┬────────────────┘
       │              │
   MongoDB         Redis              BullMQ Workers
 (events, users, (cache, rate      (embedding-generate — live)
  plans, convos)  limits, queues)  (letterboxd / goodreads — parked)
       │
       └──────────────┬─────────────────┬──────────────────┐
                      ▼                 ▼                  ▼
                  MapTiler          Gemini            Instagram
                 (geocoding:      (caption →         Graph API
                  venue lookup)    event extract,     (Phase 6,
                                   embeddings)        official only)
```

**Two server processes, unchanged from v1:**
- `npm run dev` (`server.js`) — HTTP API
- `npm run worker:dev` (`worker.js`) — BullMQ background workers

Both share one MongoDB and one Redis. In production they run as separate containers.

**What changed from v1:** the client's map talks to Mapbox for tiles directly, and to our API
for event data. Spotify is now only an autocomplete helper inside the Music form. Letterboxd,
Goodreads and TMDb have no caller.

---

## 2. Authentication Flow

Still accurate from v1, with two changes noted in §2.4 and §2.5.

### 2.1 Registration

```
[Browser]                          [Express]              [MongoDB]       [MapTiler]
    │                                   │                      │               │
    │  POST /auth/register              │                      │               │
    │  { email, password, username,     │                      │               │
    │    locality / pin }               │                      │               │
    ├──────────────────────────────────►│                      │               │
    │                                   │  bcrypt hash pwd     │               │
    │                                   │  snap pin → locality │               │
    │                                   │  User.create()       │               │
    │                                   ├─────────────────────►│               │
    │                                   │  { user, token }     │               │
    │◄──────────────────────────────────┤                      │               │
    │  setAuth(user, token) → Redux     │                      │               │
    │  navigate('/')                    │                      │               │
```

**v2 change:** signup collects a **locality**, not exact coordinates — picked from a
searchable NCR locality list, or by dropping a pin that is then snapped to its locality
(`PRODUCT.md` §3.6). **No shade is required at signup.** The H3 pre-computation that v1 did
here belongs to the parked globe path; see `BACKEND_ARCHITECTURE.md` §23 for what replaces it.

### 2.2 Login

```
POST /auth/login { email, password }
  → User.findOne({ email })
  → bcrypt.compare(password, passwordHash)
  → User.updateOne({ $set: { lastSeenAt } })   ← NOT user.save()
  → signToken({ id: user._id })
  → return { user: sanitize(user), token }
```

**Why `updateOne` and not `user.save()`:** `save()` runs full-document Mongoose validation, so
any document missing a field that later became `required` fails on login. `updateOne` writes
only the named fields. This invariant still holds in v2 — see `SESSION_CONTEXT.md`.

### 2.3 JWT token life

- HS256, signed with `JWT_SECRET`, 7-day expiry
- `JWT_SECRET` must be ≥ 32 chars and must not be the `.env.example` placeholder; the server
  refuses to boot otherwise (`config/env.js`)
- Stored by Redux Persist in `localStorage`
- Sent as `Authorization: Bearer <token>` by an axios request interceptor
- Verified in `authenticate`: `verifyToken` → `User.findById` → `req.user`
- On any 401, the axios response interceptor dispatches `logout()` and redirects to `/login`
- No server-side invalidation (client-side discard only)

### 2.4 Post-login redirect — **v2 change**

```
navigate('/')                ← the public map, not '/world'
```

`OnboardingGate` no longer participates. In v1 it checked `unlockedShades.length` and bounced
users with no shade to `/onboarding`; in v2 no shade is required to use the map, so the gate
cannot stand in front of it. `/world` now redirects to `/`.

The v1 lesson still applies though: navigate to a **concrete** route, never to `/` expecting a
chain of index redirects to resolve. That two-hop path had a window where a guard could fire
before Redux hydration finished.

### 2.5 Returning from an auth prompt — **v2**

Browsing never requires login, but two actions do: **I'm in** and **See people**. Both send
the visitor to `/login?next=<where they were>` and return them there afterwards, so an
interrupted intent resumes rather than dumping them on a fresh map.

---

## 3. Visitor Browse Flow (the main path)

No login. This is the flow most visits take.

```
1. GET /  ──────────────────────────────────────────────────────────────┐
                                                                        │
2. First visit? (localStorage 'shades_intro_seen_v2')                    │
   ├── no flag  → camera starts at WORLD preset                         │
   │             → IntroOverlay shows the theme's line                  │
   │               ("Delhi's still awake." at night)                    │
   │             → flyTo(DELHI) ~6s, overlay fades, flag set            │
   └── flag set → camera opens directly on DELHI preset                 │
                  (centre 77.17, 28.585 · zoom 10.6 · pitch 45 · −10°)  │
                                                                        │
3. Theme resolves from IST hour (or the persisted override)             │
   → data-theme on <html>            → UI tokens                       │
   → paint(map, PALETTE[theme])      → map colours + fog               │
                                                                        │
4. GET /events?from&to&shade   (Phase 3; sample data in Phase 2)        │
   → source.setData(featureCollection)                                  │
   → Mapbox clusters client-side (radius 55, clusterMaxZoom 13)        │
   → 'render' event syncs HTML markers against the source              │
      ├── single event → sticker: shade emoji, shade colour, rotated,  │
      │                  gently floating                               │
      └── cluster      → bubble: top 1–3 shade emojis + count          │
                                                                        │
5. Visitor filters                                                      │
   ├── shade chip (single-select, "Everything" default)                 │
   └── time: Tonight / Tomorrow / This weekend  (all IST, §4.3)         │
   → refetch, setData, DROP every cluster marker from the cache,        │
     close the open card                                                │
                                                                        │
6. Taps a sticker → EventCard                                           │
   (bottom sheet ≤720px, floating card bottom-right on desktop)        │
   ├── "Take me there" → google.com/maps/dir/?api=1&destination=lat,lng │
   ├── "View post"     → sourceUrl, new tab                            │
   └── "I'm in"        → logged out: /login?next=/                     │
                         logged in:  POST /events/:id/going  (Phase 3) │
                                                                        │
7. Taps a bubble → getClusterExpansionZoom → easeTo(centre, z + 0.4)   │
8. Taps empty map, or Esc → card closes ─────────────────────────────────┘
```

Zoom behaviour, all driven off the map's `zoom` event:

| Zoom | What shows |
|---|---|
| < 4.2 | City pins — "📍 Delhi NCR · live" (clickable) plus "soon" cities |
| < 6 | Considered "zoomed out"; the toggle button flips to 📍 |
| 11 – 15.5 | Curated NCR locality names |
| ≥ 13.5 | Extruded buildings fade in |

---

## 4. "I'm in" Flow — **(Phase 3)**

```
[Card]  "I'm in"
   │
   ├── not logged in → navigate('/login?next=/') → after auth, back to the map
   │
   └── logged in
        │  POST /events/:id/going
        ▼
    [Express]  verify event is visible (published AND not expired)
               add to the user's plans (idempotent — pressing twice is not two plans)
               increment event.goingCount
        │
        ▼
    [Client]  optimistic update, toast, card shows "You're in"
              GET /me/plans lists upcoming, past collapse into "Been there"
```

`goingCount` is denormalised onto the event so the public list can show "N people are in"
without a join. It is a count only — **never a list of who**, on any public response.

---

## 5. Admin Import Flow — **(Phase 4)**

The primary way events get in. Nothing auto-publishes; a human always reviews.

```
[Admin panel]  paste an Instagram post URL or the caption text
     │
     │  POST /admin/events/import   { url | caption }
     ▼
[Express]  requireRole('admin')
     │
     ├──► Gemini: extract { title, shade, startsAt, venueName, area, price }
     │            from free-form caption text
     │
     ├──► MapTiler: geocode venueName, biased to NCR  →  location Point
     │              (cached: forward 24h)
     │
     ├──► duplicate check: same shade, ±90 min, venue within 300 m,
     │                     similar title → flag, do not reject
     │
     └──► Event.create({ status: 'draft', origin: 'import' })
     │
     ▼
[Review queue]  draft opens in the editor with origin badge + duplicate warning
                admin corrects anything the LLM got wrong
     │
     │  PATCH /admin/events/:id  { status: 'published' }
     ▼
[Public]  appears on the map within the next events fetch
```

Why a human in the loop: LLM extraction from Instagram captions is good at titles and times
and unreliable at venues and prices. The cost of a wrong event on the map (someone travels
across Delhi for nothing) is much higher than the cost of a review click.

**No scraping.** The Phase 6 bot reads a curated list of organiser accounts through
Instagram's official Graph API (Business Discovery) and feeds the same extraction path.

---

## 6. Public Submission Flow — **(Phase 4)**

```
[Any logged-in user]  "Add an event" form
     │  POST /events/submissions
     ▼
[Express]  authenticate  →  rate limit: 5 submissions per user per day
           profanity filter on every free-text field
           Event.create({ status: 'draft', origin: 'submission', submittedBy })
     ▼
[Same admin review queue]  →  published or rejected
```

Login is required purely to make spam attributable and rate-limitable. Submissions are
**never** auto-published (`PRODUCT.md` §3.4).

---

## 7. People-Layer Unlock Flow — **(Phase 5)**

The "give to get" mechanic. It is the one place v2 keeps a forcing function.

```
[Map, one shade selected]   "See people"
     │
     ├── not logged in          → /login?next=/
     │
     ├── logged in, shade empty → sheet: "To see people into {shade},
     │                                    share yours first."
     │                            → short form (§5 of PRODUCT.md, under a minute)
     │                            → POST /shades/:shadeId/fill
     │                            → embedding job queued (kept for future matching)
     │                            → layer turns on; the user's own dot appears
     │
     └── logged in, shade filled → layer turns on immediately
                 │
                 │  GET /people?shade
                 ▼
         one bubble per locality, with a count
         tap a bubble → GET /people/locality/:id?shade
                      → list: username, avatar, one-line shade preview
                      → tap a person → profile drawer → Connect / Block / Report
```

**Privacy invariants, enforced server-side:**
- Dots sit at the **locality centroid**. Exact coordinates for people are not stored and never
  returned by any endpoint.
- The people layer for a shade requires having filled that shade — checked on the API, not
  merely hidden in the UI.
- The toggle only appears when a single shade is selected, never on "Everything".
- Blocking is honoured everywhere: people layer, profiles, requests, messages.

---

## 8. External Integrations

| Service | Use in v2 | Caching | Failure mode |
|---|---|---|---|
| **Mapbox** | Map render + vector tiles. Free tier 50k loads/month. Public token, **restrict by URL** | Browser | Friendly full-screen message if the token is missing |
| **MapTiler** | Geocoding (forward + reverse), proxied server-side so the key stays private. Phase 4 adds NCR-biased venue lookup | Forward 24h, reverse 30d | Admin types coordinates manually |
| **Gemini** | Caption → event extraction (Phase 4/6); embeddings on shade fill | — | Import falls back to a blank draft the admin fills in |
| **Spotify** | Artist autocomplete in the Music form only. Client Credentials, token cached 50 min | Query results 1h | Dropdown shows nothing; the form still submits |
| **Instagram Graph API** | Phase 6 bot, official API only | — | Bot skips that account this run |

**Retired, no caller in v2:** Letterboxd, Goodreads, TMDb, react-globe.gl, three.js.

Spotify's `/v1/playlists/*`, `/v1/audio-features/*` and `/v1/recommendations` remain closed to
new Client Credentials apps (Nov 2024 / Feb 2026 policy). Only artist search is used — do not
attempt to restore a playlist flow without re-checking that policy.

---

## 9. State Management

### 9.1 Redux (client-only, persisted)

| Slice | Holds |
|---|---|
| `auth` | `user`, `token`, `isAuthenticated` |
| `ui` | `activeShade`, **`themeMode`** (`'auto'` or a theme id), `profileDrawer` |
| `onboarding` | wizard step (people-side shade fills) |

Persist whitelist `['auth', 'ui', 'onboarding']`. The v1 `viewMode` ('3d' | '2d' | 'list') is
retired — there is one map.

### 9.2 TanStack Query (server state)

Events, plans, profiles, conversations, messages, connection requests. `keepPreviousData` on
event queries so changing a filter does not blank the map. Polling: messages 10s,
conversations 15s.

### 9.3 Map state that is neither

The active time window and the currently open event are **local React state** in the home
page. They are not persisted (a stale "Tonight" from yesterday is wrong on reload) and not
server state. Marker DOM and the marker cache live in refs — outside React's render cycle
entirely.

---

## 10. Theme Pipeline

```
         every 30s, and on user override
                    │
                    ▼
        ist() → hour  ──►  bandFor(hour)  ──►  'dawn' | 'day' | 'dusk' | 'night'
                              (fixed bands, PRODUCT §2.4 — never real sunrise)
                    │
        mode === 'auto' ? band : mode      ◄── uiSlice.themeMode (persisted)
                    │
        ┌───────────┴────────────┐
        ▼                        ▼
  document.documentElement   paint(map, PALETTE[theme])
   .dataset.theme = theme      ├── setPaintProperty × ~11 layers
        │                      └── setFog({ color, high-color,
        ▼                                   space-color, horizon-blend,
  CSS [data-theme] tokens                   star-intensity })
  --ui --ink --soft --pop
  --pop-ink --edge
        │
        ▼
  ~1.2s CSS transition on colour properties
  (instant under prefers-reduced-motion)
```

The two halves are deliberately separate: CSS custom properties handle UI colour because a
theme swap must not rebuild class names, and the map needs imperative paint calls because
**rebuilding the style would drop every overlay, source and marker**.

---

## 11. Background Jobs

| Queue | Status | Trigger |
|---|---|---|
| `embedding-generate` | **Live** | Shade create/update. Kept for a future matching feature |
| `letterboxd-fetch` | Parked (v1) | No caller |
| `goodreads-fetch` | Parked (v1) | No caller |

Worker invariants (unchanged): jobs are idempotent and safe to retry; 3 attempts with
exponential backoff from 5s; workers never import the Express app; the worker process is
separate from the API process and both need Redis.

---

## 12. Key Data Models

### 12.1 `Event` — **(Phase 3)**
`title`, `shade`, `description`, `startsAt`, `endsAt?`, `venueName`, `area`, `location` (Point),
`price { kind, amountInr? }`, `organiserHandle`, `sourceUrl?`, `status`, `origin`,
`submittedBy?`, `goingCount`.

Visible ⇔ `status === 'published'` AND `(endsAt ?? startsAt + 3h) > now`. Expiry is **derived,
never stored**. Indexes: `2dsphere` on `location`, compound `status + startsAt`, compound
`shade + startsAt`. Full detail in `BACKEND_ARCHITECTURE.md` §21.

### 12.2 `User`
Adds `role` (`'user' | 'admin'`, default `'user'`, never settable via a public endpoint) and
`localityId`. Exact coordinates are no longer stored for people (§7).

### 12.3 `UserShade`
Unchanged in shape: `userId`, `shade`, `data`, `labelPool`, `embedding`, `analysisStatus`.
The shade vocabulary becomes the eight v2 shades in Phase 5.

### 12.4 `ConnectionRequest`, `Conversation`, `Message`, `BlockList`, `Report`
Unchanged from v1 and still current.

---

## 13. Security Posture

- **Passwords:** bcrypt, 10 rounds, `passwordHash` never returned
- **JWT:** HS256; secret validated at boot for length and non-placeholder value
- **API keys server-side only:** `GEMINI_*`, `SPOTIFY_*`, `MAPTILER_*`. Only
  `VITE_MAPBOX_TOKEN` reaches the browser — it is a public token and **must** be URL-restricted
  in the Mapbox dashboard
- **Public endpoints are a deliberate, narrow set:** `GET /events`, `GET /events/:id`,
  `GET /localities`. They must never return anything user-identifying
- **Admin routes** require `authenticate` + `requireRole('admin')`; 403, not 404
- **People are never pinpointed** — locality centroids only, enforced in the API layer
- **Social handles** stay hidden until a connection is accepted
- **Block list** enforced server-side across people layer, profiles, requests and messages
- **Profanity filter on all free-text:** usernames, shade text, connection notes, messages and
  event submissions. *Note: in the v1 code this is wired only to connection notes — closing
  that gap is tracked in `ROADMAP.md`*
- **Rate limits:** global 300/min; Spotify artist search 30/min per user; MapTiler geocoding
  60/min per user; event submissions 5/day per user

---

## 14. Development Setup

```bash
# API server
cd backend && npm run dev          # http://localhost:5000

# BullMQ workers (separate terminal)
cd backend && npm run worker:dev

# Frontend
cd frontend && npm run dev         # http://localhost:5173

# Required services
mongod                             # localhost:27017
redis-server                       # localhost:6379
```

**Backend env:** `MONGO_URI`, `REDIS_URL`, `JWT_SECRET` (≥32 chars, not the placeholder),
`GEMINI_API_KEY`, `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `MAPTILER_API_KEY`,
`TMDB_ACCESS_TOKEN`. Missing any → `config/env.js` throws at boot (fail-fast).

**Frontend env:** `VITE_API_URL`, **`VITE_MAPBOX_TOKEN`**, `VITE_MAPTILER_API_KEY`,
`VITE_S3_PUBLIC_BASE`.

**Repository layout:** three independent git repos — the root tracks `docs/` only, while
`backend/` and `frontend/` each have their own history and remote. Run git commands for code
from inside those folders. Work happens on `pivot/ncr-events` in all three.

**Verification:** `cd backend && node scripts/smoke-auth.js` exercises register → login →
shades → globe → connections → messaging → matching → moderation against an in-memory Mongo
with mocked Redis. `cd frontend && npm run build` must succeed.

---

## 15. Key Files Quick Reference

| File | Purpose |
|---|---|
| `docs/prototype/ncr-map-prototype.html` | **The approved design.** Port it faithfully |
| `frontend/src/map/MapView.jsx` | Owns the single `mapboxgl.Map`; mounts overlays and markers |
| `frontend/src/map/style/buildStyle.js` | Custom minimal style from `mapbox-streets-v8` |
| `frontend/src/map/style/overlays.js` | Veil, NCR ring, clustered events source |
| `frontend/src/map/style/paint.js` | Applies a palette to every layer + `setFog` |
| `frontend/src/map/markers/stickers.js` | Sticker + bubble DOM, keyed marker sync on `render` |
| `frontend/src/map/config.js` | DELHI / WORLD camera presets, `NCR_RING`, zoom thresholds |
| `frontend/src/theme/bands.js` | IST hour → theme band |
| `frontend/src/theme/palettes.js` | Map colours + fog per theme |
| `frontend/src/theme/tokens.css` | The four `[data-theme]` UI token sets |
| `frontend/src/theme/useTimeTheme.js` | Resolved theme, mode, `setMode` |
| `frontend/src/constants/shadeCatalog.js` | The 8 v2 shades — id, name, emoji, colour |
| `frontend/src/redux/axiosClient.js` | Auth header injection + 401 handling |
| `backend/src/modules/events/` | **(Phase 3)** primary v2 domain |
| `backend/src/modules/admin/` | **(Phase 4)** review queue + LLM import |
| `backend/src/config/env.js` | Fail-fast env validation, incl. the JWT_SECRET strength check |
| `backend/src/services/geo/geocoding.js` | MapTiler forward/reverse, Redis-cached |
| `backend/src/modules/auth/auth.service.js` | Login (uses `updateOne`, not `save()`) |
| `backend/scripts/smoke-auth.js` | End-to-end smoke harness with in-memory deps |
