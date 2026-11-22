# Shades — Roadmap

> Delivery phases for the v2 Delhi NCR events pivot, from `PRODUCT.md` §12, with concrete
> "Done when" checks per phase. Open questions are collected at the end — items where
> `PRODUCT.md` is ambiguous and a decision is needed rather than guessed.
>
> Work happens on the branch `pivot/ncr-events` in **all three** repositories (root for
> `docs/`, plus `backend/` and `frontend/`).
>
> **v2 document. Where v2 and v1 disagree, v2 wins** — `PRODUCT.md` is the source of truth and
> the v1 spec is archived at `docs/archive/PRODUCT_v1.md`.

---

## Phase 0 — Git, secrets, repo hygiene ✅ **done**

- [x] Version control in place; `pivot/ncr-events` branch exists in all three repos
- [x] No `.env`, `dist/` or `node_modules/` tracked anywhere
- [x] `JWT_SECRET` rotated to a 64-char hex value; server refuses to boot with the
      placeholder, a secret under 32 chars, or a missing one
- [x] Dead config gone: `GEOCODING_PROVIDER`, `GEOCODING_USER_AGENT`, `VITE_NOMINATIM_URL`,
      `src/utils/bbox.js`, the broken `lint` script
- [x] `VITE_MAPBOX_TOKEN` placeholder added to `frontend/.env.example`
- [x] Backend smoke script passes (25 assertions); frontend builds

**Deviation from the phase prompt:** the prompt assumed no git repository existed. In fact
`backend/` and `frontend/` were already separate repos. Resolution recorded in
`SESSION_CONTEXT.md` §5.1 — they stay split, and the root repo tracks `docs/` only.

---

## Phase 1 — Docs rewrite for v2 ✅ **done**

- [x] `docs/archive/` holds `PRODUCT_v1.md` and `PROJECT_STATE_v1.md`
- [x] `PRODUCT.md` is the v2 spec; `docs/prototype/ncr-map-prototype.html` is in place
- [x] No doc outside `docs/archive/` describes react-globe.gl, three.js or the 2D map as current
- [x] `FRONTEND_ARCHITECTURE.md` describes the Mapbox map, the four-theme system and the
      Phase 2 module layout
- [x] `BACKEND_ARCHITECTURE.md` has the planned `events` module (§21), roles (§22) and the
      locality model (§23), with v1 clustering/matching/RSS under "Parked (v1)"
- [x] `PROJECT_FLOW.md` covers the visitor, "I'm in", admin import, submission and
      people-unlock flows
- [x] `SESSION_CONTEXT.md` separates live invariants, v2 map invariants and retired globe rules
- [x] This file exists

---

## Phase 2 — New map + theme system, replacing the globe ⚙️ **built, pending visual QA**

Sample events on the client; no backend changes.

Verified mechanically:

- [x] `/` is a public route outside `ProtectedRoute` and `OnboardingGate`; `/world` redirects
      to `/`; unknown URLs go to `/` rather than `/login`
- [x] 34 sample events across all eight shades, all future-dated in IST, none malformed
- [x] Time windows correct at five clock positions including mid-weekend and the 00:00–05:00
      dead hours; `tonight.to === tomorrow.from` at every one (no unreachable gap)
- [x] All four `[data-theme]` token sets and all four map palettes reach the built CSS/JS
- [x] Layer-id contract holds: every id `paint.js` addresses is emitted by `buildStyle.js`,
      every palette defines all 11 keys, every `fog` defines all 5
- [x] `react-globe.gl` and `three` uninstalled; nothing imports them
- [x] `npm run build` succeeds; entry chunk contains zero mapbox code
- [x] Dev server serves every module in the graph, including moved and parked files, with no
      transform errors
- [x] Backend smoke script still passes 25/25

**Needs a human at a browser** — these are rendering and interaction claims that no build step
can confirm:

- [ ] Map renders with stickers, logged out, no login redirect
- [ ] First visit plays the intro and flies to NCR; reload opens directly on NCR
- [ ] All four themes match the prototype via the dial; Auto follows IST
- [ ] Chips and time filter change the stickers; bubbles show top emojis and a count
- [ ] Zooming out shows the veiled world with city pins; 🌍 / 📍 both work
- [ ] Card opens from a sticker and works as a bottom sheet at 375 px
- [ ] No console errors or React warnings on load, filter change, theme change, camera moves

**Deviation from the phase prompt:** it asked to delete `src/globe/` and `pages/world/` while
also keeping the 2D map and list view — but `ListView.jsx` lived inside
`pages/world/components/`, and `src/map2d/` imported two modules from `src/globe/`. Resolved by
moving the survivors out first: the two shared modules into `src/map2d/`, `ListView.jsx` into a
new `src/parked/`, and `ProfileBody`/`ProfileDrawer` (still live) into
`src/components/data-display/`. Then both directories were deleted. See `src/parked/README.md`.

---

## Phase 2b — Fusion map UI ⚙️ **implemented, pending visual QA**

- [x] Pop map for dawn/day; shared Neon map and UI for dusk/night
- [x] Word + time signs, live dot, group count pills, switch-on and subtle neon flicker
- [x] Vibe picker, 48-step time scrubber, scrub-driven theme and Surprise me flight
- [x] Unbounded + Fredoka typography and pitch-55 Delhi camera
- [ ] Review interactions and mobile layout in a browser with a Mapbox token

---

## Phase 3 — Events backend, public API, My plans

- [ ] `Event` model matches `PRODUCT.md` §6.1, with the three indexes from
      `BACKEND_ARCHITECTURE.md` §21.3
- [ ] The visibility rule (`published` AND not expired) lives in **one** place in the service
      layer, and expired events appear nowhere
- [ ] `GET /events?from&to&shade` and `GET /events/:id` work **without a token** and leak
      nothing user-identifying
- [ ] Seed data covers all eight shades across NCR, with times spanning today, tomorrow and
      the coming weekend
- [ ] The map reads from the API instead of `sampleEvents.js`; the three time windows resolve
      server-side in IST
- [ ] "I'm in" persists, is idempotent, updates `goingCount`, and `/plans` lists upcoming with
      past collapsed into "Been there"
- [ ] Postman collection updated in the same commit as the routes

---

## Phase 4 — Admin panel, paste-a-link import, submission form

- [ ] `role` on `User` (default `'user'`, not settable via any public endpoint) and
      `requireRole('admin')` applied to every `/admin/*` route, returning 403
- [ ] Review queue lists drafts with origin badges and duplicate warnings; publish and reject
      both work
- [ ] Pasting an Instagram URL or caption produces a draft via Gemini extraction with the venue
      geocoded through MapTiler, biased to NCR
- [ ] The duplicate check fires on same shade + ±90 min + within 300 m + similar title, and
      **flags rather than rejects**
- [ ] Public submission form works for logged-in users, rate-limited to 5/day, landing as
      `status: 'draft'`, never auto-published
- [ ] Every free-text field on the submission path passes the profanity filter

---

## Phase 5 — People layer

- [ ] Shade catalog reconciled to the eight v2 shades across backend and frontend; the v1
      five are migrated (Cinema → Film & Art; Hobbies & Travel and Mood retired)
- [ ] The eight new shade forms from `PRODUCT.md` §5 exist and each takes under a minute
- [ ] Static NCR locality list served from `GET /localities`; signup collects a locality, and a
      dropped pin snaps to the nearest one
- [ ] No endpoint returns exact coordinates for a person; dots sit at locality centroids
- [ ] Viewing a shade's people layer requires having filled that shade, enforced **server-side**
- [ ] The toggle appears only when a single shade is selected, never on "Everything"
- [ ] Migration snaps existing users to localities and folds in the outstanding
      `locationPlaceName` backfill (`SESSION_CONTEXT.md` §2.1)

---

## Phase 6 — Instagram bot

- [ ] Reads a curated list of organiser accounts through the official Graph API
      (Business Discovery) — **no scraping**
- [ ] New posts go through the same Gemini extraction into drafts, with `origin: 'bot'`
- [ ] Every bot draft passes through human review; nothing auto-publishes
- [ ] Per-account failures are isolated — one bad account does not stop the run
- [ ] Runs as a BullMQ queue on the existing worker process

---

## Carried-Forward Gaps (not phase-bound)

Found in the v1 audit (`docs/archive/PROJECT_STATE_v1.md`) and still open. These are not in any
phase prompt, so they need scheduling.

| # | Gap | Severity | Note |
|---|---|---|---|
| 1 | **Profanity filter wired to 1 of 5 required fields** — only connection notes. Messages, mood/shade text and usernames are unfiltered | **High** | `PRODUCT.md` §9 calls this non-negotiable. Phase 4 covers the submission path only; the rest still needs doing |
| 2 | **No test suite.** No `npm test`, no test files, no CI — only the manually-run smoke script | **High** | `supertest` + `mongodb-memory-server` already installed, so the groundwork exists |
| 3 | **No deployment artefacts** — no Dockerfile, compose file, CI config or process manager config | **High** | |
| 4 | **Avatar upload cannot work as configured.** Bucket and region set, credentials empty, so `getS3()` passes then fails at request time instead of returning 503 | Medium | |
| 5 | **`uploadAvatar` still uses `user.save()`** — the pattern `SESSION_CONTEXT.md` §2.1 identifies as breaking on legacy documents | Medium | One-line fix to `updateOne` |
| 6 | **No eslint.** The broken script was removed in Phase 0; a real setup was deferred | Medium | |
| 7 | **Feed loads every matching user id into memory** with no limit, then `$in`s the array | Medium | Parked with the feed module, but it returns if the list view does |
| 8 | **`frontend/tmp/geoLabels.cjs`** and `scripts/generateGeoLabels.mjs` are globe-era scratch files still in the tree | Low | Left alone in Phase 2 to keep the diff reviewable; safe to delete |
| 9 | **Two map libraries ship:** mapbox-gl (map) and maplibre-gl (signup `LocationPicker`). They never load together, but it is ~760 kB gzipped of overlapping capability | Low | Worth consolidating when Phase 5 touches signup |
| 10 | **`d3` (full package) is in `dependencies` but nothing imports it** — only `d3-geo` is used, by the parked 2D map | Low | Removable |

---

## Open Questions

Places where `PRODUCT.md` does not settle a decision. Listed rather than guessed.

### Product

1. **Time filter default.** §4.3 says "Default: Tonight between 12:00 and 05:00, otherwise
   Today (now → 05:00 next day)" — but "Tonight" and "Today" are given the *same* window
   (now → 05:00 next day), and "Today" is not one of the three chips (Tonight / Tomorrow /
   This weekend). Is "Today" a fourth chip, or just a **relabelling** of the Tonight chip
   outside late-night hours?
2. **"This weekend" mid-weekend.** The window is Fri 17:00 → Mon 05:00. If someone opens the
   app on Saturday evening, does the chip show the remainder of this weekend, or the next one?
3. **NCR containment check.** §6.1 requires an event's location to "fall inside the NCR
   boundary". Is the authority the 14-point `NCR_RING` from the prototype (a rough hand-drawn
   hull, fine for a veil but crude as a validation gate), or a real administrative boundary?
4. **Title similarity for duplicate detection.** §6.2 says "similar title" without defining it.
   Normalised exact match, trigram/Levenshtein above a threshold, or an embedding comparison?
5. **People-layer bubble at low zoom.** §4.7 groups people per locality. At world or
   country-level zoom, dozens of locality bubbles would overlap — do they cluster further, or
   does the layer simply hide below a zoom threshold?
6. **Expired events in plans.** §4.5 moves past plans to a collapsed "Been there" list. Is
   there a retention limit, or do they accumulate forever?
7. **Event edit after publish.** If an admin edits a published event's time or venue, are users
   who already said "I'm in" notified? §9 rules out notifications, which suggests silent edits —
   worth confirming that is intended.
8. **Shade for a cross-category event.** §2.2 says an event belongs to exactly one shade. A food
   walk through Old Delhi is plausibly `food` **or** `walks`. Admin judgement, or a documented
   precedence order?

### Technical

9. **`endsAt` materialisation.** The "+3h" fallback can be an `$or` in every query or a
   pre-save hook that always writes `endsAt`. The hook is simpler to query but rewrites data on
   save; the `$or` keeps data faithful but every query must remember it. Pick one and document
   it (`BACKEND_ARCHITECTURE.md` §21.2).
10. **Locality list source.** Phase 5 needs a canonical NCR locality list with stable
    centroids. The prototype has 26 hand-picked names, which is a start but not a data source.
    Where does the real list come from, and who owns updates?
11. **Admin promotion.** §22 makes `role` a manual DB operation. Acceptable for launch, but
    there is no audit trail of who promoted whom.
12. **Mapbox free tier headroom.** 50k map loads/month. One visitor session is one load; a
    reload is another. Worth deciding what happens at the cap before it arrives, not after.
