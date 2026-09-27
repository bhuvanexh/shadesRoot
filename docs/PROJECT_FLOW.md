# Shades — Project Flow & Technical Reference

> How the entire system fits together: architecture, data flows, 3rd-party API integrations,
> and the key design decisions behind each. Complement to the three primary docs
> (`PRODUCT.md`, `BACKEND_ARCHITECTURE.md`, `FRONTEND_ARCHITECTURE.md`).

---

## 1. System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                           Browser (React 19 / Vite)                │
│                                                                     │
│   Redux Persist    TanStack Query    react-globe.gl (Three.js)      │
│   (auth, UI, OB)  (server state)    (3D globe render)              │
└────────────────────────┬────────────────────────────────────────────┘
                         │ HTTPS REST (axios)
                         ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   Express API Server (Node 20+)                     │
│                                                                     │
│   auth / users / shades / globe / feed / matching / connections     │
│   messaging / moderation / geo                                      │
└──────┬─────────────────┬──────────────────┬────────────────────────┘
       │                 │                  │
   MongoDB           Redis             BullMQ Workers
(primary store)  (cache, queues,   (Letterboxd, Goodreads,
                 rate limits,       embedding-generate)
                 Spotify token)
                         │
          ┌──────────────┼─────────────────┐
          ▼              ▼                 ▼
       Spotify        Letterboxd          TMDb
    (artist search)  (RSS feed)      (genre lookup)
                         │
                    Goodreads RSS
                         │
                    Gemini Embeddings
                         │
                    MapTiler Geocoding
```

**Two server processes run independently:**
- `npm run dev` (`server.js`) — HTTP API
- `npm run worker:dev` (`worker.js`) — BullMQ background workers

Both share the same MongoDB and Redis connections. In production they run as separate containers.

---

## 2. Authentication Flow

### 2.1 Registration

```
[Browser]                          [Express]              [MongoDB]       [MapTiler]
    │                                   │                      │               │
    │  POST /auth/register              │                      │               │
    │  { email, password, username,     │                      │               │
    │    location: { lat, lng },        │                      │               │
    │    locationPlaceName }            │                      │               │
    ├──────────────────────────────────►│                      │               │
    │                                   │  bcrypt hash pwd     │               │
    │                                   │  computeAllCells     │               │
    │                                   │  (H3 res 1,3,4,5,7,9)│              │
    │                                   │  User.create()       │               │
    │                                   ├─────────────────────►│               │
    │                                   │  { user, token }     │               │
    │◄──────────────────────────────────┤                      │               │
    │  setAuth(user, token) → Redux     │                      │               │
    │  navigate('/world')               │                      │               │
```

The frontend `Register.jsx` takes coordinates from the `LocationPicker` component (which uses
MapLibre GL + MapTiler tiles for the interactive map). On pin placement, the frontend calls
`GET /geo/reverse?lng=&lat=` to resolve a human-readable place name — this proxies through
Express to MapTiler's geocoding API to keep the API key server-side.

H3 cells at all 6 resolutions are pre-computed on every user document. This denormalisaton is
what makes cluster queries fast — instead of a `$geoWithin` query per request, globe queries
filter on `h3Cells.res${resolution}` field equality.

### 2.2 Login

```
POST /auth/login { email, password }
  → User.findOne({ email })
  → bcrypt.compare(password, passwordHash)
  → User.updateOne({ $set: { lastSeenAt } })   ← NOT user.save() (see §2.3)
  → signToken({ id: user._id })
  → return { user: sanitize(user), token }
```

**Why `updateOne` and not `user.save()`:**
`save()` runs full Mongoose document validation. Users created before `locationPlaceName` became a
`required` schema field will fail validation on login. `updateOne` skips document-level validation
and writes only the specified fields — safe for partial updates on documents that may have missing
required fields.

### 2.3 JWT Token Life

- Signed with `JWT_SECRET`, 7-day expiry, HS256
- Stored by Redux Persist in `localStorage` (via `redux-persist/lib/storage`)
- Sent as `Authorization: Bearer <token>` on every request via an axios request interceptor
- Validated in `authenticate` middleware: `verifyToken` → `User.findById` → `req.user = user`
- On 401 response: axios response interceptor dispatches `logout()` and hard-redirects to `/login`
- No server-side token invalidation in v1 (client-side discard only)

### 2.4 OnboardingGate — Post-Login Redirect Logic

```
navigate('/world')           ← direct, set in Login.jsx (not '/')
     ↓
ProtectedRoute               ← checks Redux auth.token
     ↓
OnboardingGate               ← checks user.unlockedShades.length
     ├── length === 0 → <Navigate to="/onboarding" replace />
     └── length > 0  → render children (MainLayout + /world content)
```

Key: `navigate('/world')` is called directly, not `navigate('/')`. The two-hop route (`/` →
index redirect → `/world`) had a timing window where `OnboardingGate` could redirect to
`/onboarding` before Redux hydration completed.

---

## 3. Onboarding Flow

State machine lives in `onboardingSlice`. Steps:

```
identity → pickShade → fillShade → [analyzing] → [review] → complete
                            ↑
                    manual fill bypasses
                    analyzing + review
```

### 3.1 Manual Fill Path (Music, Hobbies, Mood)

```
[FillShadeStep] → submit form
                  POST /shades/:shadeId/fill
                    → Joi validate body
                    → definition.buildLabelPool(data)  → string[]
                    → definition.buildEmbeddingText(data) → string
                    → embeddingService.embed(text) → 768-dim vector
                    → UserShade.findOneAndUpdate(upsert)
                    → User.updateOne $addToSet unlockedShades
                  → dispatch setOnboardingStep('complete')
                  → CompleteStep: resetOnboarding + navigate('/world')
```

Embedding is generated synchronously in the request for manual fills — the payload is small
(~200 tokens) so Gemini's response is fast (< 500ms) and there's no need for a queue.

### 3.2 External Link Path (Cinema via Letterboxd, Books via Goodreads)

```
[FillShadeStep] → drop username/link
                  POST /shades/:shadeId/fill-from-link
                    → UserShade upsert (analysisStatus: 'pending')
                    → letterboxdFetchQueue.add('analyze', { userShadeId, url })
                    → 202 Accepted { jobId }

[AnalyzingStep] polls GET /shades/:shadeId/analysis-status every 2s
                  until analysisStatus === 'ready'

[Letterboxd Worker]
  fetchUserDiary(username)                  ← rss-parser → letterboxd.com/{username}/rss/
  extractFavorites(diary)                   ← filter rating >= 4
  tmdb.enrichFilmsWithGenres(favorites)     ← per-film genre lookup
  definition.buildLabelPool(data)
  definition.buildEmbeddingText(data)
  embeddingService.embed(text)
  UserShade.updateOne(data + labels + embedding + status:'ready')

[AnalyzingStep] detects 'ready' → dispatch setOnboardingStep('review')

[ReviewStep] shows extracted data for user to confirm/edit
  → POST /shades/:shadeId/fill (re-runs the sync manual path with confirmed data)
```

All workers must write `analysisStatus: 'failed'` before rethrowing — the frontend polls the DB
as source of truth, not BullMQ queue state.

---

## 4. The Globe — Full Data Flow

The globe is the signature feature. Its data pipeline spans 4 layers.

### 4.1 Viewport Tracking

```
react-globe.gl onZoom(pov)
  → useGlobeViewport
      throttle to 500ms window
      altitudeToZoomHysteretic(pov.altitude, prevZoom) → integer 0–5  (±8% dead-band)
      computeBbox(lat, lng, altitude, zoom) → [minLng, minLat, maxLng, maxLat]
      equality-check against last emitted (BBOX_TOL_DEG = 1.0°)
      setState only if changed
      → { zoom, bbox }
```

`onZoom` fires every 16ms (every frame). Without the throttle + equality check, every frame
would trigger a TanStack Query refetch. The altitude→zoom mapping is the key contract between
frontend and backend: altitude > 1.8 → zoom=0, < 0.12 → zoom=5. The hysteretic wrapper adds a
±8% dead-band at each boundary so camera wobble near a band edge doesn't flip the H3 resolution
back and forth (the country↔state flicker).

### 4.2 Cluster Fetch

```
useClusters({ shade, zoom, bbox })
  → TanStack Query key: ['clusters', shade, zoom, bbox?.join(',')]
  → GET /globe?shade=music&zoom=3&bbox=-10,35,40,70
  → placeholderData: keepPreviousData   ← prevents blank globe during transition (v5)
```

`placeholderData: keepPreviousData` (TanStack Query v5; the v4 `keepPreviousData: true` flag is a
no-op now) is critical: while new clusters load for the new viewport, the old cluster dots remain
visible.

### 4.3 Cluster Aggregation (Backend)

```
GET /globe?shade&zoom&bbox
  → globe.controller: validate zoom (0–5) + bbox (4 finite numbers, min < max)
  → globe.service:
      ZOOM_TO_H3[zoom] → resolution (e.g. zoom=3 → res=5)
      cellsInBoundingBox(bbox, resolution) → H3 cell IDs
        guards: malformed bbox → []; estimated cells > 20000 → []
      cache key: clusters:${shade}:${resolution}:${bboxHash}
      Redis GET → hit → return cached (TTL 5min)
      miss →
        UserShade.aggregate([
          $match: shade + embedding not null
          $lookup: users
          $unwind
          $match: h3Cells.res5 IN cellIds AND user.isActive
          $group: _id=cellId, count=$sum(1), labels=$push(labelPool[0])
          $project: count + labels (up to 20)
        ])
        for each group: cellCentroid(cellId) → { lat, lng }
        return clusters + cache in Redis
```

This design means zero per-request Mongo joins at the point layer — the H3 cell pre-computation
on the User document (done at registration and on every location update) is what makes this fast.

### 4.4 Label Shuffle

```
useClusterShuffle(clusters)
  → per-cluster timer with randomised phase offset (0–4s)
  → dwell = 8000 + (charCode(id[0]) % 5) * 1000  → 8–12s, deterministic per cluster
  → every 500ms tick: pick label slot = floor((now + phase) / dwell) % pool.length
  → shallow-equal against previous state → only setLabels when something changed
  → returns { [clusterId]: currentLabelText }
```

The randomised phase means flips across clusters never happen in sync. The deterministic dwell
(based on cluster ID) means the same cluster always uses the same dwell time, preventing
jitter when the clusters array re-renders with the same data.

### 4.5 HTML Label Rendering (In-Place DOM)

This is the trickiest part of the globe. The naive approach (put `labels` in `htmlElementsData`
deps) causes react-globe.gl to tear down and rebuild all HTML elements every 500ms. The fix:

```
htmlPointsData = useMemo(...)   ← depends only on clusters, NOT labels
htmlElementFactory = useCallback(fn, [])  ← stable reference, never recreated
  reads labelsRef.current[id]   ← always-current ref written each render
  builds DOM element once
  registers in labelRefsMap (id → element)

useEffect([labels]) → for each [id, text]: 
  el = labelRefsMap.current.get(id)
  el.querySelector('.lbl-text').textContent = text   ← in-place mutation
```

Two tracks: the element factory creates DOM nodes (runs once per cluster, when `htmlPointsData`
changes at zoom-level transitions); the `useEffect` just updates text content (runs every
shuffle tick, zero DOM rebuilding).

### 4.6 Geographic Place Labels (LOD)

```
buildPlaceLabels(zoom)                               ← globe/geoLabels.js
  band per zoom (0-1 country | 2 state+city+country | 3 state+city | 4-5 city)
  sources:
    countries ← countries-110m.json features
                name = properties.name
                CENTROID_OVERRIDES[id] || geoCentroid(f)   ← d3-geo
                rank = geoArea(f)   (biggest first)
    states    ← assets/geo/states.ne50m.json   (NE 50m admin_1, precomputed)
    cities    ← assets/geo/cities.ne50m.json    (NE 50m places, precomputed)
  → cap ~90, drop least important first → { kind, name, lat, lng, rank }[]

→ labelsData={placeLabels} + labelsTransitionDuration=400  ← cross-fades band swaps
  labelColor/labelSize per kind (country/state/city tier) from globeTokens.placeLabel
```

Centroid overrides are needed for antimeridian-spanning countries (Russia, USA, Canada,
Indonesia) where `geoCentroid` returns a point in the ocean. The NE slim assets are
regenerated by `scripts/generateGeoLabels.mjs` (provenance + ~100 KB vs ~5.6 MB raw).

### 4.6a Deep-Zoom Shade Markers

```
zoom >= 4 → htmlPointsData datum gets deep:true → htmlElementFactory builds
  buildMarkerCard()  (instead of the pill)   ← globe/layers/labelsLayer.js
  shows SHADE CONTENT ONLY (top artist/film/book/hobby/mood) from cluster labels
  scale-in via framer-motion animate(); pointer-events auto; tappable
  tap → handlePointClick(cluster):
    cluster.userId (singleton @ deep zoom only) → openProfileDrawer
    else → camera zoom-in toward centroid
```

Never renders a username or avatar — identity is revealed only by the ProfileDrawer
after a tap (PRODUCT §2.3, §8.4).

---

## 5. External API Integrations

### 5.1 Spotify

**Auth:** Client Credentials flow (no user OAuth). Token fetched via `POST /api/token` using
base64-encoded `clientId:clientSecret`. Cached in Redis for 50 minutes (token lives 60 min;
refresh early to avoid expiry during in-flight requests). On 401 from a resource call: drop
cached token, mint fresh, retry once.

**Used for:** artist autocomplete only.
- `GET /v1/search?type=artist&q=<query>&limit=10` — powers the `AutocompleteInput` in `MusicFillForm`
- Results cached in Redis: `spotify:artist-search:<lowercase q>` for 1 hour
- Returns `{ id, name, genres, image }[]` to the frontend

**Retired (2024/2026 policy):** `/v1/playlists/*`, `/v1/audio-features/*`, `/v1/recommendations`.
These now return 403 for all Client Credentials apps. The Music shade is manual-fill only.

**Data path:**
```
MusicFillForm AutocompleteInput keydown
  → GET /shades/music/search-artists?q=bon+iver
    → redis GET spotify:artist-search:bon+iver → hit → return
    → miss → spotify.searchArtists(q) → redis SET → return
  → dropdown shows artist names with genre tags
  → user selects → artistName stored in form state
  → POST /shades/music/fill { artists: ['Bon Iver', ...], genres: [...] }
```

### 5.2 Letterboxd

**No official API.** Uses public RSS feed.

```
Worker receives { userShadeId, username }
  → URL = https://letterboxd.com/${username}/rss/
  → rss-parser.parseURL(url)
      customFields: filmYear, memberRating (letterboxd: XML namespace)
  → extractFavorites: filter rating >= 4, shape to { title, year }
  → cache: redis SET letterboxd:diary:${username} 24h
  → pass favorites to TMDb enrichment (see §5.3)
  → definition.buildLabelPool({ films, ... }) → film title strings
  → embeddingService.embed(embeddingText) → 768-dim vector
  → UserShade.updateOne({ data, labelPool, embedding, analysisStatus: 'ready' })
```

Failure path: if RSS is unreachable or malformed → `UserShade.updateOne({ analysisStatus: 'failed',
analysisError: 'Letterboxd unavailable...' })` → frontend offers manual fill fallback.

### 5.3 TMDb (The Movie Database)

**Purpose:** genre enrichment. Letterboxd RSS includes film title + year but not genre. Without
TMDb the Cinema shade would have empty genres, making embedding and AI Match useless.

**Auth:** `Authorization: Bearer ${TMDB_ACCESS_TOKEN}` (the "Read Access Token" — not an API key).

```
tmdb.enrichFilmsWithGenres([{ title, year }, ...])
  → GET /genre/movie/list (one-shot, cached 30d: tmdb:genre-map)
  → for each film (parallel):
      redis GET tmdb:film:${title}:${year} → hit → skip API call
      miss → GET /search/movie?query={title}&year={year}
            → first result's genre_ids
            → map through genre-map to names
            → redis SET 30d
  → union all genres across films
  → return { films: [{title, genres}], allGenres: string[] }
```

Errors on individual films are swallowed (`found: false`) — the worker continues and the user
picks genres on the review step if any are missing.

### 5.4 Goodreads

Same RSS pattern as Letterboxd. Marked beta — Goodreads has been deprecating community APIs
since 2020. The worker expects any RSS operation to throw and has a `try/catch` that marks the
shade as `failed` with a friendly message. There's no TMDb equivalent for books.

```
GET https://www.goodreads.com/review/list_rss/{user_id}?shelf=read
  → rss-parser (book title, author, date_read, rating)
  → filter rated books → sort by date → top 20
  → labelPool: book titles
  → embeddingText: "Title • Title • Author • Genre..."
```

### 5.5 MapTiler (Geocoding + Map Tiles)

Two separate uses:

**Geocoding (server-side):** The `LocationPicker` component in the frontend does NOT call
MapTiler directly for geocoding. All geocoding requests proxy through Express:
- `GET /geo/search?q=&limit=&lng=&lat=` → MapTiler forward geocoding
- `GET /geo/reverse?lng=&lat=` → MapTiler reverse geocoding
- Rate limited: 60 req/min per user
- Forward cached: `maptiler:search:${q.lower}` for 24h
- Reverse cached: `maptiler:reverse:${lng:.3f}:${lat:.3f}` for 30d (100m precision)

**Map tiles (client-side):** MapLibre GL in `LocationPicker` fetches tile data directly from
MapTiler using `VITE_MAPTILER_API_KEY`. This is the one case where the frontend directly uses
the MapTiler key — tiles can't be proxied efficiently. Restrict by HTTP referrer in the
MapTiler dashboard for production.

**Style:** `basic-v2` — the softest MapTiler style, closest to the pastel aesthetic.

### 5.6 Google Gemini (Embeddings)

**Model:** `gemini-embedding-001` (768 dimensions).
**Auth:** API key from Google AI Studio.
**Usage:** called via `EmbeddingService` abstraction — never directly from call sites.

```
embeddingService.embed(text: string) → number[768]
  → GeminiProvider.embed(text)
      this.model.embedContent(text)
      return result.embedding.values
```

Embedding trigger points:
1. `shade.service.fillShade` — synchronous, during manual fill request
2. `embeddingGenerate.worker.js` — async, after Letterboxd/Goodreads workers complete

The abstraction (`services/embedding/index.js`) wraps `GeminiProvider` so the provider can be
swapped (e.g., to Vertex AI for the no-training contract) without touching any call sites.

**Data use:** Gemini free tier allows Google to use submitted content for model improvement.
The embedded content is shade data (artists, films, hobbies) — non-sensitive, already public
on the platform.

---

## 6. The Shade System

Shades are the core product primitive. Both frontend and backend have a registry pattern that
avoids `if (shadeId === 'music')` conditionals scattered through the codebase.

### 6.1 Backend Registry

Each shade definition (`backend/src/modules/shades/definitions/<shade>.js`) exports:

```js
{
  id: 'music',
  name: 'Music',
  hasExternalLink: false,          // Music is manual-fill only
  aiMatchEnabled: true,
  schema: Joi.object({ ... }),     // validates the fill form payload
  buildEmbeddingText(data),        // returns string to embed
  buildLabelPool(data),            // returns string[] for globe label rotation
}
```

`shade.service.fillShade` uses `shadeDefinitions[shadeId]` to get the definition —
no shade-specific code anywhere outside the definition files.

### 6.2 Frontend Registry

`shades/registry.js` maps each shade to its UI components:

```js
shadeRegistry['music'] = {
  FillForm: MusicFillForm,
  Card: MusicCard,
  hasExternalLink: false,
  accentColor: 'periwinkle',
  ...
}
```

Used by: `ShadeSwitcher`, `ProfileDrawer`, `UnlockShade`, `EditShade`, `AnalyzingStep`,
`ReviewStep`. None of these components import shade-specific UI directly.

### 6.3 Shade Data Flow

```
User fills MusicFillForm (or any shade form)
  ↓ React Hook Form + Yup validation
  ↓ useFillShade mutation
  ↓ POST /shades/music/fill { artists, songs, genres, moodDescription }
  ↓ auth.js middleware → req.user = User document
  ↓ validate.js (Joi musicSchema)
  ↓ shade.service.fillShade
     → definition.buildLabelPool(data) → ['Bon Iver', 'Mitski', ...]
     → definition.buildEmbeddingText(data) → 'Bon Iver • Mitski • indie folk • ...'
     → embeddingService.embed(text) → Float32Array[768]
     → UserShade.findOneAndUpdate({ userId, shade: 'music' }, ..., { upsert: true })
     → User.updateOne { $addToSet: { unlockedShades: 'music' } }
  ↓ 201 { shade: UserShade document }
  ↓ invalidateQueries(['my-shades'])
  ↓ dispatch updateUser({ unlockedShades: [...] })
```

After filling, the user's location H3 cells + labelPool are what the globe cluster aggregation
queries. The embedding is what AI Match queries.

---

## 7. Geospatial Architecture (H3)

Uber's H3 hexagonal hierarchical index is the foundation of the clustering system.

### 7.1 Pre-Computation at Registration

When a user registers or updates their location:
```js
computeAllCells(lat, lng) → {
  res1: '81123ffffffffff',
  res3: '8312fffffffffff',
  res4: '841273fffffffff',
  res5: '851273bffffffff',
  res7: '871273a3fffffff',
  res9: '891273a303bffff',
}
```
These are stored on the User document as `h3Cells.res1`, `h3Cells.res3`, etc. Every H3 cell
string for every active resolution is indexed.

### 7.2 Query Time

At query time the backend computes `polygonToCells(bboxPolygon, resolution)` to get the
set of H3 cells in the viewport, then runs a MongoDB `$in` query against the denormalised
`h3Cells.resN` field. This is an equality-index scan — fast, deterministic, no `$geoWithin`
needed.

### 7.3 Zoom → Resolution

| zoom | h3 res | approx cell size | scale |
|------|--------|-----------------|-------|
| 0 | 1 | ~840 cells worldwide | globe |
| 1 | 3 | ~41K cells | continent |
| 2 | 4 | large country | country |
| 3 | 5 | state level | region |
| 4 | 7 | city | city |
| 5 | 9 | locality | max zoom |

### 7.4 Cell Count Guard

`polygonToCells` crashes the WASM runtime if given a tiny resolution relative to a large bbox.
Before calling it, the service estimates: `bbox_area_deg² / H3_CELL_AREA_DEG2[resolution]`.
If the estimate exceeds 20,000 cells, it returns `[]` instead of calling polygonToCells.
This protects against clients that send mismatched (zoom, bbox) pairs.

---

## 8. AI Match Feature

### 8.1 Similarity Computation

On `POST /matching/:shadeId`:
1. Fetch caller's `UserShade` embedding (768 dims)
2. Fetch all other `UserShade` documents for the same shade where `embedding != null`
   and `userId != callerId` and user is not in caller's block list
3. Compute cosine similarity for each
4. Sort descending, return top 10

This is in-memory — no Atlas Vector Search. At MVP scale (thousands of users) a full scan
of embeddings is ~5ms. Move to Atlas Vector Search if user count exceeds ~50K.

### 8.2 Rate Limiting

Implemented via the `rateLimit` middleware with a Redis sorted set:

```
key = match_usage:${userId}:${shadeId}
window = 7 * 24 * 3600 seconds

→ ZREMRANGEBYSCORE key 0 (now - windowMs)   ← clean expired entries
→ ZCARD key                                  ← count in window
→ if count >= 5: throw 429
→ ZADD key now ${now}-${random}              ← record this use
→ EXPIRE key window                          ← TTL for cleanup
```

"Uses remaining" is exposed via `GET /matching/usage` which reads the same sorted set.
AI match usage is NOT persisted in MongoDB — Redis only.

---

## 9. State Management

### 9.1 Redux Slices (Client-Only State)

| Slice | Fields | Persisted |
|---|---|---|
| `authSlice` | `user`, `token`, `isAuthenticated` | Yes |
| `uiSlice` | `activeShade`, `viewMode`, `profileDrawer`, `shadeSwitcherOpen` | Yes |
| `onboardingSlice` | `step`, `pickedShade`, `fillMethod`, `pendingShadeId` | Yes |

Redux Persist whitelist: `['auth', 'ui', 'onboarding']` — all three slices persist.
`onboardingSlice` resets via `resetOnboarding()` dispatched in `CompleteStep`.

### 9.2 TanStack Query (Server State)

| Query Key | Staletime | Notes |
|---|---|---|
| `['shade-definitions']` | Infinity | Shade metadata doesn't change |
| `['my-shades']` | 30s | Invalidated on fill/update/delete |
| `['clusters', shade, zoom, bbox]` | 30s | `placeholderData: keepPreviousData` |
| `['shade-analysis-status', id]` | — | `refetchInterval: 2000` while pending |
| `['messages', convId]` | — | `refetchInterval: 10000` while open |
| `['matching-usage']` | 30s | — |

The 30s `staleTime` on cluster queries means panning/zooming within a viewport doesn't
re-fetch unless 30 seconds have elapsed.

### 9.3 Key Interaction Pattern

```
Button click / form submit
  → useMutation (TanStack Query)
  → axiosClient.post (with auth header from Redux)
  → onSuccess: qc.invalidateQueries([...])  ← refresh server state
              + dispatch(updateUser(...))     ← sync Redux if needed
  → TanStack Query re-fetches affected queries
  → Components re-render with fresh data
```

Redux is used for synchronous reads (`useSelector`) — no async fetches live in Redux.

---

## 10. Background Job Pipeline

### 10.1 Three Queues

| Queue | Trigger | Worker |
|---|---|---|
| `letterboxd-fetch` | `POST /shades/cinema/fill-from-link` | `letterboxdFetch.worker.js` |
| `goodreads-fetch` | `POST /shades/books/fill-from-link` | `goodreadsFetch.worker.js` |
| `embedding-generate` | Called internally by letterboxd/goodreads workers | `embeddingGenerate.worker.js` |

Music has no queue — it's manual-fill only.

### 10.2 Worker Invariants

Every worker must:
1. Register `makeWorker(name, processor)` at module scope (side-effect import in `workers/index.js`)
2. Emit 4 event listeners: `active`, `completed`, `failed`, `error`
3. Write `analysisStatus: 'failed'` to `UserShade` before rethrowing errors
4. Log entry/exit with worker name prefix

### 10.3 Job Retry

BullMQ default: 3 attempts, exponential backoff starting at 5s. Jobs that exhaust retries
remain in the failed set for 500 entries (then oldest are removed). The failed UserShade
document is the canonical signal to the frontend — it doesn't need to query BullMQ.

---

## 11. Key Data Models

### 11.1 User

```
location: { type: 'Point', coordinates: [lng, lat] }  ← GeoJSON
locationPlaceName: String (required, resolved via MapTiler)
h3Cells: { res1, res3, res4, res5, res7, res9 }       ← denormalised for fast queries
unlockedShades: ['music', 'cinema']
socialHandles: { instagram, twitter, discord, ... }    ← stripped unless connected
```

### 11.2 UserShade

```
userId + shade: unique compound index
data: Mixed   ← validated at application layer per shade definition
embedding: [Number]   ← 768 dims, null until job completes
labelPool: [String]   ← pre-extracted display labels for globe rotation
analysisStatus: 'ready' | 'pending' | 'analyzing' | 'failed'
```

One UserShade per user per shade. Upserted via `findOneAndUpdate` — safe to re-fill.

### 11.3 Connection Request

```
fromUserId + toUserId: unique compound index (prevents duplicate requests)
status: 'pending' | 'accepted' | 'declined'
```

On accept: a `Conversation` document is created with `participants: [fromUserId, toUserId]`.
Social handles become visible in each other's profile responses.

---

## 12. Rendering Stack Detail (Globe)

### 12.1 Three.js Material

```js
// Module-level — created once, never re-instantiated
const globeMaterial = new THREE.MeshPhongMaterial({
  color:     new THREE.Color('#B0B6F9'),  // periwinkle-300 (water)
  shininess: 10,
  specular:  new THREE.Color('#D0D4FF'),  // soft blue-white specular highlight
});
```

Must be module-level. If created inside `useMemo` or a render function, Three.js will
allocate a new GPU texture object on every re-render, leaking GPU memory.

### 12.2 Country Layers

Two layers on the same `countriesFeatures` data:

1. **`polygonsData`** — solid GeoJSON polygon fill (sage-300) with 3D extrusion
   (`polygonAltitude: 0.004`). Creates the continent "shelf" look.

2. **`hexPolygonsData`** — same features at H3 resolution 3, semi-transparent sage-500,
   floating slightly higher (`hexAltitude: 0.007`). Creates the faceted hex texture.

Both reference the same stable import — no re-computation on render.

`hexPolygonGeoJsonGeometry: (d) => d.geometry` is required because react-globe.gl's hex layer
expects raw GeoJSON `Geometry` objects (type + coordinates), but `countriesFeatures` contains
GeoJSON `Feature` objects with the geometry nested inside.

### 12.3 Label Pill HTML Structure

```html
<div style="...pill CSS...">
  <span style="...dot CSS with accent color..."></span>
  <span class="lbl-text">Bon Iver</span>
  <span style="...badge CSS...">42</span>
</div>
```

- Dot color = `GLOBE_TOKENS.shadeColors[activeShade]` (different per shade)
- `.lbl-text` is the only element that changes during label shuffle — mutated in-place
- Badge shows cluster count in abbreviated form (1.2k, 4m)
- `transform: translate(-50%, calc(-100% - 12px))` — fixed pixel gap positions the pill above
  the dot at any zoom level (percentage offset breaks at extreme zoom scale)

---

## 13. Security Posture

- **Passwords:** bcrypt, 10 rounds, hash stored in `passwordHash` — never returned in API responses
- **JWT:** HS256, `JWT_SECRET` from env, 7-day expiry
- **API keys:** all third-party keys are server-side only (`SPOTIFY_*`, `GEMINI_*`, `MAPTILER_*`
  for geocoding, `TMDB_*`). Only `VITE_MAPTILER_API_KEY` is in the frontend for map tiles —
  restrict by HTTP referrer in production.
- **Mongoose sanitization:** `passwordHash` and `socialHandles` are stripped from responses
  in service layer before returning to controllers
- **Social handles:** hidden from all responses unless the requester is the user or a confirmed connection
- **Block list:** enforced server-side. Blocked users cannot see blocker's dot, send connection
  requests, or message them.
- **H3 bbox guard:** malformed or oversized bboxes return empty arrays, never crash the WASM runtime
- **Rate limits:** Spotify artist search (30 req/min per user), AI Match (5 per shade per 7d),
  MapTiler geocoding (60 req/min per user), global API (300 req/min per auth user)

---

## 14. Development Setup

```
# Start API server
cd backend && npm run dev          # http://localhost:5000

# Start BullMQ workers (separate terminal)
cd backend && npm run worker:dev

# Start frontend
cd frontend && npm run dev         # http://localhost:5173

# Required services (Docker or local)
mongod                             # MongoDB localhost:27017
redis-server                       # Redis localhost:6379
```

**Environment variables required:**
- `MONGO_URI`, `REDIS_URL`, `JWT_SECRET` — infrastructure
- `GEMINI_API_KEY` — from Google AI Studio (free, no credit card)
- `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` — from developer.spotify.com
- `MAPTILER_API_KEY` — from maptiler.com (free tier, 100K req/month)
- `TMDB_ACCESS_TOKEN` — from themoviedb.org/settings/api (Read Access Token)
- `VITE_MAPTILER_API_KEY` — same MapTiler key, Vite-prefixed for frontend map tiles

Missing any `requiredEnvVars` → `config/env.js` throws on startup (fail-fast).

---

## 15. Key Files Quick Reference

| File | Purpose |
|---|---|
| `frontend/src/globe/GlobeScene.jsx` | Main globe React component — all prop wiring |
| `frontend/src/globe/layers/labelsLayer.js` | HTML pill element factory + in-place updater |
| `frontend/src/globe/geoLabels.js` | Country name label data + centroid overrides |
| `frontend/src/globe/theme/globeTokens.js` | All globe color/size tokens |
| `frontend/src/globe/hooks/useClusterShuffle.js` | Per-cluster label rotation timer |
| `frontend/src/globe/hooks/useGlobeViewport.js` | Throttled zoom/bbox tracker |
| `frontend/src/shades/registry.js` | Frontend shade → UI component map |
| `frontend/src/redux/axiosClient.js` | Auth header injection + 401 handling |
| `backend/src/modules/shades/definitions/` | Per-shade embedding + label logic |
| `backend/src/modules/globe/globe.service.js` | H3 cluster aggregation |
| `backend/src/services/geo/h3.js` | H3 cell helpers |
| `backend/src/services/external/spotify.js` | Spotify artist search |
| `backend/src/services/external/letterboxd.js` | RSS parse + favorite extraction |
| `backend/src/services/external/tmdb.js` | Film genre enrichment |
| `backend/src/services/embedding/index.js` | Embedding abstraction |
| `backend/src/workers/letterboxdFetch.worker.js` | Letterboxd → TMDb → embed pipeline |
| `backend/src/modules/auth/auth.service.js` | login (uses updateOne, not save) |
| `backend/src/constants/h3Resolutions.js` | Zoom→H3 resolution map |
