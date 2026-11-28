# Handoff: where Shades v3 stands (written 2026-11-29)

A temporary note so a fresh session can pick up without the old chat. Read this after
`docs/v3/AGENT_RULES.md` and the spec. Safe to delete once Phase 12 is underway.

---

## 1. How we work (standing instructions from the owner)

- **Never push.** The owner pushes and manages remotes.
- **Plan, then wait.** For each phase, post a plan with questions (recommended default first) and wait
  for approval. "In case of any doubts or confusions or questions, ask before changes."
- **Test in proportion.** Small UI or text tweaks get unit tests, lint and one quick browser check,
  not long regression runs. Map, sockets, auth and data-model changes deserve more.
- Commits: `phase-N: …`, ending with the `Co-Authored-By` line the session asks for. Nothing left
  uncommitted at the end of a phase. Update spec §20/§21, DECISIONS, CHANGELOG and NOTICED each phase.
- Three repos: root (docs), `backend/`, `frontend/`. Phase branches `v3-phase-N-<slug>` from `v3`,
  fast-forwarded into `v3` after the owner approves the report.
- Never migrate or seed the Atlas `MONGO_URI` in `backend/.env`. Local dev uses Docker Mongo
  (`npm run dev:local` → `mongodb://127.0.0.1:27017/shades`). No secrets in git; new env vars go in
  `.env.example`.

## 2. Practical notes for the agent

- The owner usually has their own stack running on ports 27017 / 5000 / 5173. Don't touch it.
  For checks, use separate ports:
  - Throwaway mongod on **27019**:
    `backend/node_modules/.cache/mongodb-memory-server/mongod-x64-win32-8.2.6.exe --port 27019 --dbpath <dir>`
  - API on **5001**:
    `MONGO_LOCAL_URI=mongodb://127.0.0.1:27019/shades PORT=5001 CORS_ORIGIN=http://localhost:5174 GOOGLE_AUTH_MOCK=true node local-dev.js`
  - Vite on **5174**: `VITE_API_URL=http://localhost:5001/api/v1 npx vite --port 5174 --strictPort`
  - Stop them afterwards (by port only).
- Browser checks: Playwright from the npx cache (`…/npm-cache/_npx/ac56acf9ae97d38a/node_modules/playwright`)
  with `--use-angle=swiftshader`. The intro "seen" key is **`shades_intro_seen_v4`**. Playwright
  won't tap `aria-disabled` items without `force`. Headless screenshots don't paint scrollbars.
- Shell gotcha: Bash heredocs and `node -e` strings mangle backticks, `${…}` and `\` (template
  literals, regexes, `$set`). Write scripts or files with the Write tool instead, or use small
  `ed`-style replace scripts kept in a scratch folder.
- Guest sign-ups are rate-limited (about 10 per window per IP). Repeated test runs exhaust it, so
  restart the test API to reset.
- Full backend runs have one timing-sensitive card test (4 s limit) that can fail when the machine
  is busy. It passes alone.

## 3. State right now

- **`v3` includes Phases 0–11** (merged 2026-11-29, not pushed). All three repos are clean, on `v3`.
- Last check: backend 298 tests and lint pass; frontend 174 tests, lint and build pass. Initial JS is
  166 kB gzipped (budget 200 kB).
- Commit `602d44d` (frontend) mixes my scrollbar/group-tab change with another session's
  "Quiet here" recenter pill. The owner didn't ask to split it, so it was left as is.

### What Phases 10–11 delivered (short)

- **Phase 10 (UX pass):**
  - Owner's avatar images, demo events kept current, clearer icons, bigger dot hit areas, tappable
    usernames, compact Mapbox attribution.
  - Desktop panel backdrop, motion pass, "interlinked" toast voice.
  - Amber place names, faded "coming soon" items with a hint.
  - People lists follow the shade chip (rotating one-line rows from `/people/picks`), "☰ N here"
    list (In view / Near me) with search, clusters that merge into regions and then Delhi NCR,
    major place names shown with the dots.
  - /b/ chat restyle; event card redesign; HUD "N anons putting Delhi on the map".
  - `seed:load` makes 1,200 users with realistic names.
- **Phase 11 (events overhaul):**
  - Calm bottom dock (dice, count, Plans) and a Plans panel: When pill with counts, Filters button
    for kind/price/time, Popular sort, groups.
  - Near me that frames you and lists by distance; same-place signs.
  - Full event page `/e/:id` (share, save, add to calendar); organising groups (`/g/:slug`, admin tab,
    suggested with submissions).
  - Plans on profiles (Shades | Events toggle: Going, Interested = saves, Been to); kinds instead of
    shade chips in Events; intro on first switch to People for link visitors.
  - Other sessions also changed: theme reduced to Day/Night (Night default), richer person preview
    with a stranger-safety note, account page tidy-up.

## 4. Open items the owner should know about

- **Run on your local DB:** `cd backend && npm run seed:load`. It replaces the 2,000 `load_` users with
  1,200 realistic ones; the agent was blocked from doing it because it deletes data.
- From `docs/v3/NOTICED.md`:
  - N59: MapTiler key rejected (venue search).
  - N63: migration 006 not yet run on local Docker.
  - N66: Umami not set up.
  - N67: frame rates need a real-device check.
  - N19: admin promote in production.
  - N78: follow groups (later).
  - N79: a suggested group can stay pending if the admin switches the group on approval.
  - N80: no analytics for the new events panels.
  - N81: no demo data for "Popular".
- **Deployment (deferred, decided direction):** Oracle Cloud Always Free VM running Docker Compose
  (API serving the frontend, worker, Redis) behind Cloudflare, with Atlas M0. Render free was ruled
  out: one always-on service eats the 750 free hours, there's no free background worker, and its
  free Redis is 25 MB with no persistence.

## 5. Next: Phase 12 — shades and the music catalogue (owner agreed in principle; plan not yet approved)

Write a plan from this and wait for approval before building.

### 12.1 Share card: no location
- Remove the locality text and the lit area from the shade card. Keep a plain, unlit NCR outline (or
  none; ask).

### 12.2 Rarity line
- **70% or more:** "Rarer than 84% of Delhi", as now.
- **Otherwise, the rarest pick:** "Only 4 people in Delhi have *Masaan* in their list", using the
  existing "only N" count.
- **Otherwise:** "Founding dot #23" / "One of the first N dots in Delhi".

### 12.3 Images for items (owner: don't worry about licensing or faces; never on the globe)
- **Albums:** Cover Art Archive by MusicBrainz release-group id (`/release-group/{mbid}/front-250`),
  checked once on import and stored as a URL.
- **Songs:** their album's cover.
- **Films:** TMDb posters (already). **Books:** Open Library covers (already).
- **Artists, directors, authors:** name only, no image and no tile (owner's call; skip artist images
  for now). Keep rows aligned so mixed lists look intentional.
- **Where:** profile lists and the globe's person preview, not map labels or pills.
- **Open question:** should share cards now show covers too? The owner said "just show it" about
  licensing; confirm whether that includes cards.

### 12.4 Music search: our own popular index + quiet fallback (the core flow)
- **Local index** of popular artists, albums and songs keyed by MusicBrainz ids, ranked by
  ListenBrainz popularity (same ids). Seed with a resumable background importer (slow, MusicBrainz is
  about 1 request/s), aiming at around 100k items. Store image URLs per 12.3.
  - **Verify first:** ListenBrainz popularity and sitewide-stats endpoints and their limits (sitewide
    paths were seen only in a third-party wrapper).
- **Search:** word-prefix keys ("r", "ra", "rad"… for each word of title and artist) in one indexed
  field. Results come back most-picked on Shades first, then by popularity, in well under 50 ms. No new
  service. Atlas Search (autocomplete, typo tolerance) is a later option; local Docker would need the
  Atlas-local image. Popular queries stay cached in Redis.
- **Picker UX:** looks like a normal text box with suggestions.
  - "Popular on Shades" before typing; instant local results while typing.
  - Live MusicBrainz fills in below only when local finds fewer than about 3 good matches. If it
    fails or times out (about 2.5 s), it's silent: no toast, no error.
  - Always a "Use "what you typed"" row; Enter saves the text.
- **Typed (unverified) items:**
  - Stronger normalising: case, accents, punctuation, a leading "the", "feat.", "(Remastered)"; title
    plus artist for songs and albums. Same text gives the same item id.
  - **Nightly reconcile job (BullMQ):** for each typed item, most-picked first, try the local index,
    then MusicBrainz slowly.
    - Exact cleaned match with one strong candidate: auto-merge. Move picks to the verified item,
      recount (rarity and matching stay right, no double counts), keep the typed text as an alias.
    - Otherwise: an admin "possible matches" review list.
  - Near-duplicate typed items (typos) go to admin review only, never auto-merged. (Owner agreed.)
- **Freshness:** user picks join the index immediately ("trending" = picks in the last 7 days).
  A weekly ListenBrainz popularity refresh, and a weekly MusicBrainz check for releases in the last
  14 days by artists already in the index. An admin "add to index" and boost list, mainly for
  Indian music, which the open data under-represents.
- **beets** was reviewed: it's a local file tagger, not a catalogue. It's only a reference for fuzzy
  matching weights and image-source ideas; don't use it.

### Also carry over if time allows
- NOTICED items above, plus anything the owner raises as leftover UI issues ("if some issues are
  left we can take them in next phase").
