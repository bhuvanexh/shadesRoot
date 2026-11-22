# Shades — System Architecture Briefing (2 of 2)

> **Who this is for:** an AI advisor with **no prior context and no access to the code**. Read
> `01_SHADES_PRODUCT_AND_STATUS.md` first. This file explains how the system is built, so that
> product opinions can take into account cost, effort and technical constraints. It describes the
> real code as of **22 November 2026**, including uncommitted work, and notes where the code differs
> from the design documents.

---

## 1. System at a glance

```
┌──────────────────────────────── Browser ────────────────────────────────┐
│  React 19 single-page app (Vite)                                        │
│                                                                         │
│  /          Public events map (Mapbox GL JS v3, globe projection,       │
│             custom code-built style, imperative HTML markers)           │
│  /people    People globe (second Mapbox map, logged-in only)            │
│  /saved     Saved events            /admin   Admin console              │
│  /me, /u/:username, /connections, /conversations, /shades/... (v1 UI)   │
│                                                                         │
│  Theme engine: Delhi hour → dawn|day|dusk|night → CSS tokens + map paint│
│  State: Redux (auth, UI prefs, persisted) + TanStack Query (server data)│
└──────────┬───────────────────────────────────────────┬──────────────────┘
           │ REST/JSON over HTTPS (JWT bearer)         │ vector tiles
           ▼                                           ▼
┌──────────────────────────────────┐          ┌──────────────────┐
│ Express API (Node 20, ESM)       │          │ Mapbox (tiles)   │
│ routes → controller → service    │          └──────────────────┘
│ Public: events, event types      │
│ User:   auth, users, shades,     │──► MapTiler (geocoding, proxied)
│         connections, messaging,  │──► Spotify (artist autocomplete)
│         moderation, globe(people)│──► Google Gemini (embeddings; LLM
│ Admin:  events + event types     │     extraction planned)
│ Parked: feed, matching           │──► AWS S3 (avatars; misconfigured)
└───────┬───────────────┬──────────┘
        │               │
     MongoDB          Redis ──────► BullMQ worker process
  (all data)    (cache, rate limits,  (embedding generation live;
                 job queues; optional  Letterboxd/Goodreads parked)
                 in local dev)
```

- **Two server processes:** the API server and a background worker. They share MongoDB and Redis.
- **Three git repositories:** `docs/` (root), `backend/` and `frontend/`, each on branch
  `pivot/ncr-events`. Only the frontend has a remote (GitHub).
- **No hosting exists.** Local development uses Docker Compose for MongoDB and Redis.

---

## 2. Technology choices

| Layer | Choice | Notes |
|---|---|---|
| Frontend framework | React 19 + Vite 5 | Client-rendered SPA; no SSR, so no SEO or link previews for events |
| Map | Mapbox GL JS v3 | Globe projection, style built in code from Mapbox Streets vector tiles; ~540 kB gzipped (lazy-loaded) |
| Secondary map | MapLibre GL | Only for the location picker in signup; duplicates capability (~cleanup candidate) |
| Styling | Tailwind CSS + CSS custom-property theme tokens | Fonts: Unbounded (display), Fredoka (body) |
| Client state | Redux Toolkit + redux-persist (auth, UI prefs); TanStack Query (server data) | |
| Forms | react-hook-form + yup | |
| Backend | Node 20, Express 4, ESM | Joi validation, helmet, express-rate-limit (Redis-backed) |
| Database | MongoDB via Mongoose 9 | Geo indexes (2dsphere) on events |
| Cache / queues | Redis + BullMQ | Redis optional in local dev, required in production |
| Geo indexing (people) | Uber H3 hexagons | Used by the v1 people clustering |
| Auth | Email + password, bcrypt, JWT (7-day) | No social login, no email verification, no password reset |
| AI | Google Gemini | Embeddings for taste vectors (for the parked AI Match); event extraction planned |

---

## 3. Data model (MongoDB collections)

| Collection | Key fields | Purpose / notes |
|---|---|---|
| **Event** *(new, uncommitted)* | title, description, `type` → EventType, startsAt, endsAt (required), venueName, area, `location` (GeoJSON point), price {kind: free/paid/unknown, amountInr}, sourceUrl, status (`published` / `cancelled`), createdBy, `interested[]` (user ids) | RSVP list is embedded in the event. No draft state, origin, organiser or duplicate flag yet |
| **EventType** *(new)* | name, slug, emoji, colour, active, sortOrder | Admin-managed master data. Auto-seeded with 8 defaults on first boot |
| **User** | email, passwordHash, username, location (coordinates + place name + H3 cells), avatar, social handles, `role` (user/admin), `savedEvents[]`, isActive, lastSeenAt | Admin role is set by a command-line script; no UI or audit trail |
| **UserShade** | userId, shadeId, form data, `labelPool` (short preview strings), embedding vector, source (manual / link import) | One document per user per filled shade. v1 shade ids: music, cinema, books, hobbies, mood |
| **ConnectionRequest** | from, to, note (≤280), status | Max 50 pending outgoing |
| **Conversation / Message** | participants; text ≤500 chars | Clients poll every 10 s while a chat is open (no websockets) |
| **BlockList / Report** | blocker/blocked; reporter/target/reason | Blocks enforced across people, profiles, requests, messages and event-interest lists |

**Design-doc model not yet built:** a Locality collection or static list (NCR neighbourhoods with
centroids) to which people would be snapped instead of storing pins.

---

## 4. API surface (all under `/api/v1`)

**Events (new, built):**
| Method | Path | Access | Does |
|---|---|---|---|
| GET | `/events` | public (optional login) | Published events overlapping *now → end of today in IST*; optional `type`, `from`, `to`. Interest counts only for logged-in users |
| GET | `/events/types` | public | Active event types |
| GET | `/events/:id` | public | One event |
| POST | `/events/:id/interest` | user | Toggle "I'm in" |
| GET | `/events/:id/people` | user | Usernames + place names of interested users (block-aware) |
| POST | `/events/:id/save` | user | Toggle save |
| GET | `/events/saved/mine` | user | Saved events |
| POST/PATCH/DELETE | `/events/admin/events[/:id]` | admin | Create / edit / cancel (soft) |
| GET/POST/PATCH/DELETE | `/events/admin/types[/:id]` | admin | Manage event types (delete blocked if in use → archive) |

**Retained from v1 (working):** auth (register, login, logout, change password); users (me, update,
location, public profile, avatar, delete account); shades (definitions, mine, fill, fill-from-link
with job polling, edit, delete); globe (`GET /globe?shade&zoom&bbox` returns H3 clusters for the
viewport, `GET /globe/user/:id` returns one person's shade), which **now powers the people page**;
connections (send, incoming, outgoing, accept, decline, revoke); conversations (list, paginated
messages, send); moderation (block, unblock, list, report); geo (MapTiler search and reverse
geocoding proxy).

**Parked (exists, unused):** `/feed` (list view), `/matching` (AI Match with a weekly quota).

**Designed but not built:** event submissions, admin review queue, paste-a-link import, locality
list, locality-grouped people endpoints.

---

## 5. Frontend architecture

### 5.1 The events map (home page)
- **One Mapbox map instance per page mount**, always cleaned up. React StrictMode double-mounting
  would otherwise create two WebGL contexts.
- **Custom style built in code** rather than a hosted Mapbox style, because the minimal look is
  achieved by leaving layers out. Layers: land, water, parks, main roads, secondary roads from
  zoom 12, soft 3D buildings from zoom 13.5, the NCR veil and its dotted border, and locality
  names.
- **Theme changes never rebuild the style.** They change paint properties and fog in place, since
  a rebuild would drop every marker and flash the screen. Layer ids therefore act as an internal
  API between the style builder and the painter.
- **Markers are plain DOM elements created imperatively and cached**, with React owning only the
  surrounding UI (cards, filters, clock). Re-rendering markers through React made earlier versions
  unusable. Clustering uses Mapbox's built-in source clustering, and cluster marker caches are
  invalidated whenever data changes.
- Decorative **road-light animation** runs on a separate canvas and pauses during camera movement,
  in hidden tabs and when reduced motion is on.
- Event data is fetched from the API and refreshed every 60 s. Filtering by type, time and the
  25 km "near me" radius happens **on the client**, which is fine at demo scale but will not scale
  to thousands of events.

### 5.2 Theme system
- A single provider computes the theme from the **Delhi hour** using fixed bands: dawn 05–08, day
  08–17, dusk 17–20, night 20–05. Real sunrise and sunset are deliberately not used.
- The theme sets a `data-theme` attribute, which swaps CSS token sets for the whole UI, and a
  matching map palette (11 colour keys plus fog/sky). Dawn and day share the "Pop" family; dusk and
  night share "Neon".
- The user can choose Auto or pin Night. Moving the time scrubber previews the theme for that time.
- Every page (auth, profile, admin, people) shares the same tokens.

### 5.3 Routing
Public: `/`, `/login`, `/register`. Logged-in: `/saved`, `/people`, `/me`, `/me/settings`,
`/shades/:id/unlock|edit`, `/u/:username`, `/connections`, `/conversations[/:id]`. Admin: `/admin`.
Unknown URLs redirect to the map. **There is no `/events/:id` route.**

### 5.4 The people page
A second, independent Mapbox globe with the same style and themes. It calls the v1 cluster
endpoint for the visible area and zoom. Clusters show counts, and zooming in eventually shows
single people (✦). Tapping one opens a mini-card with their shade labels and a link to their
profile. The shade switcher has the 5 v1 shades.

---

## 6. Privacy and security model (as implemented)

- **Public event endpoints** never return user identities. Interest counts and lists need login.
- **People positions:** v1 lets users place their own pin (precision is the user's choice) and
  aggregates people into H3 hexagon clusters. Single dots appear only at deep zoom. The v2 plan
  (snap to locality centroid, never store exact coordinates) is **not** implemented.
- **The "fill a shade to see people" gate** existed in v1. The current people page requires login
  only. Its enforcement should be treated as **unverified or missing** in v2.
- Social handles are hidden until a connection is accepted. Blocks are enforced server-side.
- **Security hardening done:** a strong JWT secret is enforced at boot, helmet, CORS, layered rate
  limits (global 300/min plus per-feature limits) and no secrets in git.
- **Gaps:** profanity filtering covers connection notes only (usernames, shade text and messages
  are unfiltered); no email verification or password reset; tokens cannot be revoked server-side;
  no admin audit log.

---

## 7. Key flows

1. **Visitor browse:** load SPA → lazy-load map chunk → `GET /events` + `GET /events/types` →
   client builds GeoJSON → Mapbox clusters → signs rendered → tap → card (directions link opens
   Google Maps, source link opens the original post).
2. **"I'm in" / Save:** not logged in → `/login?next=/` → back to map. Logged in → toggle endpoint →
   refetch → card updates.
3. **Admin publish:** admin opens `/admin` → picks type, enters times, venue, area, **typed
   longitude/latitude**, price and link → event is live immediately. Cancelling is a soft delete.
4. **People explore:** login → `/people` → choose shade → H3 clusters for viewport → zoom → tap
   person → profile → connect → (on accept) chat + social handles.
5. **Shade fill (v1):** form (Spotify autocomplete for music) or Letterboxd/Goodreads link import
   (parked) → background job builds `labelPool` and Gemini embedding.

**Planned ingestion pipeline (unbuilt):** Instagram URL/caption → Gemini structured extraction
(title, type, date/time, venue, area, price) → MapTiler geocode biased to NCR → duplicate check →
draft → admin review → publish. The Instagram bot would feed the same pipeline from a curated
account list on a BullMQ schedule.

---

## 8. External services: cost and constraint notes

| Service | Use | Constraint relevant to product decisions |
|---|---|---|
| Mapbox | Map tiles and rendering | Free up to 50k map loads/month; billed beyond. Attribution must stay visible. The whole visual identity depends on it |
| MapTiler | Geocoding | Free tier; proxied server-side |
| Google Gemini | Embeddings now; event extraction planned | Per-call cost; extraction needs human review |
| Spotify | Artist autocomplete | Most endpoints (playlists, audio features, recommendations) are blocked for new apps since late 2024, so taste import from Spotify is not possible |
| Instagram Graph API | Planned bot | Official route only (no scraping by policy). Business Discovery reads only Business/Creator accounts and needs an approved Meta app |
| AWS S3 | Avatars | Credentials missing; upload currently fails |
| Letterboxd / Goodreads / TMDb | v1 imports | Parked |

---

## 9. Development, quality and operations

- **Local setup:** start MongoDB and Redis in Docker, run the seed script (24 demo events dated to
  today, 10 demo people with 23 filled shades, demo admin and demo user), run the API, run the
  frontend. A Mapbox token is required or the map shows a "needs a key" screen.
- **Verification:** two manually run smoke scripts (the v1 one makes about 25 assertions with mocked
  services; a demo one checks events, admin edits, saves and interest). No unit or integration test
  suite, no CI and no linting.
- **Deployment:** none. No Dockerfile for the app, no environment definitions, no monitoring, logging
  pipeline or analytics.
- **Bundle:** the initial JS entry is ~162 kB gzipped; the map chunk is ~540 kB gzipped and loads
  right after, since the home page is the map.
- **Known cleanup:** an unused `d3` package, two map libraries, globe-era scratch files, the last
  `user.save()` pattern in avatar upload (fails on legacy documents) and a data backfill for old
  users.
- **Size:** at the v1 audit the code was about 3,400 lines of backend and 7,300 lines of frontend.
  v2 replaced the 3D globe with the Mapbox map and added the events, admin, saved and people pages
  on top. The codebase is small; one person with AI agents can hold all of it.

---

## 10. Technical facts that should shape product decisions

1. **Supply tooling is the cheapest high-leverage build.** The backend patterns (queues, Gemini
   client, geocoding proxy) already exist, so an LLM paste-a-link importer is a small addition. The
   admin form currently has no venue search, which makes each manual entry slow.
2. **The API only serves "today".** Showing tomorrow or the weekend needs a small backend change
   and some UI design.
3. **No shareable event URLs and no SSR.** Any growth through sharing (WhatsApp, Instagram stories)
   needs per-event pages with link previews, which ideally means server rendering or a pre-render
   service.
4. **The people layer runs on v1 infrastructure** (H3 clusters, pins, 5 shades). Moving to the v2
   design (8 shades aligned with event types, locality snapping, a fill-to-see gate) is a
   migration of real user data, not just UI. It is cheap now because there are no real users.
5. **Messaging is polling-based.** That is fine for low volume, but real-time chat would need
   websockets.
6. **Cost scales with map loads, not users.** Mapbox is the main variable cost. Everything else fits
   free tiers at small scale.
7. **AI-agent-driven development:** the codebase follows strict documented conventions and
   invariants, so adding scoped features is fast. Keeping the docs in sync with the code is the
   recurring weak point (see drift table in file 1).
