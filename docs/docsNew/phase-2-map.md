# Phase 2 — New map and theme system in React (replace the globe)

You are on branch `pivot/ncr-events` in `d:\desk\SHADES` (Windows). Phases 0 and 1 are done.

## Read first
1. `docs/PRODUCT.md` — especially §2.3, §2.4, §4.1–4.4, §4.6, §10.
2. `docs/prototype/ncr-map-prototype.html` — **the approved design. Port it faithfully.** Its palettes,
   CSS tokens, custom map style, sticker/bubble markers, locality names, city pins, veil, NCR ring,
   intro and copy are all intentional.
3. `docs/FRONTEND_ARCHITECTURE.md` and the "v2 map invariants" in `docs/SESSION_CONTEXT.md`.

## Goal
Replace the react-globe.gl globe with the Mapbox map from the prototype, as a **public** home page at
`/`, using sample events on the client. No backend changes in this phase.

## Tasks

### 1. Dependencies and env
- Add `mapbox-gl@^3` to the frontend. Import `mapbox-gl/dist/mapbox-gl.css` once (in the map module).
- Read the token from `import.meta.env.VITE_MAPBOX_TOKEN`. If missing, render a friendly full-screen
  message ("Add VITE_MAPBOX_TOKEN to frontend/.env") instead of a blank page.
- Add the Google Font **Bricolage Grotesque** (weights 500, 700, 800) in `index.html`.

### 2. Folder layout
Create:
```
src/map/
  MapView.jsx              # owns the mapboxgl.Map instance; mounts overlays and markers
  config.js                # DELHI and WORLD camera presets, NCR_RING, zoom thresholds
  style/buildStyle.js      # custom minimal style from mapbox-streets-v8 (port from prototype)
  style/overlays.js        # veil, NCR ring, events source (clustered, clusterProperties per shade)
  style/paint.js           # apply a palette to all layers + setFog
  markers/stickers.js      # sticker + bubble DOM builders, keyed marker sync on 'render'
  markers/places.js        # curated NCR locality names (from prototype PLACES)
  markers/cities.js        # globe-level city pins ('live' Delhi, 'soon' others)
  data/sampleEvents.js     # the prototype's events, adapted to the PRODUCT.md §6 shape
src/theme/
  bands.js                 # IST hour → 'dawn'|'day'|'dusk'|'night' (fixed bands, PRODUCT.md §2.4)
  palettes.js              # map PALETTE per theme (port from prototype)
  copy.js                  # mood lines + intro lines per theme
  useTimeTheme.js          # hook: current theme (auto or override), updates every 30s,
                           # sets document.documentElement.dataset.theme
  tokens.css               # the four [data-theme] CSS token sets + sticker surface class
src/constants/shadeCatalog.js   # the 8 shades: id, name, emoji, colour (PRODUCT.md §2.1)
src/components/map-ui/
  ClockHud.jsx             # live IST time + mood line (top-left)
  ThemeDial.jsx            # ✨ 🌅 ☀️ 🌆 🌙 (top-right)
  ShadeChips.jsx           # Everything + 8 shades (bottom-left, horizontal scroll)
  TimeFilter.jsx           # Tonight / Tomorrow / This weekend (PRODUCT.md §4.3)
  GlobeToggle.jsx          # 🌍 / 📍 (bottom-right)
  EventCard.jsx            # PRODUCT.md §4.4; bottom sheet on mobile, floating card on desktop
  IntroOverlay.jsx         # first-visit intro line
src/pages/home/index.jsx   # composes MapView + map-ui components
```

### 3. Shade catalog (8 shades)
`src/constants/shadeCatalog.js` exports the eight shades from PRODUCT.md §2.1 with these colours:
music `#b9a8ff`, comedy `#ffb08a`, film_art `#ff9ccb`, books `#9fe0d6`, food `#ffe08a`,
move `#8ee8b0`, tech `#8fdcff`, walks `#e8c9a0`. Use it for chips, stickers, bubbles and the card.
Do **not** touch the existing v1 `src/shades/registry.js` in this phase (Phase 5 reconciles it).
Recategorise the prototype's sample events to the new ids (e.g. the book swap becomes `books`,
art events become `film_art`, the heritage walks become `walks`, fitness becomes `move`).

### 4. Sample events
`data/sampleEvents.js` exports ~30 events shaped like PRODUCT.md §6.1 (`id`, `title`, `shade`,
`description`, `startsAt`, `endsAt?`, `venueName`, `area`, `location: {type:'Point', coordinates}`,
`price`, `organiserHandle`, `sourceUrl?`). Generate `startsAt` **relative to now in IST** (today,
tomorrow, the coming weekend) so the map always has something on it. Mark the file with a comment
saying it is replaced by the events API in Phase 3.

### 5. Theme system
- `useTimeTheme()` returns `{ theme, mode, setMode }`. `mode` is `'auto'` or a theme id. Persist the
  override in the existing `uiSlice` (add `themeMode`, default `'auto'`; it's already redux-persisted).
- When `theme` changes: set `data-theme` on `<html>`, and `MapView` calls `paint(map, PALETTE[theme])`.
  **Never** rebuild or reload the style for a theme change.
- CSS transitions of ~1.2s on colour properties so theme changes feel smooth.

### 6. MapView behaviour (match the prototype)
- Create the map once in `useEffect` with a container ref; call `map.remove()` in cleanup.
- Projection `globe`; initial camera: WORLD preset on first visit (then play the intro and fly to
  DELHI), DELHI preset on later visits (localStorage flag `shades_intro_seen_v2`).
- On `load`: set fog, add overlays, add locality names and city pins, start marker sync on `render`,
  toggle locality/city visibility on `zoom` (localities from z11 to z15.5, city pins below z4.2).
- Events source data = sample events filtered by active shade and active time window. When filters
  change: `setData`, clear cluster markers from the cache, close the event card.
- Clicking a sticker opens `EventCard` via a callback prop (the marker DOM calls into React through a
  stable ref, not by re-rendering markers). Clicking a bubble zooms to its expansion zoom.
- Clicking the empty map closes the card. `Esc` closes the card.
- Keep Mapbox attribution visible.

### 7. Routing and layout
- `/` renders `pages/home` **publicly** (no `ProtectedRoute`, no `OnboardingGate`).
- `/world` redirects to `/`. After login and after registration, navigate to `/`.
- Other routes keep their current guards and layout.
- On the home page, show a small sticker-style account button just below the theme dial: "Log in" when
  logged out, the username initial when logged in (links to `/me`). Keep existing TopBar for other pages.
- Remove the 3D / 2D / List view-mode toggle from navigation. Leave `Map2DScene`, list view files and
  their routes in the codebase but unlinked (parked).
- "I'm in" on the card: if logged out, navigate to `/login?next=/` ; if logged in, show a toast
  "Plans are coming soon" (real saving is Phase 3).
- "Take me there": open `https://www.google.com/maps/dir/?api=1&destination=<lat>,<lng>` in a new tab.

### 8. Remove the globe
Only after the new home page works:
- Delete `src/globe/` and `pages/world` (the old globe page).
- Remove `react-globe.gl` and `three` from `package.json` **if nothing else imports them** (search first).
  Keep `d3-geo` if the parked 2D map still imports it.
- Remove now-unused globe clients in `src/api/` only if nothing imports them. Do not touch backend globe
  routes.

### 9. Quality floor
- Mobile first: test at 375 px width. Chips scroll horizontally; card becomes a bottom sheet; nothing
  overlaps the clock or dial.
- Keyboard: dial, chips, time filter, toggle and card buttons are real `<button>`s with visible focus.
  Stickers are buttons with `aria-label` = event title.
- `prefers-reduced-motion`: no floating stickers, no bounce, instant theme change.
- No console errors or React warnings on load, filter change, theme change and camera moves.

## Do not
- Do not change backend code.
- Do not change auth, onboarding, shades forms, connections or messaging features.
- Do not use Mapbox's Standard style or any built-in Mapbox style URL; the style is built in code.
- Do not render markers with React per frame, or re-create markers on every render.
- Do not hard-code the Mapbox token anywhere in source.

## Done when
- [ ] Visiting `/` logged out shows the map with stickers, without any login redirect.
- [ ] First visit plays the globe intro and flies to NCR; reload opens directly on NCR.
- [ ] All four themes match the prototype (switch with the dial), and Auto follows IST.
- [ ] Shade chips and time filter change the stickers; bubbles show top emojis and a count.
- [ ] Zooming out shows the veiled world with city pins; 🌍/📍 toggles work.
- [ ] Card opens from a sticker, works as a bottom sheet at 375 px.
- [ ] `react-globe.gl`/`three` removed (or a stated reason why not); `npm run build` succeeds.
- [ ] Backend smoke script still passes.
- [ ] Commit(s) on `pivot/ncr-events`, e.g. `feat(map): Mapbox map and time-of-day themes replace globe`.

## Report back
What you built, any place you deviated from the prototype and why, bundle sizes from `npm run build`,
and screenshots (or a description) of each theme at desktop and 375 px.
