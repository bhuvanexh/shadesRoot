# Phase 1 — Rewrite the docs for Shades v2 (Delhi NCR events)

You are on branch `pivot/ncr-events` in `d:\desk\SHADES` (Windows).

Shades is pivoting from a global identity-free taste globe (v1) to **a playful live map of events in
Delhi NCR, with a people layer inside each shade** (v2). The new product spec is provided as
`PRODUCT.md` (I will have placed it at `docs/PRODUCT.md`, overwriting the old one). The approved visual
prototype is at `docs/prototype/ncr-map-prototype.html`.

This phase is **documentation only. Do not change any code.**

## Read first
1. `docs/PRODUCT.md` (new v2 spec) — the source of truth.
2. `docs/prototype/ncr-map-prototype.html` — read the code to understand the map style, palettes,
   themes, sticker markers, cluster bubbles and UI chrome.
3. The existing `docs/BACKEND_ARCHITECTURE.md`, `docs/FRONTEND_ARCHITECTURE.md`,
   `docs/PROJECT_FLOW.md`, `docs/SESSION_CONTEXT.md`, `docs/PROJECT_STATE.md`.

## Tasks

1. **Archive v1**
   - Retrieve the v1 `PRODUCT.md` from git history (`git show main:docs/PRODUCT.md`) and save it as
     `docs/archive/PRODUCT_v1.md`, with one line at the top: "Archived. Superseded by docs/PRODUCT.md (v2)."
   - Copy the current `PROJECT_STATE.md` to `docs/archive/PROJECT_STATE_v1.md` the same way.

2. **Update `FRONTEND_ARCHITECTURE.md`**
   - Replace the globe sections (react-globe.gl, three.js, label shuffle, 2D map) with a **Map** section
     describing the v2 design, based on the prototype:
     - Mapbox GL JS v3 (`mapbox-gl` npm package), globe projection, **custom minimal style** built in
       code from `mapbox://mapbox.mapbox-streets-v8` (layers: land/background, parks, water, rivers,
       country borders < z7, minor roads ≥ z12, major roads ≥ z8, extruded buildings ≥ z13.5).
     - Overlays: veil (world polygon with NCR hole), dotted NCR ring, events source with
       `cluster: true` and per-shade `clusterProperties`.
     - HTML markers: event stickers, cluster bubbles, locality names, globe-level city pins; markers are
       synced to the clustered source on `render` using a keyed cache.
     - Theme system: four bands by IST hour, `data-theme` on `<html>`, CSS custom-property tokens for
       UI, a `PALETTE` object for map paint and fog, theme changes via `setPaintProperty` + `setFog`
       (never by rebuilding the style).
     - The planned module layout for Phase 2: `src/map/` (MapView, config, style/, markers/, data/),
       `src/theme/` (bands, palettes, copy, useTimeTheme hook, tokens.css),
       `src/components/map-ui/` (ClockHud, ThemeDial, ShadeChips, TimeFilter, GlobeToggle, EventCard,
       IntroOverlay), `src/constants/shadeCatalog.js` (the 8 shades) and `src/pages/home/`.
   - Update routing: `/` is the **public** map; auth routes unchanged; `/me`, `/plans`, `/connections`,
     `/conversations/*`, `/shades/:shadeId/*`, `/u/:username` stay protected. `/world` redirects to `/`.
     `OnboardingGate` no longer wraps the map.
   - Update the design system section: font Bricolage Grotesque; four theme token sets (copy the
     values from the prototype's CSS); "sticker" surface style (solid fill, 2px border, offset shadow,
     no blur); motion rules (bouncy for user actions, gentle float for stickers, all disabled under
     `prefers-reduced-motion`). Remove the pastel paper-plane rules.
   - Mark parked features (2D map, list view, AI Match UI) under a "Parked" heading.

3. **Update `BACKEND_ARCHITECTURE.md`**
   - Add a planned `events` module (routes → controller → service → model), following PRODUCT.md §6:
     model fields, the visibility rule, the duplicate check, indexes (`2dsphere` on `location`,
     compound on `status + startsAt`, and on `shade + startsAt`).
   - Add planned endpoints (design only, implemented in Phase 3–4):
     `GET /events?from&to&shade` (public), `GET /events/:id` (public), `POST /events/:id/going` and
     `DELETE /events/:id/going` (auth), `GET /me/plans` (auth), `POST /events/submissions` (auth),
     admin: `GET/POST/PATCH /admin/events`, `POST /admin/events/import` (LLM extraction).
   - Add an `admin` role on `User` and a `requireRole('admin')` middleware (design only).
   - Add a "Locality model" section: a static NCR locality list (name, centroid, district) served by the
     backend; people are stored with `localityId` instead of exact coordinates (implemented in Phase 5).
   - Mark as parked: globe H3 cluster endpoint for v1 shades, matching module, Letterboxd/Goodreads/TMDb
     workers. Keep their docs under a "Parked (v1)" heading instead of deleting them.

4. **Update `PROJECT_FLOW.md`**
   - Rewrite the system overview diagram and flows for v2: visitor browse flow, "I'm in" flow, admin
     import flow (paste link → Gemini extraction → geocode → draft → review → publish), submission flow,
     and people-layer unlock flow.
   - Keep the auth section (still accurate).

5. **Update `SESSION_CONTEXT.md`**
   - Move the globe-specific invariants (module-level `MeshPhongMaterial`, `htmlPointsData` deps,
     `htmlElementFactory` deps, label flicker fixes) under "Retired with v1 globe".
   - Keep the still-valid invariants (`User.updateOne` instead of `save()`, direct navigation after
     login, Spotify policy).
   - Add a new "v2 map invariants" section:
     - Create the Mapbox map **once** per mount; always `map.remove()` in cleanup (React StrictMode
       mounts twice in dev).
     - Never rebuild the style to change theme; use `setPaintProperty` and `setFog`.
     - Marker DOM is created imperatively, not rendered by React per frame; React owns only the
       surrounding UI (card, chips, dial, clock).
     - Cluster marker cache keys must be invalidated whenever the events source data changes, because
       cluster ids are reassigned.
     - Keep Mapbox attribution visible.

6. **Create `docs/ROADMAP.md`** with the phase table from PRODUCT.md §12 and, per phase, a
   "Done when" list of 3–6 checks.

## Do not
- Do not modify any file outside `docs/`.
- Do not invent product behaviour not in PRODUCT.md. If something is ambiguous, list it under
  "Open questions" at the end of `docs/ROADMAP.md` instead of deciding.

## Done when
- [ ] `docs/archive/` contains `PRODUCT_v1.md` and `PROJECT_STATE_v1.md`.
- [ ] No doc outside `docs/archive/` describes react-globe.gl, three.js or the 2D map as current.
- [ ] Every doc says v2 wins over v1 where they conflict.
- [ ] `docs/ROADMAP.md` exists with phases 0–6 and open questions.
- [ ] Commit: `docs: rewrite specs for v2 Delhi NCR events pivot`.

## Report back
Files changed, a 5-line summary of the new architecture, and any open questions you listed.
