# Shades — Session Context & Decisions Log

> Running record of bugs fixed, architectural decisions made, and gotchas discovered
> during active development. Read this before continuing work in a new session.

---

## 1. Bugs Fixed

### 1.1 Login → 500 Internal Server Error (`locationPlaceName` required)

**File:** `backend/src/modules/auth/auth.service.js`

**Root cause:** `login()` called `user.save()` to stamp `lastSeenAt`. Mongoose's `save()`
runs full-document validation — every `required` field is checked against the stored document.
Users created before `locationPlaceName` became a required schema field don't have that field
in MongoDB, so validation throws `ValidationError`.

**Fix:** Replaced `user.save()` with `User.updateOne({ _id: user._id }, { $set: { lastSeenAt: now } })`.
`updateOne` is a surgical write — no document-level validation. Applied the same fix to
`changePassword()` which had the identical pattern.

**Data fix needed (one-time):** Any existing user documents missing `locationPlaceName` should
be backfilled:
```js
db.users.updateMany(
  { locationPlaceName: { $exists: false } },
  { $set: { locationPlaceName: "Unknown location" } }
)
```

---

### 1.2 Login Not Redirecting to `/world`

**File:** `frontend/src/pages/auth/Login.jsx`

**Root cause:** `onSubmit` navigated to `'/'` expecting the router index route to issue a
second `<Navigate to="/world">`. The two-hop chain (`/` → render ProtectedRoute →
render OnboardingGate → render MainLayout → mount Outlet → fire index Navigate) is
fragile. During the intermediate frame at `/`, if OnboardingGate hasn't received fresh
Redux state yet it can redirect to `/onboarding` even for users who have shades.

**Fix:** Both `navigate()` calls in Login now go directly to `'/world'`. `OnboardingGate`
still acts as the safety net — if the user has no unlocked shades it redirects to
`/onboarding` regardless.

---

### 1.3 Globe Sphere (Ocean) Was Black

**File:** `frontend/src/globe/GlobeScene.jsx`, `frontend/src/globe/layers/atmosphereLayer.js`

**Root cause:** `globeImageUrl={null}` with no `globeMaterial` prop leaves Three.js using
its default dark material. `GLOBE_TOKENS.globeColor` (`#B0B6F9`, periwinkle-300) was
defined but never wired to the globe.

**Fix:** Created a module-level `THREE.MeshPhongMaterial` (must be module-level, not inside
a `useMemo` — Three.js materials leak GPU memory if re-instantiated). Passed as
`globeMaterial={globeMaterial}` to `<Globe>`.

Also changed `backgroundColor` in `ATMOSPHERE_PROPS` from `'rgba(0,0,0,0)'` to `'#F4F5FF'`
(periwinkle-50). WebGL canvas transparency is driver-dependent and falls back to opaque black
on some systems; a solid pastel colour is guaranteed safe.

---

### 1.4 Cluster Label Pills Flickering / Disappearing

**Files:** `frontend/src/globe/GlobeScene.jsx`, `frontend/src/globe/layers/labelsLayer.js`

**Root cause (flickering):** `labelProps` was built from `buildLabelsProps({ pointsData })`
where `pointsData` had `labels` in its `useMemo` deps. Every 500 ms the shuffle hook
ticked, `setLabels` fired, `pointsData` rebuilt, `htmlElementsData` got a new array
reference → `react-globe.gl` tore down **all** HTML nodes and rebuilt them. The teardown
gap was the visible flicker.

**Fix:** Introduced `htmlPointsData` — a second memo depending only on `clusters` (NOT
`labels`). `htmlElementsData` only changes at zoom-level boundaries (when clusters change),
not on every shuffle tick. Label text is updated via **direct DOM mutation**:
```js
// In-place update — no element rebuild
useEffect(() => {
  for (const [id, text] of Object.entries(labels)) {
    const el = labelRefsMap.current.get(id);
    if (el) updateTextInElement(el, text);  // mutates .lbl-text span
  }
}, [labels]);
```

**Root cause (count showing instead of text):** `htmlElementFactory` (a stable
`useCallback(fn, [])`) had no access to current labels, so it set initial `textContent`
to `String(p.count)`. The real text arrived a render cycle later.

**Fix:** Added `labelsRef = useRef({})` that is kept current (`labelsRef.current = labels`)
on every render. `htmlElementFactory` reads `labelsRef.current[id]` for initial text —
element is created with correct label immediately.

**Root cause (disappearing at max zoom):** CSS `transform: translate(-50%, -110%)` used a
percentage vertical offset. At extreme zoom levels the CSS perspective transform scales
elements to large pixel sizes; `-110%` of a large element pushes it far off screen.

**Fix:** Changed to `transform: translate(-50%, calc(-100% - 12px))` — a fixed pixel gap,
predictable at any zoom scale. Also raised `htmlAltitude` from `0.04` → `0.08`.

---

## 2. Globe Enhancements Added

### 2.1 Faceted Hex Polygon Continent Texture

**Files:** `countriesLayer.js`, `globeTokens.js`

`buildCountriesProps()` now returns both `polygonsData` (solid sage-300 base fill +
subtle borders) **and** `hexPolygonsData` (same features at H3 resolution 3, sage-500
at 50% opacity, floating 3px above). Creates the "faceted low-poly" look from PRODUCT.md §2.2.

Requires `hexPolygonGeoJsonGeometry: (d) => d.geometry` because react-globe.gl's hex layer
expects GeoJSON Geometry objects, not Feature objects.

### 2.2 Country Name Labels

**Files:** `geoLabels.js` (new), `GlobeScene.jsx`

Uses react-globe.gl's native `labelsData` layer (Three.js sprite text) for ~75 country
names. Key decisions:
- Centroids computed via `d3-geo`'s `geoCentroid()` — already a dependency
- Manual overrides for Russia, USA, Canada, Indonesia, Australia (geometric centroid
  falls in ocean or distant territory for these)
- Labels hidden when `zoom > 2` to avoid cluttering the cluster view
- Country IDs in `countries-110m.json` are ISO 3166-1 **numeric** codes (e.g. `840` for USA)
  stored as numbers — coerce to zero-padded 3-char string for the lookup map

### 2.3 Better Atmosphere

`atmosphereAltitude` raised from `0.15` → `0.22`. Globe sphere now has a faint
blue-white specular highlight (`#D0D4FF`) via `MeshPhongMaterial.specular`.

### 2.4 Redesigned Label Pills

Three-part structure: `[● shade dot]  [text span]  [count badge]`.
- Dot colour = shade accent (periwinkle for Music, coral for Cinema, sage for Books…)
- Count badge uses abbreviated notation (`1.2k`, `4m`)
- Frosted glass background: `backdrop-filter: blur(10px)` on cream-50 at 90% opacity
- `labelRefsMap` (a `useRef(new Map())`) stores `id → DOM element` for in-place updates

---

## 3. Key Architectural Invariants to Preserve

| Rule | Reason |
|---|---|
| `globeMaterial` MUST be module-level (not `useMemo`) | Three.js materials leak GPU memory if re-created |
| `COUNTRY_PROPS` is also module-level | Both polygon arrays are stable references; prevents unnecessary globe layer rebuilds |
| `htmlPointsData` must NOT include `labels` in its deps | Including them causes a full HTML element rebuild on every shuffle tick |
| `htmlElementFactory` must have `[]` deps | A changing function reference makes react-globe.gl tear down all HTML nodes |
| `User.updateOne()` not `user.save()` for partial updates | `save()` triggers full Mongoose document validation — breaks for legacy documents missing `required` fields |
| `navigate('/world')` not `navigate('/')` after login | Two-hop redirect via index route is fragile; OnboardingGate still intercepts if no shades |

---

## 4. Known Limitations / Future Work

- **State/province boundaries** — not yet implemented. Requires a separate GeoJSON file
  (e.g. Natural Earth `ne_10m_admin_1_states_provinces.json`) added to `src/assets/geo/`.
  Render via a second `polygonsData` layer or `pathsData` layer in `GlobeScene`.

- **Max-zoom label richer UI** — the current pill label is still used at zoom 5.
  A future improvement: when `zoom >= 4`, render a floating HUD card outside the globe
  canvas (fixed-position overlay) showing the cluster's full shade content.

- **Label disappearing when no backend data** — at very high zoom in sparse areas, the
  backend legitimately returns zero clusters (no users in that tiny bbox). Labels can't
  appear without cluster data. This is expected behaviour, not a bug.

- **`locationPlaceName` backfill** — any user created before the field became required
  needs a one-time backfill (see §1.1). The login no longer crashes, but `/users/me`
  may return an empty `locationPlaceName` for those users.

- **Spotify policy** — `/v1/playlists/*`, `/v1/audio-features/*`, and
  `/v1/recommendations` are blocked for new Client Credentials apps as of Nov 2024 /
  Feb 2026. Only artist search (`/v1/search?type=artist`) is used. Do not attempt to
  restore playlist URL flow without re-checking Spotify's current policy.
