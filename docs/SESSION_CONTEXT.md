# Shades — Session Context & Decisions Log

> Running record of bugs fixed, architectural decisions made, and gotchas discovered during
> active development. **Read this before continuing work in a new session.**
>
> **v2 document. Where this doc and v1 disagree, v2 wins.** The globe-specific invariants from
> v1 are retained under §4 for historical reference. The fusion map and the October 2026
> follow-up below describe the current UI; older phase plans may describe a different pivot.

---

## 1. Live Invariants

### October 2026 follow-up: theme, guest location and people demos

- `TimeThemeProvider` in `App.jsx` owns the only theme clock and root CSS token
  writer. `useTimeTheme()` consumes that context. Automatic mode follows IST;
  `night` is the only pinned mode. Import shared theme CSS in `main.jsx` so
  direct visits to auth/profile/people pages work without first visiting home.
- The guest map requests location through a dismissible prompt. A permanent
  locate button lets visitors retry. Granted permission is reused on return;
  coordinates remain in React memory and never update a profile. The default
  nearby radius is 25 km, with a control to return to all Delhi NCR events.
- Create location markers with `setLngLat()` **before** `addTo()`. Apply a
  location received before map load on `load`, cancelling the intro camera.
- Road lights use projected major-road geometries in a decorative canvas on
  both globes. Their controller pauses and clears on movement, reduced motion
  and hidden tabs, and removes all listeners on unmount. Do not rebuild the
  globe style for a theme change. The separate MapLibre form picker may switch
  between its provider's light/dark styles; it has only a persistent DOM pin.
- Give interactive Mapbox markers `role="button"` explicitly; Mapbox otherwise
  assigns `role="img"` even to a supplied native button element.
- Local fixtures now include 10 fictional people with 23 filled shades. See
  `LOCAL_DEMO.md` for credentials and the repeatable seed/API checks.
- Mapbox's logo and attribution remain at the bottom edge. Default compact
  attribution is used automatically on small maps.

These apply to current code. Breaking one reintroduces a bug that has already been paid for.

| Rule | Reason |
|---|---|
| `User.updateOne()` not `user.save()` for partial updates | `save()` runs full-document validation, which fails for documents missing a field that later became `required`. See §2.1 |
| Navigate to a **concrete** route after login; `/` is now the public map | Avoid chains of index redirects where a guard fires before Redux hydration completes. See §2.2 |
| `JWT_SECRET` must be ≥ 32 chars and not the placeholder | Enforced at boot in `config/env.js`. A placeholder secret makes every token forgeable by anyone who has read the repo |
| Only artist search is used from Spotify | `/v1/playlists/*`, `/v1/audio-features/*` and `/v1/recommendations` are blocked for new Client Credentials apps (Nov 2024 / Feb 2026 policy). Do not restore the playlist flow without re-checking |
| `backend/` and `frontend/` are separate git repos | The root repo tracks `docs/` only and gitignores both. Committing from the root would record them as gitlinks, not files. See §5.1 |

---

## 2. Bugs Fixed (still relevant)

### 2.1 Login → 500 (`locationPlaceName` required)

**File:** `backend/src/modules/auth/auth.service.js`

`login()` called `user.save()` to stamp `lastSeenAt`. Mongoose's `save()` validates the whole
document, so users created before `locationPlaceName` became `required` threw a
`ValidationError` on every login.

**Fix:** `User.updateOne({ _id }, { $set: { lastSeenAt } })` — a surgical write with no
document-level validation. The same fix was applied to `changePassword()`.

**Still outstanding:** `uploadAvatar()` in `user.service.js` is the one remaining `user.save()`
on a User document and carries the same latent failure. Tracked in `ROADMAP.md`.

**Data backfill still not done:**
```js
db.users.updateMany(
  { locationPlaceName: { $exists: false } },
  { $set: { locationPlaceName: "Unknown location" } }
)
```
The v1 migration `001-location-overhaul.js` handles `locationLabel → locationPlaceName` but has
no branch for documents missing both. Fold this into the Phase 5 locality migration.

### 2.2 Login not redirecting

**File:** `frontend/src/pages/auth/Login.jsx`

`onSubmit` navigated to `'/'` and relied on the router's index route to issue a second
`<Navigate>`. During the intermediate frame, a guard that had not yet received fresh Redux
state could redirect elsewhere.

**Fix:** navigate directly to the destination. **In v2 that destination is `/`** — which is now
a real public route rendering the map, not a redirect hop. Honour `?next=` when present.

---

## 3. v2 Map Invariants

New rules for the Mapbox map. Most of these are things that fail *silently* or only in dev, so
they are worth knowing before writing map code.

| Rule | Reason |
|---|---|
| Create the `mapboxgl.Map` **once** per mount, and always `map.remove()` in cleanup | React StrictMode mounts twice in dev. Without cleanup you get two live WebGL contexts, doubled markers, and doubled event handlers |
| **Never rebuild the style to change theme.** Use `setPaintProperty` + `setFog` | A style rebuild drops every overlay, source and marker that was added on `load`, and flashes the canvas |
| Marker DOM is created **imperatively** and cached; React owns only the surrounding UI | Re-rendering markers per frame at 60fps is the single easiest way to make this map unusable. React owns the card, chips, dial and clock — nothing inside the canvas |
| Marker DOM calls back into React through a **stable ref**, not by re-rendering | A changing callback identity would force the marker cache to be rebuilt on every render, defeating it |
| **Invalidate cluster marker cache keys whenever the events source data changes** | Mapbox reassigns cluster ids on `setData`. A stale `c<id>` key will point at a different cluster, or at one that no longer exists |
| Layer ids in `buildStyle.js` are an API | `paint.js` addresses layers by name. Renaming a layer silently breaks theming for it — `setPaintProperty` on a missing layer is a no-op by design |
| Keep **Mapbox attribution visible** | Terms of service, not a style choice |
| Dawn/day use Pop; dusk/night share Neon tokens and map styling | The prototype's comparison switchers were temporary; no look or marker-mode controls should return |
| Scrubbing changes theme and UI tokens without rebuilding the map style | Use `setPaintProperty` + `setFog`; do not call `setStyle` |
| Clear every marker cache entry and increment `dataVersion` after source data changes | Cluster ids can be reassigned, and event signs carry time-sensitive live state |
| Debounce scrub-driven map source updates to one animation frame | The label, count and theme can update immediately while marker work remains smooth |
| Do not use a built-in Mapbox style URL | The aesthetic is minimal by subtraction. Starting from a hosted style means fighting dozens of layers we do not want |
| The `events-hit` layer must exist even though it is invisible | It is what makes Mapbox load tiles for the clustered source. Without it, `querySourceFeatures` returns nothing and no markers appear |
| Theme bands are **fixed IST hours**, never computed sunrise/sunset | `PRODUCT.md` §2.4 — this is a feel decision, and real solar times would drift the palette away from the intended mood |

---

## 4. Retired with the v1 Globe

Kept for reference only. `src/globe/` is removed; `react-globe.gl` and `three` are uninstalled.
**Do not apply these to new code** — they describe a library that is no longer a dependency.

- **`globeMaterial` had to be module-level**, not in a `useMemo` — Three.js materials leak GPU
  memory when re-instantiated.
- **`COUNTRY_PROPS` module-level** so both polygon arrays kept stable references.
- **`htmlPointsData` had to exclude `labels` from its deps.** Including them rebuilt every HTML
  element on each 500ms shuffle tick; the teardown gap was a visible flicker.
- **`htmlElementFactory` needed `[]` deps.** A changing function identity made `react-globe.gl`
  tear down all HTML nodes.
- **Label text was updated by direct DOM mutation** through a `labelRefsMap`, so the shuffle
  never rebuilt elements.
- **`transform: translate(-50%, calc(-100% - 12px))`** — a fixed pixel offset, because a
  percentage offset pushed labels off-screen at extreme zoom where CSS perspective scales
  elements up.
- `globeImageUrl={null}` with no `globeMaterial` left Three.js on its default dark material;
  WebGL canvas transparency is driver-dependent and fell back to opaque black on some systems.

The general lesson **did** survive the pivot, and is why §3 exists: in a
declarative-React-over-imperative-canvas wrapper, any prop whose identity changes per render
will thrash the underlying scene graph. That is exactly why v2 markers are imperative and
cached.

---

## 5. Pivot Notes (v1 → v2)

### 5.1 Repository layout — discovered during Phase 0

The Phase 0 prompt stated the project was not a git repository. It was **partly** wrong:
`backend/` and `frontend/` were each already independent repos.

| | Commits | Branch | Remote |
|---|---|---|---|
| root (new) | tracks `docs/` only | `pivot/ncr-events` | none |
| `backend/` | 6 pre-existing + 2 Phase 0 | `pivot/ncr-events` | none — local only |
| `frontend/` | 6 pre-existing + 1 Phase 0 | `pivot/ncr-events` | `github.com/bhuvanexh/shadesFrontend` |

Decision: keep them split. The root `.gitignore` excludes `/backend/` and `/frontend/` so git
cannot record them as gitlinks. Neither sub-repo ever tracked a real `.env`, and
`frontend/dist/` was never committed — so no secrets reached GitHub.

**Consequence:** every phase that touches both code trees needs a commit in each repo. There is
no single command that commits the whole project.

### 5.2 What v2 keeps from v1

Auth, users, connections, messaging, moderation, the geo/MapTiler proxy, the
`routes → controller → service` module pattern, the Redux + TanStack Query split, the smoke
harness, and the embedding pipeline. This is most of the backend.

### 5.3 What v2 parks

`globe`, `feed` and `matching` modules; Letterboxd / Goodreads / TMDb integrations and their
workers; the 2D map and list view on the client. All still present and functional — none being
developed. See the "Parked (v1)" headings in `BACKEND_ARCHITECTURE.md`.

### 5.4 Two shade vocabularies coexist until Phase 5

`constants/shadeCatalog.js` holds the eight v2 shades and drives everything event-related.
`shades/registry.js` still holds the five v1 shades and drives the people-side forms. They are
reconciled in Phase 5 — until then, do not assume a shade id from one exists in the other.

---

## 6. Known Gaps Carried Forward

Recorded in full, with severity, in `ROADMAP.md`. The ones most likely to bite:

- **Profanity filter covers 1 of 5 required fields.** `PRODUCT.md` §9 calls it non-negotiable
  for usernames, shade text, notes, messages and submissions; the code wires it only to
  connection notes.
- **No test suite.** `supertest` and `mongodb-memory-server` are installed and the smoke script
  works, but there is no `npm test` and no CI.
- **Avatar upload cannot work as configured.** S3 bucket and region are set while credentials
  are empty, so `getS3()` passes its own check and then fails at request time instead of
  returning the intended 503.
- **The map chunk is as heavy as the globe chunk was.** Measured in Phase 2: the lazy map
  chunk is 1,913 kB raw / **541 kB gzipped**, against `GlobeScene`'s 1,903 kB / 540 kB. Swapping
  three.js + react-globe.gl for mapbox-gl was **not** a bundle win — it is a wash. The entry
  chunk is 162 kB gzipped and contains zero mapbox code, so first paint does not pay for it,
  but `/` is the map, so a first visit downloads it immediately after. If this needs to come
  down, the lever is Mapbox's own modularity, not our code.
