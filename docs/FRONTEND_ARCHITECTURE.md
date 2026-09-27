# Shades — Frontend Architecture & Best Practices

**Framework:** React 19 (Vite)
**Language:** JavaScript / JSX only — no TypeScript
**Styling:** Tailwind CSS + CSS custom-property tokens for the four time-of-day themes
**Client state:** Redux Toolkit + Redux Persist (auth, UI prefs, theme override)
**Server state:** TanStack Query (everything fetched from the API)
**Forms:** React Hook Form + Yup
**Routing:** React Router DOM v6
**Map:** Mapbox GL JS v3 (`mapbox-gl`), globe projection, custom style built in code
**Type:** Bricolage Grotesque
**Animations:** Framer Motion + CSS transitions

> **v2 document.** Shades pivoted from a global identity-free taste globe to a playful live
> map of events in Delhi NCR. Where this doc and v1 disagree, **v2 wins**.
> Read `PRODUCT.md` first, then `docs/prototype/ncr-map-prototype.html` — that prototype is
> the approved look and feel, and this doc describes how to port it.
> Also read: `BACKEND_ARCHITECTURE.md` (API contracts) and the "v2 map invariants" in
> `SESSION_CONTEXT.md`.

---

## 1. Stack Justification

| Concern | Choice | Why |
|---|---|---|
| Framework | React 19 + Vite | Familiar, fast HMR, mature ecosystem |
| Language | JavaScript | Matches team preference; no TS overhead |
| Map | **Mapbox GL JS v3** | Globe projection, vector tiles, `fill-extrusion` buildings, clustered GeoJSON sources and HTML markers in one library. The whole aesthetic depends on restyling vector layers at runtime, which Mapbox does natively |
| Map style | **Built in code**, not a Mapbox style URL | The look is minimal by subtraction — only land, water, parks, main roads and buildings. Starting from a hosted style would mean fighting dozens of layers we do not want. See §3.2 |
| Client state | Redux Toolkit (auth, UI prefs, theme) | Persisted, globally accessible, synchronous reads |
| Server state | TanStack Query | Events, plans, profiles, conversations — all need caching, refetching and polling |
| Animation | Framer Motion for React UI; CSS transitions for theme colour fades | Theme fades are pure colour interpolation on ~12 properties; CSS does it cheaper than JS |
| Forms | React Hook Form + Yup | Performant, clean validation |
| Styling | Tailwind + CSS custom properties | Tailwind for layout and spacing; custom properties for the four themes, because a theme swap must not rebuild class names |
| Icons | Emoji, plus `lucide-react` where a glyph is needed | Emoji are the product's visual language (§5.4) |
| HTTP | axios | Familiar; interceptors for auth and 401 handling |

**Retired from v1:** `react-globe.gl`, `three`. Do not build on them.

---

## 2. Folder Structure

Sections marked **(Phase 2)** are created by the map/theme phase. Sections marked
**(parked)** remain in the tree but are not linked from navigation.

```
frontend/
├── index.html                        # Bricolage Grotesque <link> lives here
├── src/
│   ├── map/                          # (Phase 2) everything Mapbox
│   │   ├── MapView.jsx               #   owns the mapboxgl.Map instance
│   │   ├── config.js                 #   DELHI / WORLD camera presets, NCR_RING, zoom thresholds
│   │   ├── style/
│   │   │   ├── buildStyle.js         #   custom minimal style from mapbox-streets-v8
│   │   │   ├── overlays.js           #   veil, NCR ring, clustered events source
│   │   │   └── paint.js              #   apply a palette to every layer + setFog
│   │   ├── markers/
│   │   │   ├── stickers.js           #   sticker + bubble DOM builders, keyed marker sync
│   │   │   ├── places.js             #   curated NCR locality names
│   │   │   └── cities.js             #   globe-level city pins (live / soon)
│   │   └── data/
│   │       └── sampleEvents.js       #   replaced by the events API in Phase 3
│   │
│   ├── theme/                        # (Phase 2) time-of-day theming
│   │   ├── bands.js                  #   IST hour → 'dawn' | 'day' | 'dusk' | 'night'
│   │   ├── palettes.js               #   map PALETTE per theme
│   │   ├── copy.js                   #   mood lines + intro lines per theme
│   │   ├── useTimeTheme.js           #   hook: resolved theme, mode, setMode
│   │   └── tokens.css                #   the four [data-theme] token sets + .sticker surface
│   │
│   ├── components/
│   │   ├── map-ui/                   # (Phase 2) chrome that floats over the map
│   │   │   ├── ClockHud.jsx          #   live IST time + mood line (top-left)
│   │   │   ├── ThemeDial.jsx         #   ✨ 🌅 ☀️ 🌆 🌙 (top-right)
│   │   │   ├── ShadeChips.jsx        #   Everything + 8 shades (bottom-left)
│   │   │   ├── TimeFilter.jsx        #   Tonight / Tomorrow / This weekend
│   │   │   ├── GlobeToggle.jsx       #   🌍 / 📍 (bottom-right)
│   │   │   ├── EventCard.jsx         #   bottom sheet on mobile, floating card on desktop
│   │   │   └── IntroOverlay.jsx      #   first-visit intro line
│   │   ├── buttons/ data-display/ feedback/ form/ inputs/ layout/ modal/
│   │
│   ├── constants/
│   │   └── shadeCatalog.js           # (Phase 2) the 8 v2 shades — id, name, emoji, colour
│   │
│   ├── pages/
│   │   ├── home/                     # (Phase 2) public map page — composes MapView + map-ui
│   │   ├── auth/ me/ connections/ conversations/ onboarding/ profile/ shades/
│   │   └── world/                    # (removed in Phase 2 — superseded by pages/home)
│   │
│   ├── shades/                       # v1 per-shade forms/cards; reconciled in Phase 5
│   ├── api/ redux/ router/ hooks/ utils/ validation/ css/
│   ├── globe/                        # (removed in Phase 2)
│   └── map2d/                        # (parked) not in navigation
```

---

## 3. The Map

The map is the product. It replaces the v1 globe entirely: there is no separate 3D / 2D mode,
just one continuous Mapbox map from world view down to street level.

### 3.1 Instance lifecycle

`MapView.jsx` owns the single `mapboxgl.Map`. Non-negotiable rules:

- Create the map **once**, in a `useEffect` with an empty dep array, against a container ref.
- Always `map.remove()` in the cleanup function. React StrictMode mounts twice in dev; without
  cleanup you get two live WebGL contexts and doubled markers.
- The token comes from `import.meta.env.VITE_MAPBOX_TOKEN`. If it is missing, render a
  friendly full-screen message instead of a blank canvas.
- **Mapbox attribution must stay visible** — it is a term of service, not a style choice.

### 3.2 Custom style (`style/buildStyle.js`)

Built in code from a single vector source, `mapbox://mapbox.mapbox-streets-v8`. No POIs, no
road labels, no transit, no basemap place labels — we draw our own labels as HTML markers.

| Layer id | Type | Source layer | Zoom | Notes |
|---|---|---|---|---|
| `land` | background | — | all | Flat `p.land` fill |
| `park` | fill | `landuse` | all | `class` in park, grass, pitch, wood, scrub; opacity .9 |
| `water` | fill | `water` | all | |
| `river` | line | `waterway` | ≥ 8 | Width interpolates 1 → 6 across z8–14 |
| `border` | line | `admin` | < 7 | `admin_level == 0`, dashed `[2,2]`, opacity .7 |
| `road-minor` | line | `road` | ≥ 12 | secondary + tertiary |
| `road-major` | line | `road` | ≥ 8 | motorway, trunk, primary |
| `buildings` | fill-extrusion | `building` | ≥ 13.5 | `extrude == 'true'`, height × 0.7, opacity fades in z13.5 → 14.5 |

Layer **ids are an API**: `style/paint.js` addresses them by name, so renaming one breaks
theming. Keep them stable.

### 3.3 Overlays (`style/overlays.js`)

Added on the map's `load` event, in this order:

1. **Veil** — a world-spanning polygon with the NCR ring as a reversed inner hole, so
   everything outside NCR is dimmed. Inserted *below* `buildings`.
2. **NCR ring** — a dotted accent line (`line-dasharray [0.1, 2.2]`) on the NCR boundary.
3. **Events source** — a GeoJSON source with `cluster: true`, `clusterRadius: 55`,
   `clusterMaxZoom: 13`, and `clusterProperties` that count events per shade so a bubble can
   show its top shade emojis.
4. **`events-hit`** — an invisible 1px circle layer. Its only job is to make the source load
   tiles, because the visible stickers are HTML markers, not a Mapbox layer.

### 3.4 Markers (`markers/stickers.js`)

Markers are **imperative DOM**, created once and cached — never rendered by React per frame.

- Synced to the clustered source on the map's `render` event, reading
  `map.querySourceFeatures('events')`.
- Cache keys: `e<eventId>` for a single event, `c<clusterId>-<activeShade>` for a bubble.
- **Cluster ids are reassigned whenever the source data changes.** So when filters change:
  `setData`, then drop every `c…` key from the cache, then close the open card.
- Sticker DOM calls back into React through a **stable ref**, not by re-rendering markers.
- Each sticker is a real `<button>` with `aria-label` set to the event title.

Locality names (`markers/places.js`) show from z11 to z15.5. City pins (`markers/cities.js`)
hide above z4.2 — Delhi NCR is `live` and clickable, other cities are `soon`.

---

## 4. Theme System

The whole product follows the time of day **in Delhi (IST)**, using fixed bands. These are
for feel — do not compute real sunrise/sunset.

| Theme | IST hours | Mood line | Intro line |
|---|---|---|---|
| `dawn` | 05:00–07:59 | chai o'clock | Morning, Delhi. |
| `day` | 08:00–16:59 | out and about | Delhi's up to something. |
| `dusk` | 17:00–19:59 | golden hour | Plans tonight? |
| `night` | 20:00–04:59 | after dark | Delhi's still awake. |

### 4.1 How a theme is applied

Two halves, and they must not be confused:

- **UI colours** → CSS custom properties, swapped by setting `data-theme` on
  `<html>` (`document.documentElement.dataset.theme`). Defined in `theme/tokens.css`.
- **Map colours** → a `PALETTE` object in `theme/palettes.js`, applied by
  `paint(map, PALETTE[theme])`, which calls `setPaintProperty` per layer plus `setFog`.

> **Never rebuild or reload the style to change theme.** A style rebuild drops every overlay,
> source and marker, and flashes the canvas. `setPaintProperty` + `setFog` is the only path.

`useTimeTheme()` returns `{ theme, mode, setMode }`. `mode` is `'auto'` or a theme id; it
persists in `uiSlice.themeMode` (already redux-persisted). The hook re-checks the band on an
interval so the theme rolls over without a reload, and writes `data-theme` as a side effect.

Colour properties carry a ~1.2s CSS transition so a rollover feels like dusk falling rather
than a hard cut.

### 4.2 UI tokens (`theme/tokens.css`)

Ported verbatim from the prototype. Six tokens per theme:

| Token | Role |
|---|---|
| `--ui` | Surface fill of cards, chips, dial |
| `--ink` | Primary text |
| `--soft` | Secondary text |
| `--pop` | Accent: active chip, mood line, ring, focus outline |
| `--pop-ink` | Text on top of `--pop` |
| `--edge` | Border + offset-shadow colour |

```css
[data-theme="dawn"]  { --ui:#fff6f1; --ink:#4a2438; --soft:#a0677f; --pop:#ff5c8a; --pop-ink:#fff;    --edge:#ffd0dc; }
[data-theme="day"]   { --ui:#ffffff; --ink:#1d2a4a; --soft:#6a7898; --pop:#3d7bff; --pop-ink:#fff;    --edge:#d6e4ff; }
[data-theme="dusk"]  { --ui:#3a2656; --ink:#fff0e6; --soft:#d7b9d9; --pop:#ffa24c; --pop-ink:#3a1a00; --edge:#6a4a8a; }
[data-theme="night"] { --ui:#141c3f; --ink:#eef1ff; --soft:#8f9ac8; --pop:#ffd166; --pop-ink:#2a1d00; --edge:#2c3870; }
```

### 4.3 Map palettes (`theme/palettes.js`)

Each theme supplies `land`, `water`, `park`, `road`, `roadMinor`, `building`, `border`,
`veil`, `veilOp`, `ring`, and a `fog` object (`color`, `high-color`, `space-color`,
`horizon-blend`, `star-intensity`). Stars are visible at night (`.8`) and faintly at dusk
(`.25`); zero by day. Exact values are in the prototype — port them unchanged.

---

## 5. Design System

### 5.1 Typography

**Bricolage Grotesque** for all UI, weights 500 / 700 / 800, loaded from Google Fonts in
`index.html`. Headings are tight: `letter-spacing: -0.02em` to `-0.04em`, `line-height`
around 0.9–1.05. Numerals in the clock use `font-variant-numeric: tabular-nums` so the time
does not jitter as digits change.

### 5.2 The "sticker" surface

One surface style, used by every floating element:

```css
.card {
  background: var(--ui);
  color: var(--ink);
  border: 2px solid var(--edge);
  box-shadow: 0 4px 0 var(--edge);   /* solid offset, NOT a blur */
}
```

Solid fill, 2px border, hard offset shadow, generous radius (22–26px on cards, 999px on
pills). **No backdrop blur, no glassmorphism, no gradients on surfaces.** Several elements
sit at a slight rotation (the clock at `-2deg`, stickers at a per-event pseudo-random angle
between −10° and +10°) so the screen feels hand-placed.

### 5.3 Shade colours

Stickers, chips, bubbles and the card badge all take their colour from one catalog
(`constants/shadeCatalog.js`):

| id | Name | Emoji | Colour |
|---|---|---|---|
| `music` | Music | 🎸 | `#b9a8ff` |
| `comedy` | Comedy | 🎤 | `#ffb08a` |
| `film_art` | Film & Art | 🎨 | `#ff9ccb` |
| `books` | Books | 📚 | `#9fe0d6` |
| `food` | Food | 🍜 | `#ffe08a` |
| `move` | Move | 🏃 | `#8ee8b0` |
| `tech` | Tech | 💻 | `#8fdcff` |
| `walks` | Walks | 🏛️ | `#e8c9a0` |

### 5.4 Tone rules

These **replace** the v1 pastel paper-plane rules, which are retired.

- Emoji are the visual language. Use them in stickers, chips and the dial.
- Copy is light and a little cheeky — "chai o'clock", "Delhi's still awake."
- Chunky and solid over soft and blurred.
- Still no urgent reds for non-error states, and still no toast spam.

### 5.5 Motion

| Kind | Easing | Where |
|---|---|---|
| Bouncy | `cubic-bezier(.34,1.56,.64,1)` | Anything responding to a tap — chips, dial, card entry, bubble hover |
| Gentle | `cubic-bezier(.2,.8,.2,1)` | Colour fades, opacity, camera-adjacent UI |
| Float | 3.6s `ease-in-out` loop, ±4px, per-sticker delay offset | Event stickers idling |

Under `prefers-reduced-motion: reduce`, **all** of it stops: no floating, no bounce, theme
changes apply instantly.

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; transition-duration: .01s !important; }
}
```

---

## 6. State Management

| State type | Tool | Examples |
|---|---|---|
| Synchronous, persisted, global | **Redux Toolkit + Redux Persist** | Auth token, current user, active shade, `themeMode`, drawer state |
| Async, server-derived, cached | **TanStack Query** | Events, plans, profiles, conversations, messages, connection requests |

Persist whitelist: `['auth', 'ui', 'onboarding']`.

`uiSlice` for v2:

```js
const initialState = {
  activeShade: null,                    // null = "Everything"
  themeMode: 'auto',                    // 'auto' | 'dawn' | 'day' | 'dusk' | 'night'
  profileDrawer: { open: false, userId: null },
};
```

The v1 `viewMode` ('3d' | '2d' | 'list') is retired — there is one map. Filter state that
only the map page cares about (active time window, open event) is local React state, not
Redux.

---

## 7. API Layer

Unchanged from v1 and still correct.

- `redux/axiosClient.js` injects `Authorization: Bearer <token>` on every request and, on any
  401, dispatches `logout()` and redirects to `/login`.
- One file per resource in `src/api/`, each exporting TanStack Query hooks.
- `keepPreviousData` on paginated and viewport-driven queries to avoid flicker.
- Polling via `refetchInterval`: messages 10s, conversations 15s.

Phase 3 adds `api/events.js` (public event list + detail) and `api/plans.js`.

---

## 8. Routing & Guards

The home map is **public**. This is the biggest routing change in v2: browsing events never
requires login, so `/` sits outside both `ProtectedRoute` and `OnboardingGate`.

| Path | Guard | Notes |
|---|---|---|
| `/` | **none — public** | The map. `pages/home` |
| `/login`, `/register` | none | Accept `?next=` and return there after auth |
| `/world` | — | **Redirects to `/`** |
| `/me`, `/me/settings` | protected | |
| `/plans` | protected | Phase 3 |
| `/connections`, `/conversations`, `/conversations/:id` | protected | |
| `/shades/:shadeId/unlock`, `/shades/:shadeId/edit` | protected | |
| `/u/:username` | protected | |

- `OnboardingGate` **no longer wraps the map**. No shade is required at signup in v2, so it
  cannot gate the home page.
- After login and after registration, navigate to `/` (or `?next=`), never to `/world`.
- On the home page, a small sticker-style account button sits just below the theme dial:
  "Log in" when logged out, the username's initial when logged in (links to `/me`). The
  existing `TopBar` stays on the other routes.
- The 3D / 2D / List view-mode toggle is **removed from navigation**.

---

## 9. Shades

Two shade concepts coexist until Phase 5 reconciles them:

- **`constants/shadeCatalog.js`** (Phase 2) — the eight v2 shades. Used for event stickers,
  chips, bubbles and the event card. Data only: id, name, emoji, colour.
- **`shades/registry.js`** (v1) — the five v1 shades with their fill forms, cards and icons,
  used by the people-side flows. Untouched in Phase 2.

Adding a ninth shade must be a data change in the catalog, not a rewrite. Never hardcode a
shade id in a conditional outside these two modules.

---

## 10. Forms

React Hook Form + Yup via `@hookform/resolvers`, `mode: 'onChange'`, submit buttons
`disabled={!isValid || isSubmitting}`. Schemas live in `src/validation/`. Unchanged from v1.

---

## 11. Layout

The map page is full-bleed with floating chrome — no sidebar, no solid header.

```
┌──────────────────────────────────────────────────────────┐
│ ┌────────────┐                          ┌──────────────┐ │
│ │ ClockHud   │                          │  ThemeDial   │ │
│ │ 9:42 pm    │                          │ ✨🌅☀️🌆🌙 │ │
│ │ after dark │                          ├──────────────┤ │
│ └────────────┘                          │   Log in     │ │
│                                          └──────────────┘ │
│                    🎸        🍜                           │
│              THE  MAP   🎤        📚                      │
│                   🏛️        [🎸🎤 12]                    │
│                                       ┌─────────────────┐ │
│                                       │   EventCard     │ │
│ ┌──────────────────────────────┐      │  (desktop:      │ │
│ │ TimeFilter: Tonight ▸        │      │   floating)     │ │
│ ├──────────────────────────────┤ ┌──┐ └─────────────────┘ │
│ │ 🎉 Everything 🎸 Music 🎤 … │ │🌍│                      │
│ └──────────────────────────────┘ └──┘                     │
└──────────────────────────────────────────────────────────┘
```

At 375px: chips scroll horizontally, the card becomes a full-width bottom sheet, and nothing
overlaps the clock or the dial. Respect `env(safe-area-inset-*)` on all four edges.

---

## 12. Performance Rules

- Lazy-load every route via `React.lazy`. `src/map/` is heavy — it must be in its own chunk.
- Markers are imperative DOM, cached by key. Never re-create them on a React render.
- Theme changes go through `setPaintProperty` / `setFog`, never a style rebuild.
- `useMemo` for derived state; `useCallback` only for callbacks passed to memoised children.
- `keepPreviousData` on event queries so filter changes don't blank the map.
- Debounce viewport-driven fetches; throttle scroll handlers via rAF.
- Never import GeoJSON inside a render body — top-level imports only.

### Measured bundle (end of Phase 2)

| Chunk | Raw | Gzip | Loaded |
|---|---|---|---|
| map (mapbox-gl + `src/map/`) | 1,913 kB | **541 kB** | lazily, with `/` |
| `LocationPicker` (MapLibre GL) | 807 kB | 220 kB | lazily, on signup |
| entry / vendor | 502 kB | 163 kB | eagerly |

The entry chunk contains **zero** mapbox code — verified against the built output, not assumed
— so first paint does not pay for the map. But `/` *is* the map, so a first visit fetches it
immediately after.

Worth being honest about: mapbox-gl costs almost exactly what three.js + react-globe.gl did
(541 kB vs 540 kB gzipped). **The pivot did not buy a smaller bundle.** If this needs to come
down, the lever is Mapbox's own modularity, not our code.

Two heavy map libraries now ship: mapbox-gl for the map, maplibre-gl for the signup
`LocationPicker`. They never load together, but consolidating onto one is worth considering
when Phase 5 touches signup.

---

## 13. Core Coding Rules

### DO

- New routes → `src/pages/<feature>/`, route-local components in its `components/`
- Shared UI → `src/components/`; map chrome → `src/components/map-ui/`
- All Mapbox code → `src/map/`; all theming → `src/theme/`
- API calls → `src/api/<resource>.js` as TanStack Query hooks
- Client state → a slice in `src/redux/slices/`
- Reuse an existing component before writing a new one
- Real `<button>` elements with visible focus for every control
- `aria-label` on emoji-only controls (stickers, dial, globe toggle)

### DO NOT

- Do not use a built-in Mapbox style URL — the style is built in code
- Do not rebuild the style to change theme
- Do not render markers with React per frame, or re-create them every render
- Do not hard-code the Mapbox token anywhere in source
- Do not put API logic in components
- Do not use Redux for server state
- Do not use TypeScript
- Do not hardcode shade ids in conditionals outside the catalog/registry
- Do not build on `react-globe.gl` or `three` — both are removed
- Do not add exclamation marks or urgent reds to non-error copy

### Naming

| Item | Convention | Example |
|---|---|---|
| Components | PascalCase | `EventCard.jsx`, `ThemeDial.jsx` |
| Hooks | camelCase + `use` | `useTimeTheme.js` |
| Non-React modules | camelCase | `buildStyle.js`, `sampleEvents.js` |
| Route paths | kebab-case | `/conversations/:id` |

---

## 14. Environment Variables

```
VITE_API_URL=http://localhost:5000/api/v1
VITE_MAPBOX_TOKEN=                    # public Mapbox token (pk.…), restrict by URL
VITE_MAPTILER_API_KEY=                # MapLibre tiles in the LocationPicker
VITE_S3_PUBLIC_BASE=
```

All must be `VITE_`-prefixed. Access via `import.meta.env.VITE_*`. Never commit a real token;
`.env` is gitignored and `.env.example` carries placeholders only.

---

## 15. Packages

**Added in v2:** `mapbox-gl@^3` (import `mapbox-gl/dist/mapbox-gl.css` once, inside the map
module).

**Removed in v2:** `react-globe.gl`, `three`.

**Retained:** `@reduxjs/toolkit`, `react-redux`, `redux-persist`, `@tanstack/react-query`,
`axios`, `react-hook-form`, `yup`, `@hookform/resolvers`, `framer-motion`, `react-router-dom`,
`react-hot-toast`, `clsx`, `lucide-react`, `tailwindcss`, `maplibre-gl` (LocationPicker),
`d3-geo` + `topojson-client` (still imported by the parked 2D map).

---

## 16. Scripts

```bash
npm run dev       # vite dev server on :5173
npm run build     # production build
npm run preview   # serve the build locally
```

There is no `lint` script — the v1 one called an eslint that was never installed. A real lint
setup is a later phase.

---

## 17. Parked

Present in the codebase, not in navigation, not being developed:

- **2D map view** (`src/map2d/`) — superseded by one continuous Mapbox map. Self-contained
  after Phase 2: `geoData.js` and `useClusterShuffle.js` moved in from the deleted
  `src/globe/`, so nothing here points at removed code.
- **List view** (`src/parked/ListView.jsx`) — may return as an events list. Moved out of
  `pages/world/components/` before that directory was deleted. See `src/parked/README.md`.
- **AI Match UI** (`pages/matching/`) — matching is parked backend-side too. Route exists,
  nothing links to it.

**Removed outright in Phase 2:** `src/globe/`, `pages/world/`, `src/utils/globeMath.js`,
`src/hooks/useViewMode.js`, and the `viewMode` slice state — all orphaned once the globe went.

**Moved, and still live:** `ProfileBody.jsx` and `ProfileDrawer.jsx` came out of
`pages/world/components/` into `src/components/data-display/`. `ProfileBody` is used by
`pages/profile/PublicProfile.jsx`; `ProfileDrawer` is what Phase 5's people layer will reuse.
