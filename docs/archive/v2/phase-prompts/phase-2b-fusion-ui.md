# Phase 2b — Restyle the map UI to the approved "fusion" design

You are on branch `pivot/ncr-events` in `d:\desk\SHADES` (Windows, PowerShell). Work only in `frontend/`
and `docs/`. **Do not touch the backend.**

## Background (read this, you have no prior context)

Shades is a web app: **a playful live map of events in Delhi NCR**. The home page `/` is a public
Mapbox GL JS v3 map (globe projection, custom minimal style built in code, no built-in Mapbox style).
Events appear as markers on the map. The whole UI re-themes by the current time in Delhi (IST).

A first version of this map already exists in `frontend/src/map/`, `frontend/src/theme/` and
`frontend/src/components/map-ui/` (emoji "sticker" markers, pastel candy palettes, shade chips,
Tonight/Tomorrow/Weekend filter). **The design has since been revised and approved.** This phase
replaces the look and the interaction model of that first version with the approved one. Read
`docs/PRODUCT.md` for the product, then do the work below.

## The approved design, in one paragraph

By day (dawn and day) the map is a crisp, bright **"Pop map"**: white land, bold flat colour blocks,
thin black roads, black-outlined sign markers with hard offset shadows. From dusk onward (dusk and
night) the same city switches to **"Neon"**: dark map with glowing roads, UI as dark neon glass, and
the same sign markers become flickering neon signs. Every marker is a **sign showing a short word plus
the start time** (e.g. `Jazz | 9pm`). Under the map there is a **vibe picker** (Chill, Loud, Hungry,
Sweaty, Curious), a **time scrubber** that slides from now to 24 h ahead (the whole city re-lights as
you drag it from day into night), and a 🎲 **Surprise me** button.

## The reference implementation (source of truth for look and behaviour)

`docs/prototype/ncr-fusion-prototype.html` is a single-file working prototype. **Open it in Chrome**
(add `?token=pk.YOUR_TOKEN` to the URL once, it is remembered) and play with it before coding: drag
the scrubber, tap the theme dial (✨ 🌅 ☀️ 🌆 🌙), pick vibes, tap signs, press 🎲, zoom in and out.
Then read its code. Port values **exactly** from these places in the prototype:

- constants: `SHADES`, `POP_FILL`, `NEON`, `NEON_UI`, `LOOKS.pop`, `VIBES`, `DELHI`, `WORLD`, `MOOD`
- CSS: everything for `.surf`, `.sign`, `.sign-wrap`, `.bunch-sign`, `.live`, `.vibes`, `.panel`,
  `.scrub`, `.dice`, `.sheet`, `.clock`, `.dial`, `.world`, `.place`, and the `[data-lit]` / `[data-look="pop"]` rules
- JS: `buildStyle`, `addOverlays`, `paintMap`, `applyTokens`, `eventEl`, `bunchEl`, `syncMarkers`,
  `refreshData`, `visible`, `surprise`, `scrubTime`, `updateScrubLabel`

**Prototype-only controls: do NOT port.** The "Daytime look" switcher (`.looks`), the "Markers" switcher
(`.mk`), and the `LOOKS.sandstone` and `LOOKS.haze` palettes were for comparing options. The decisions
are final: **Pop map for day, word + time for markers.** Hard-code them.

## Decisions that are final

| Topic | Decision |
|---|---|
| Dawn and day theme | `LOOKS.pop.dawn` and `LOOKS.pop.day` from the prototype (call it the *pop* theme family) |
| Dusk and night theme | `NEON.dusk` and `NEON.night` + `NEON_UI` (the *neon* theme family) |
| Marker content | Short word + start time. Never icon, never time-only. |
| Markers by day | Pop-style sign: `POP_FILL[shade]` background, 2px `#1b1b1f` border, 2px 2px 0 hard shadow |
| Markers after dark | Neon sign: dark box, glowing border in the shade's `glow` colour, occasional flicker |
| "Happening now" | Small pulsing red dot at the start of the sign when `startsAt <= t < endsAt` |
| Groups | Round pill with the count and the word "on" (e.g. `5 on`), no emoji stack |
| Filter | Vibe picker (single-select, tap again to clear) replaces the shade chips on the home map |
| Time | Scrubber (48 half-hour steps, now → +24 h) replaces Tonight / Tomorrow / This weekend |
| Fonts | Unbounded (display, weights 500/700/800) + Fredoka (body, 400–700). Replaces Bricolage Grotesque. |
| Camera | Default Delhi view pitch **55** (was 45). Centre, zoom, bearing unchanged. |
| Motion | Calm. No bobbing markers. Only the neon flicker, the switch-on effect and the live-dot pulse. |

## Tasks

### 1. Prepare
- Confirm `docs/prototype/ncr-fusion-prototype.html` exists. If it does not, stop and tell me.
- Read the existing `src/map/`, `src/theme/`, `src/components/map-ui/` and `src/pages/home/` first.
  Reuse structure and wiring that is still right; replace what the design changed. **Delete dead code**
  (old sticker markers, old palettes, shade chips, time filter). Do not leave unused files behind.
- Add Google Fonts **Unbounded** and **Fredoka** in `index.html`; remove Bricolage Grotesque.

### 2. Theme system (`src/theme/`)
- `bands.js`: unchanged bands (dawn 05–08, day 08–17, dusk 17–20, night 20–05 IST).
- `palettes.js`: replace with two families. `PALETTES[band]` returns the map palette (pop for
  dawn/day, neon for dusk/night) including `fog`. Export `isDark(band)` (`dusk` or `night`).
- `tokens.css` + a small `uiTokens(band)` helper: expose the UI tokens from the prototype
  (`--ui --ink --soft --pop --pop-ink --edge --shadow --landish`) and set `data-band`, `data-lit`
  (`light` | `dark`) on `<html>`. Surfaces (`.surf`) are:
  - **light:** solid fill, 2px `--ink` border, `3px 3px 0 --ink` offset shadow, 16px radius, no blur
  - **dark:** translucent neon glass, glowing `--pop` border, `backdrop-filter: blur(10px)`
- Also set the scrubber gradient variables `--g0..--g3` (pop dawn ring, pop day ring, neon dusk ring,
  neon night road) exactly as the prototype's `applyTokens` does.
- `useTimeTheme`: the effective time is **the scrubbed time when the scrubber is moved, otherwise
  now**. In `auto` mode the theme follows that effective time, so dragging the scrubber from 4 pm to
  9 pm flips day → dusk → night live. Manual dial overrides win over auto. Keep the persisted
  `themeMode` in `uiSlice`.
- Theme changes must only call `paintMap` (setPaintProperty + setFog) and swap CSS variables.
  **Never rebuild the style.** Keep the 1.1 s colour transitions on surfaces.

### 3. Map style (`src/map/style/`)
- `buildStyle.js`: add the `road-glow` layer from the prototype (blurred copy of major roads, opacity
  0 in pop themes, 0.45 in neon). Building extrusion opacity 0.9. Keep everything else as it is.
- `paint.js`: port `paintMap`, including: glow opacity by `isDark`, thinner crisper `road-major`
  width in the pop theme, `setFog`.
- Camera presets in `config.js`: `DELHI` pitch 55.

### 4. Markers (`src/map/markers/`)
Replace the sticker/bubble builders with `signs.js` (port `eventEl`, `bunchEl`, `syncMarkers`):
- Sign DOM: `<button class="sign-wrap"> <div class="sign"> [live dot] <span class="w">word</span>
  <span class="sep"></span> <span class="t">9pm</span> </div> <div class="pt"></div> </button>`.
  Anchor `bottom` for signs (the pointer tip sits on the venue), `center` for group pills.
- Time format: `9pm`, `5:30pm`, `6:15am` (no space, lower-case, minutes only when non-zero), IST.
- The word comes from the event's `shortLabel` field (see task 7). Fallback if missing: first 12
  characters of the title.
- "Live" = `startsAt <= t < endsAt` where `t` is the effective time (scrub or now). `endsAt` defaults to
  `startsAt + 3 h`. Re-evaluate live state every 2 minutes when the scrubber is at "now".
- **Switch-on animation:** newly created signs run a short flicker-on (`switchon` keyframes), staggered
  by 60 ms × (index mod 12). Neon signs also flicker occasionally (`flicker` keyframes, per-sign delay).
- Hover and "hot" (selected) state: lift 3 px and scale 1.12.
- Keep the **marker cache keyed by cluster id + a `dataVersion` counter**; bump `dataVersion` and clear
  the cache whenever source data changes (cluster ids are reassigned). Markers are created imperatively
  (DOM), **not** as React components.
- Each sign is a real `<button>` with `aria-label` like `Jazz night at Piano Man, tonight 9 pm`
  (prefix `Happening now,` when live). Group pills: `5 events here, zoom in`.

### 5. Controls (`src/components/map-ui/`)
Delete `ShadeChips.jsx` and `TimeFilter.jsx`. Add or update:
- `VibePicker.jsx`: five pill buttons from `VIBES` (move that array to `src/constants/vibes.js`;
  each vibe maps to a list of shade ids). Single-select; tapping the active vibe clears it.
  `aria-pressed` on each button.
- `TimeScrubber.jsx`: a panel with the label (`Right now` | `Tonight, 9:30 pm` | `Tomorrow, 1 am` …),
  a live count (`7 things on`, or `nothing on, try later` when 0), a range input 0–47 (30-minute
  steps, `aria-label="Slide through time"`), and 5 tick labels (`now` + four times). Gradient track
  from `--g0..--g3`. Base time = now rounded to the nearest 30 minutes, recomputed every 20 s.
- `SurpriseButton.jsx`: 🎲 next to the scrubber. Picks a random currently visible event, flies to it
  (`zoom 15, pitch 62, bearing +40, duration 2400, curve 1.8`), then opens the event card on
  `moveend`. Spin animation on press. If nothing is visible, show a toast "Nothing on at this time.
  Slide ahead?".
- Keep and restyle: `ClockHud` (Unbounded, big tabular time + mood line), `ThemeDial`
  (✨ 🌅 ☀️ 🌆 🌙, pill), `GlobeToggle` (🌍 / 📍, round, below the dial), `EventCard`, `IntroOverlay`.
- Layout (match the prototype): clock top-left, dial top-right, globe toggle below the dial, a bottom
  block centred (max-width 680 px) containing the vibe row above one panel (scrubber + dice).
  `EventCard` floats top-right under the globe toggle on desktop, and sits **above the bottom block**
  on mobile (full width minus 16 px margins). Respect `env(safe-area-inset-*)`.
- Event card content: shade emoji + `Happening now · started 8pm` or `Tonight, 9 pm`, title (Unbounded),
  venue, description, buttons **I'm in** and **Take me there** (behaviour unchanged from Phase 2).

### 6. Visibility and filtering rules
Implement as one pure function in `src/map/visibility.js` (with a few unit-style assertions in a
comment or a tiny test if the repo has a test runner), used by both the map and the dice:

```
visible(events, t, vibe) =
  events where  startsAt <= t + 2h  AND  (endsAt ?? startsAt + 3h) >= t
           and (vibe == null OR event.shade in VIBES[vibe].shades)
```
`t` is the effective time (scrub or now). Whenever `t` or `vibe` changes: `source.setData(...)`, bump
`dataVersion`, clear the marker cache, close the event card. **Debounce the scrubber's map update to
one per animation frame** (or ~100 ms) so dragging stays smooth, but update the label, the theme and
the live count immediately.

### 7. Sample data
Add `shortLabel` (≤ 12 characters) to every event in `data/sampleEvents.js`. Use these words, in the
same order as the existing events where titles match; adapt if your list differs: `Jazz`, `Indie gig`,
`Qawwali`, `Lo-fi DJ`, `Salsa`, `Disco`, `Open mic`, `Crowd work`, `Stand-up`, `Short films`,
`Life drawing`, `Art walk`, `Zines`, `Book swap`, `Silent read`, `Poetry`, `AI demos`, `Design roast`,
`Board games`, `5K run`, `Yoga`, `Night ride`, `Pickleball`, `Food walk`, `Momo crawl`, `Bake market`,
`Supper club`, `Ruins walk`, `Photo walk`, `Night walk`.
Make sure there are always events across the whole next 24 h (generate start times relative to now in
IST) so the scrubber never shows an empty map by accident.

### 8. Locality names and city pins
- Light themes: Fredoka 600, 13 px, `--ink`, soft halo in `--landish`.
- Dark themes: Unbounded 500, 10 px, uppercase, letter-spacing 0.1em, colour `--soft`.
- Visible from zoom 11 to 15.5 as before. Globe-level city pins and the veil/NCR ring use the new
  palette values. Restyle city pins with `.surf`.

### 9. Docs (small, specific edits)
Update these so they match the new design, keeping v2 as the spec:
- `docs/PRODUCT.md`
  - §2.4 Themes: dawn/day = **Pop map** (light), dusk/night = **Neon** (dark).
  - §4.2: markers are **signs** (short word + start time); groups show a count pill; "live" dot.
  - §4.3: filters are the **vibe picker** (Chill, Loud, Hungry, Sweaty, Curious → shade lists in
    `src/constants/vibes.js`) and the **time scrubber** (now → +24 h). Remove Tonight/Tomorrow/Weekend.
  - §4.4 / §4.6: add **Surprise me**.
  - §6.1: add field `shortLabel` — string, ≤ 12 chars, required for published events (admin form and
    Gemini import will fill it; fallback to truncated title).
  - §10 principle 2 and the typography line: replace stickers/Bricolage with signs, pop-by-day /
    neon-by-night, Unbounded + Fredoka.
  - §13 glossary: replace **Sticker** with **Sign**, **Bubble** with **Group pill**, add **Vibe**.
- `docs/FRONTEND_ARCHITECTURE.md`: update the Map, Theme and Design-system sections accordingly
  (two palette families, `data-lit`, `road-glow`, signs, scrubber-driven theme, vibe picker).
- `docs/SESSION_CONTEXT.md` "v2 map invariants": add — scrubbing must not rebuild the style; marker
  cache must be cleared on every data change; the scrub→map update is debounced per frame;
  prototype-only look/marker switchers must not return.

### 10. Quality floor
- Mobile first. At 375 px wide: nothing overlaps; the bottom block never covers the clock or dial;
  the event card sits above the bottom block; vibes scroll horizontally.
- **Contrast:** sign text must reach at least 4.5:1 on its fill in the pop theme. If any shade's
  `POP_FILL` fails with the dark ink, adjust that one fill slightly (keep its hue) instead of changing
  the text colour. Neon text is white on a near-black box and is fine.
- Keyboard: every control and sign is a `<button>`; the scrubber is operable with arrow keys; visible
  focus ring (`outline: 3px solid var(--pop)`).
- `prefers-reduced-motion`: no flicker, no switch-on animation, no live-dot pulse, instant theme change.
- No console errors or React warnings when: loading, dragging the scrubber across all four bands,
  switching vibes, using the dial, pressing 🎲, zooming to the world and back.
- Performance: dragging the scrubber should feel smooth with ~30 events.

## Do not
- Do not touch `backend/`, auth, onboarding, shades forms, connections, messaging or routes.
- Do not add the prototype's `.looks` or `.mk` switchers, or the Sandstone/Haze palettes.
- Do not add any new npm dependency (Mapbox GL, React, Redux and existing packages are enough).
- Do not use any built-in Mapbox style, and do not hard-code the Mapbox token.
- Do not render markers through React per frame or recreate markers on every React render.

## Done when
- [ ] Day (☀️/🌅) looks like the prototype's **Pop map**; night (🌙/🌆) looks like **Neon**; the
      theme auto-flips as you drag the scrubber from afternoon to night.
- [ ] Every marker is `word | time`; signs switch on with a flicker when data changes; live events
      show the red dot; groups show `N on`.
- [ ] Vibe picker filters events; scrubber changes the visible set, the label and the count; 🎲 flies
      to a random visible event and opens its card.
- [ ] Shade chips and Tonight/Tomorrow/Weekend filter are gone, and no dead files remain.
- [ ] Fonts are Unbounded + Fredoka; default camera pitch is 55.
- [ ] Docs updated as in task 9.
- [ ] `npm run build` passes; backend smoke script still passes; no console errors.
- [ ] Commit: `feat(map-ui): fusion design — pop by day, neon by night, word+time signs, vibes, scrubber`.

## Report back
Files added/removed/changed, anything you could not match to the prototype and why, any contrast
fixes you made, and bundle size from `npm run build`. If any instruction here conflicts with what you
find in the code, say so and explain what you did.
