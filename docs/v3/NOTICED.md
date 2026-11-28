# Shades v3 — Noticed log

> Running list of things noticed during phases but deliberately **not** done (out of scope for that
> phase). Every phase report's "Noticed, not done" items land here. When an item is fixed, move it to
> **Resolved** with the phase and commit that fixed it. The owner decides when (or whether) open items
> get scheduled.
>
> Severity: **High** = can break production or leak data · **Medium** = real bug or debt that will bite
> · **Low** = cleanup.

## Open

| # | Found | Area | Severity | Item | Suggested fix / owner phase |
|---|---|---|---|---|---|
| N1 | Phase 0 | backend | High | `src/config/redis.js` imports `ioredis-mock` (a devDependency) whenever `NODE_ENV !== 'production'`. A deploy that forgets `NODE_ENV=production`, or installs without dev deps, crashes or silently uses an in-memory Redis | Make the mock opt-in (`REDIS_MOCK=true`) instead of the default; decide before deployment |
| N2 | Phase 0 | both | Low | ESLint warnings left after Phase 0: backend 6 (`no-unused-vars`); frontend 44 (15 `no-unused-vars`, 16 `react-refresh/only-export-components` from lazy routes in `router/index.jsx`, 8 `react/no-unescaped-entities`, 5 `react-hooks/exhaustive-deps`) | Fix files as phases rewrite them; turn rules back to `error` once counts reach 0 |
| N4 | Phase 0 | both | Low | 14 code comments / READMEs still point to old doc paths (`docs/PRODUCT.md`, `SESSION_CONTEXT.md`, …) now under `docs/archive/v2/` | Update as files are touched |
| N5 | Phase 0 | repos | Low | Git warns "LF will be replaced by CRLF" on every commit (Windows `core.autocrlf`) | Add a `.gitattributes` (`* text=auto eol=lf`) to each repo |
| N6 | Phase 0 | both | Medium | `npm audit` reports vulnerabilities in backend and frontend; not triaged | Triage before deployment; avoid `--force` upgrades mid-phase |
| N7 | Phase 0 | root | Low | `coverage/` at the root holds old QA screenshots and a Playwright script (gitignored) | Delete when no longer useful |
| N8 | Phase 0 | frontend | Medium | Map chunk is 608 kB gzipped (lazy-loaded, so outside the 200 kB initial budget; entry is 143 kB). Mapbox GL itself is most of it | Phase 4: check whether road lights and unused map code can be split out |
| N10 | Phase 0 | spec | Medium | Guests can post in Base; per-user chat limits alone don't stop throwaway guests. *Guest creation is now capped at 10/IP/hour (Phase 1); Base chat itself still needs its own guards* *Phase 7: Base has per-person rate limits, mute and slow mode; no minimum account age (by decision)* | Phase 7: consider a minimum account age or a shade before posting |
| N11 | Phase 1 | backend | **High** | Every rate limit keys on `req.ip`. Behind a proxy or load balancer (any real deployment) all users share the proxy's IP, so one user could exhaust the 10-guests/hour limit for everyone | Set `app.set('trust proxy', …)` to match the hosting setup, before deploying |
| N12 | Phase 1 | backend | **High** | `.env` `MONGO_URI` points at a remote Atlas cluster that was never migrated. Running v3 code against it (`npm run dev`) breaks sign-in for its users and keeps their exact coordinates | Owner decides: migrate it (`node src/seed/migrations/run.js --allow-remote`), wipe it, or stop using it |
| N13 | Phase 1 | backend | Medium | The profanity filter (`bad-words`) is English-only and whole-word. Hindi/Hinglish abuse passes; disguised words (`xsh1tx`) pass. Usernames get an extra split-on-separators check | Add an Indian-language word list and leetspeak normalisation before launch |
| N14 | Phase 1 | backend | Low | Deleting an account keeps reports **about** that user and events they created as admin (DECISIONS 2026-11-22) | Owner to confirm this reading of "removes everything" |
| N15 | Phase 1 | both | Low | The NCR hull and the curated locality list are duplicated in `backend/src/constants/ncr.js` and the frontend map config | Generate one from the other, or a shared JSON, when Phase 3/4 touch them |
| N19 | Phase 1 | backend | Low | `scripts/promote-admin.js` refuses to run with `NODE_ENV=production`, but spec §4.1 makes the CLI the way to appoint admins. Phase 9: it now writes an audit row; the production block is unchanged | Owner: decide whether to allow it in production (it is audit-logged now) |
| N20 | Phase 1 | backend | Low | Mongoose warns that `{ new: true }` in `findOneAndUpdate` is deprecated (use `returnDocument: 'after'`); used across modules | Replace when touching those files |
| N21 | Phase 1 | backend | Low | `/geo/search` still accepts a `proximity` coordinate parameter. The client no longer sends it, but the server would accept one | Remove the parameter, or keep it only for event venue search (Phase 8) |
| N23 | Phase 2 | backend | Medium | MusicBrainz has no popularity ranking: bare ambiguous titles ("Blonde", "Midnights") don't surface the famous one first. Mitigated by phrase boosting, "add the artist" hints and listing Shades users' picks first | Consider a popularity source (e.g. ListenBrainz) if users struggle |
| N24 | Phase 2 | backend | Medium | MusicBrainz allows ~1 request/s per server IP, shared by every user typing at once. Caching absorbs most; bursts return "busy, add as text" | At scale: a MusicBrainz mirror or a second provider |
| N25 | Phase 2 | policy | Medium | MusicBrainz genres/tags are CC BY-NC-SA and TMDb is non-commercial only; any commercial turn needs a MetaBrainz licence and a TMDb agreement | Decide before monetising |
| N26 | Phase 2 | frontend | **High** | TMDB requires its approved logo with the attribution notice. Their logo page blocks automated download, so only the text notice ships | Owner: save the approved logo from themoviedb.org/about/logos-attribution as `frontend/public/attribution/tmdb.svg` (Credits shows it automatically) |
| N28 | Phase 2 | backend | Low | Items resolved during a save that then fails validation stay in the catalogue with userCount 0 | Optional periodic prune of userCount 0, unreferenced items |
| N29 | Phase 2 | frontend | Low | On phones the editor rows truncate long titles early and can hide the "text" badge | Phase 3 restyle |
| N30 | Phase 2 | backend | Low | 4 curated fixture queries weren't found (Midnights, Nights by Frank Ocean, Gangs of Wasseypur, Kafka on the Shore) | Adjust queries when the fixtures are rebuilt |
| N31 | Phase 2 | backend | Low | The Spotify service, `SPOTIFY_*` env vars and the parked Letterboxd/Goodreads workers remain in the code but unused | Remove in a cleanup pass |
| N32 | Phase 3 | frontend | Medium | Frame rate was measured only in headless Chromium with software WebGL (SwiftShader): 60 fps at 390×844, 30 fps with 4× CPU throttle, ~12 fps at 1440×900 (software fill rate). Not yet measured on a real mid-range phone | Owner: run the manual frame-rate check in the Phase 3 report on a real device |
| N33 | Phase 3 | frontend | Low | Two hook-dependency lint warnings remain by design: `MapView.jsx` keys the user-dot effect on `lat`/`lng` values, and `MapShell.jsx` reuses `geo.request` (stable). Reviewed in Phase 3: no stale closures (closes N3) | Add explicit eslint-disable comments with reasons when those files are next touched |
| N34 | Phase 3 | frontend | Low | Event sign titles are cut at ~12 characters ("Poetry Corne") without an ellipsis | Phase 8 (events): add an ellipsis or wrap to two lines |
| N35 | Phase 3 | frontend | Low | The "Signed in as …" toast sits over the top bar on phones for a few seconds | Move toasts below the chips row |
| N37 | Phase 3 | frontend | Low | The old Event type sheet (`VibePicker`) and time scrubber still sit at the bottom in Events mode, overlapping the shade chips' job | Phase 8: merge into the chips / events panel |
| N38 | Phase 3 | frontend | Low | `ProfileDrawer`, `BottomDrawer`, `SideDrawer` and `api/globe.js` are now only used by parked code (see DECISIONS → Parked); the backend `/globe` route was unmounted in Phase 4 | Delete in a cleanup pass once Phase 4 lands |
| N39 | Phase 4 | frontend | Medium | Zoomed out (tier 1, zoom ~10, pitched), software-GL frame rate is ~20–30 fps on a phone-sized view in BOTH modes (Events mode at the same zoom: 30 fps), so most of the cost is the wide pitched basemap, not the people layers (dot cloud: 60 fps). 4× throttle adds long tasks over 50 ms in both modes | Owner: check on a real mid-range phone (N32). If slow: lower pitch at tier 1, drop 3D buildings and road glow below zoom 11 |
| N40 | Phase 4 | backend | Low | Load-test users cluster in ~1 km cells around 26 localities, so dense cells draw rings of dots; real users will spread more | None; note when judging screenshots |
| N42 | Phase 4 | backend | Low | Founding numbers are given only when a shade is saved or a guest upgrades. An eligible user who had a shade before migration 004 got one from the migration; nobody else is back-filled later | Fine for launch; re-run migration 004 if numbers are ever reset |
| N43 | Phase 5 | backend | Medium | Socket.io rooms live in one process. Running more than one API instance needs `@socket.io/redis-adapter` so notifications reach users connected to another instance | Phase 7 (Base chat) or before scaling out |
| N44 | Phase 5 | ops | Medium | Production email needs a Resend account, an API key and a sending domain verified in Resend (`EMAIL_FROM`). The free tier is 100 emails/day; at 5/user/day that is ~20 active recipients a day | Owner: create the account and verify the domain before launch; upgrade if bumps take off |
| N45 | Phase 5 | frontend | Low | Development demo users have no socials and no email, so bumps between them prompt for a social and log no email. Mock Google users (`mock:<sub>:<email>`) do get emails | Optional: give a few seeded demo people socials |
| N46 | Phase 5 | frontend | Low | Parked `pages/matching/components/MatchResultCard.jsx` still imports the removed `api/connections.js`; it is not routed or built | Delete with the other parked AI Match code |
| N47 | Phase 5 | backend | Low | Match scores are cached 24 h per (viewer, person, shade versions); a change in an item's popularity (idf) doesn't refresh cached scores until a shade changes or the cache expires | Fine at this scale; revisit with archetypes (Phase 6) |
| N48 | Phase 5 | product | Low | Calibration is subjective: one shared popular item scores ~18%, the same as "same corner" with nothing shared. Owner may want popular shared items a bit higher | Tune `WEIGHTS` in `services/matching/score.js`; the tests guard the targets |
| N49 | Phase 6 | product | Medium | `archetypes.json` is a DRAFT written by the agent; names and lines need the owner's voice and a sensitivity read | Owner rewrites before launch |
| N50 | Phase 6 | frontend | Low | The all-shades card with only one filled shade leaves a lot of empty space | Owner/design: a one-shade layout, or hide "All" until two shades are filled |
| N51 | Phase 6 | ops | Medium | `@resvg/resvg-js` ships a native binary per platform; the production host must be a supported platform (Linux x64/arm64 is fine) | Check when choosing hosting |
| N53 | Phase 6 | frontend | Medium | Web Share with files was only exercised through the desktop fallback here; Android Chrome and iOS Safari need a manual check on real phones | Owner: steps in the Phase 6 report |
| N54 | Phase 6 | backend | Low | Gemini archetype calls take ~4–5 s each and run once per music/books shade save; no daily budget cap yet | Add a per-day cap or queue if usage grows (Phase 9 analytics will show volume) |
| N55 | Phase 6 | ops | Low | Docker Desktop wasn't running on 2026-11-23, so local MongoDB was down; checks ran on `npm run dev:memory` instead | Start Docker Desktop for `dev:local` with the seeded database |
| N56 | Phase 7 | backend | Medium | Base delivery loops over every socket in the room per message (to skip blocked people). Fine for hundreds of open chats; at thousands it should move to per-user rooms or the Redis adapter with block-aware fan-out (see N43) | Revisit with real traffic |
| N57 | Phase 7 | product | Low | Reported Base messages are only visible to admins inside the chat panel (report counts) and through `GET /base/reports`; there is no moderation queue screen yet | Phase 9 admin board |
| N58 | Phase 7 | frontend | Low | Visitors see Base messages up to 15 s late (REST refresh) by design | Revisit if visitors complain; an anonymous read-only socket is the upgrade |
| N59 | Phase 8 | backend | High | The MapTiler key in the local `.env` is rejected by MapTiler (401/403) for server-side geocoding, so place search returns only saved venues (it fails gracefully and logs a warning). People locality names already fall back to the curated list. Also: MapTiler's FAQ allows storing geocoding results, but the Cloud terms don't say so explicitly | Owner: check the key (expired, or limited to browser origins?) and confirm storage with MapTiler before launch |
| N60 | Phase 8 | frontend | Low | On desktop, the Events filters (window chips, type picker) are centred on the whole screen, so part of them sits under an open side panel. This was already so before Phase 8 | Shift the filters left of the panel when one is open |
| N61 | Phase 8 | product | Medium | Cancelling an event or a single date doesn't tell the people who said they're going (their going rows for a cancelled date are removed) | Add a "plan cancelled" notification |
| N63 | Phase 8 | ops | High | Migration `006-v3-events` hasn't run on your local Docker database (Docker was off); Atlas was not touched | Run `npm run migrate:local` after `npm run db:up` |
| N64 | Phase 8 | product | Low | Approving a submission as-is keeps its venue inline; it joins the saved venues library only when the admin edits it first and ticks "save" | Offer "save venue" on plain approve if wanted |
| N65 | Phase 8 | backend | Low | `seed-demo.js` still passes the deprecated Mongoose `new` option (warnings on every run) | Switch to `returnDocument: 'after'` |
| N66 | Phase 9 | ops | Medium | Analytics sends nothing until a Umami instance exists: set `VITE_ANALYTICS_PROVIDER=umami`, `VITE_ANALYTICS_SRC` and `VITE_ANALYTICS_SITE_ID` | Owner: create the Umami website (Cloud or self-hosted) and add the values to the production build |
| N67 | Phase 9 | ops | Medium | Frame rates were measured with software WebGL (SwiftShader): desktop pans at 7–9 fps and phones show long tasks up to ~150–200 ms, the same as earlier phases. The spec's reference is a real mid-range Android phone | Owner: check pan / zoom / fly on a real ₹12–15k phone and a desktop GPU before launch |
| N68 | Phase 9 | product | Low | Intro art and copy are placeholders (`src/intro/introConfig.js`) | Owner: art direction and final copy |
| N69 | Phase 9 | backend | Low | A banned person's pending event submissions stay in the admin queue, and their going rows stay (hidden from faces, but still in counts) | Drop or flag a banned submitter's queue items; exclude banned users from going counts |
| N70 | Phase 9 | backend | Low | Interlinked "opened" counts every open by a non-owner, including reloads and repeat visits | Count unique visitors (e.g. a daily hashed key) if the funnel needs precision |
| N71 | Phase 9 | backend | Low | The launch board runs its counts live on each load (fine at launch scale; the dots figure scans visible users) | Cache for a minute or precompute if it gets slow past ~10k users |
| N72 | Phase 9 | frontend | Low | Toasts (several at once, e.g. "Fist bump sent" plus a live notification) stack over the top bar on phones (see N35) | Move the toaster below the chips row on phones |
| N73 | Phase 10 | ops | Low | Local checks collided with the owner's running stack on the default ports (27017 / 5000 / 5173) during this phase; my checks now use 27019 / 5001 / 5174 | Keep agent checks on separate ports; consider a `dev:check` script that does this |
| N74 | Phase 10 | frontend | Low | On phones the bottom sheet covers the Mapbox logo while a panel is open (true since Phase 3) | Lift the logo above the sheet's top edge while a sheet is open |
| N75 | Phase 10 | frontend | Low | Mode switches (People ↔ Events) swap the map's labels and markers instantly; only the toggle animates | Crossfade marker layers on mode change if wanted |
| N76 | Phase 10 | frontend | Low | The people list and `/people/picks` aren't in the analytics allowlist (no "list opened" event) | Add a `people_list_opened {tab}` event if wanted |
| N78 | Phase 11 | both | Low | Following organising groups (and a notification when they post) is deferred (owner: later) | Next events phase |
| N79 | Phase 11 | backend | Low | If an admin approves a submission but switches it to a different group, the submitter's suggested group stays pending (nothing removes it) | Reject a pending group when its last event moves away |
| N80 | Phase 11 | frontend | Low | The Plans panel, near me and group pages have no analytics events yet | Add plans_opened / near_me / group_opened to the Umami allowlist |
| N81 | Phase 11 | frontend | Low | "Popular this week" is hidden until someone has said they're in (none of the demo events have) | Seed a few demo "I'm in"s if it should show locally |
| N77 | Phase 10 | frontend | Low | Playwright treats `aria-disabled` items as not tappable, so UI checks force taps on "coming soon" items; real taps work | None; noted for future test scripts |
| N78 | Phase 10 | content | Medium | The first owner avatar set (24 JPEGs, kept as-is for now) has items worth a look before launch: av23 shows a real person's face (a film still), av04 and av11 show smoking (av04 also a liquor bottle), av09 and av13 are Pepe variants, and several are recognisable franchise characters. All of them appear on public share cards and link previews | Owner reviews and swaps any of them: drop the new file into `frontend/avatars-src/` with the same id and run `npm run avatars` |
| N79 | Phase 10 | backend | Low | Migration 002 picks a fallback avatar with `AVATAR_IDS[n % AVATAR_IDS.length]`, so its result depends on how many avatars exist when it runs | Harmless now (it has run, and migrated docs are skipped); pin it to the original 24 ids if it is ever re-run on old data |
| N80 | Phase 10 | content | High | The intro's hero art is a film still (owner's stand-in, `frontend/intro-src/hero.jpg`). It is shown to every first-time visitor | Replace with art Shades owns or licenses before launch: swap the file, re-export `public/intro/hero.webp`, adjust `assets.focus` in `introConfig.js` |
| N81 | Phase 10 | content | Low | The intro still is only 999 × 562, so it looks soft on large and high-density screens (the rain, grade and scanlines hide most of it) | Use ≥ 1920 px wide art for the final version |
| N82 | Phase 10 | frontend | Low | Toasts render above the intro (seen when a request failed: "Couldn't reach Shades" sits over the first frame), contradicting the walkthrough's "toasts never block the intro" | Hold network toasts while the intro is open, or put the toaster under the intro's z-index |
| N83 | Phase 10 | frontend | Low | Goodreads (and "other link") still need a pasted link: Goodreads has no username form, so the socials form can't ask for a username there | Accept the numeric profile id (goodreads.com/user/show/<id>), or drop Goodreads |
| N84 | Phase 10 | frontend | Medium | The shared Modal only handles Escape: it doesn't move focus into the dialog, trap Tab, or give focus back on close, so the page behind stays tabbable | Add a small focus trap, or mark the rest of the page `inert` while a modal is open |
| N85 | Phase 11 | frontend | Low | `ProfileDrawer` (parked) renders `ProfileBody`, which now has the Shades \| Events toggle, so reviving the drawer brings the events half with it | Decide then whether the drawer wants the toggle |
| N86 | Phase 11 | both | Low | "Been to" is built from "I'm in" taps, so it can't tell someone who went from someone who tapped and didn't; a check-in or "I went" prompt after the event would make it honest | Later phase, if the owner wants verified attendance |

## Resolved

| # | Item | Fixed in |
|---|---|---|
| N52 | The avatar sprite existed twice (frontend and backend) | Phase 10: `npm run avatars` builds both apps' avatars from one folder (`frontend/avatars-src/`) |
| N62 | Admin event actions weren't audit-logged | Phase 9: every changing admin request is audit-logged by `requireAdmin` |
| N27 | Archetypes would send TMDb data to Gemini | Phase 6: film archetypes are rule-based; only MusicBrainz, Open Library and text items go to Gemini |
| N9 | "Only N people in Delhi" fired for nearly every item at launch | Phase 5: also needs ≥ 30 people in the shade |
| N17 | `GET /users/:username` required an account | Phase 5: public preview, gate enforced server-side |
| N36 | Conversations reachable while 1:1 chat was "coming soon" | Phase 5: API 404 behind `chat1to1`; pages redirect to Connections |
| N41 | Area sheet not ordered by match; gate had no count | Phase 5: ordered by match; gate copy + rarity hint (DECISIONS) |
| N3 | `exhaustive-deps` warnings in MapView / old home | Phase 3: old home removed; remaining two reviewed, intentional (see N33) |
| N16 | v2 `/people` page routed but empty | Phase 3: removed; `/people` redirects to `/` |
| N18 | Account pages in v2 pastel; sign-in a card | Phase 3: all pages on the noir theme and opened as panels over the map |
| N22 | Me page listed the 5 v1 shades | Phase 2: Music, Film, Books, Other |
| N10 (part) | Unlimited guest creation | Phase 1: `POST /auth/guest` limited to 10 per IP per hour (backend `auth.routes.js`) |
