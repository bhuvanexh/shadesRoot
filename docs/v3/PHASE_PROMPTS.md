# Shades v3 — Phase prompts

**How to use this file**

1. Put `SHADES_V3_SPEC.md`, `AGENT_RULES.md` and this file in `docs/v3/` (Phase 0 does this formally, but
   the agent needs them to start Phase 0).
2. Paste **one** phase prompt at a time into your coding agent.
3. The agent replies with a **plan** and waits. Read it, answer its questions, approve.
4. The agent builds, then sends a **report**. Run the manual checks yourself, then tell it to merge.
5. Only then paste the next phase.

Each prompt is self-contained. Copy everything inside the box.

---

## Phase 0 — Hygiene and reset

```text
You are working on Shades. Phase 0: Hygiene and reset.

Read first: docs/v3/AGENT_RULES.md and docs/v3/SHADES_V3_SPEC.md (all of it; it describes where the
whole project is going). Follow the rules file, including "plan, then wait for approval".

Goal: a safe, clean, committed baseline so v3 work can start. No product features in this phase.

Tasks:
1. Save the current work. backend/ and frontend/ have uncommitted work from ~6 October (events backend,
   admin page, saved events, people page, "near me"). Commit it as it is, in a few logical commits,
   on the current branch (pivot/ncr-events). Do not fix or refactor anything while doing this. Tag each
   repo `v2-final`. Push the frontend (it has a remote). Only the frontend repo has a remote: tell me
   so I can create private remotes for the root and backend repos, then push them.
2. Create a `v3` branch in all three repos from that state.
3. Docs: move every existing v1/v2 doc, the roadmap, the briefing files and old phase prompts into
   docs/archive/ (keep them; do not delete). Make sure docs/v3/ contains SHADES_V3_SPEC.md,
   AGENT_RULES.md and PHASE_PROMPTS.md, and create DECISIONS.md (empty template: date / decision /
   reason) and CHANGELOG.md.
4. Tooling for backend and frontend:
   - ESLint + Prettier with sensible defaults. Run auto-fix only; do not hand-refactor code. List
     remaining warnings in the report.
   - Vitest as the test runner in both repos, an `npm test` script, and one passing sample test each.
5. Remove dead code: the unused d3 package and globe-era scratch files. Leave MapLibre in place for
   now (Phase 1 replaces the location picker that uses it). Parked features (AI Match, list view, 2D
   map, Letterboxd/Goodreads import, feed, matching routes) stay in the code but must be unreachable
   from the UI. List them in docs/v3/DECISIONS.md as "parked".
6. Add a small feature-flag module (backend env-driven, exposed to the frontend through a config
   endpoint or build-time env). Initial flags, all false: chat1to1, eventSubmissions, pasteImport,
   interlinkedTest, baseChat.
7. Confirm the app still runs end to end with the existing seed, and both smoke scripts pass.

Acceptance:
- `git status` is clean in all three repos; `v2-final` tags exist; `v3` branches exist.
- docs/archive/ holds the old docs; docs/v3/ holds the five v3 files.
- `npm run lint` and `npm test` run in backend and frontend.
- The app runs locally exactly as before (manual check: open the map, open an event card, log in as
  the demo user, open the admin page).

Report using the format in AGENT_RULES.md.
```

---

## Phase 1 — Accounts and profile

```text
You are working on Shades. Phase 1: Accounts and profile.

Read first: docs/v3/AGENT_RULES.md, then spec sections §2, §4 (all), §18. Plan first and wait for
approval.

Goal: Google sign-in and guest accounts replace email/password; the new profile (username, optional
pronouns, preset avatar, ~1 km location) works, and raw location never reaches the server.

Backend:
1. User model: role (guest | user | admin), googleSub, email (Google users only, never exposed),
   username, pronouns, avatarId, location { h3Cell (resolution 7), localityName, updatedAt },
   socials { instagram, letterboxd, spotify, goodreads, discord, x, other }, ageConfirmedAt,
   lastActiveAt, isDemo, foundingNumber (null for now), usernameChangedAt. Remove password and S3
   avatar-upload usage. Write a migration for existing demo documents.
2. Auth endpoints:
   - POST /auth/google: verify the Google ID token (google-auth-library), find or create the user,
     issue our JWT.
   - POST /auth/guest: create a guest user, issue a long-lived token.
   - POST /auth/upgrade: guest session + Google ID token → link to the same user, or, if that Google
     account already has a user, return a conflict the UI turns into a confirm dialog (spec §4.2).
   - POST /auth/dev-login: development only; the route must not be registered when
     NODE_ENV=production. Lets me log in as any isDemo user.
   - Remove register / login / change-password routes.
3. Profile: PATCH /me; GET /users/username-available?u=; DELETE /me (hard delete of everything).
   Username rules and profanity filter per §4.4 (username and custom pronouns).
4. Location: PUT /me/location accepts { h3Cell } only. Validate it is a valid resolution-7 cell whose
   centre is inside NCR (use a simplified NCR polygon; document its source). Reverse-geocode the cell
   centre through the existing geocoding proxy to get localityName. Reject anything containing
   coordinates.
5. Update lastActiveAt on authenticated requests (throttled, e.g. at most once per 10 minutes).
6. A BullMQ repeatable job: delete guests inactive for 90 days. (Hiding guests after 14 days happens in
   the globe query in Phase 4; just make sure lastActiveAt supports it.)

Frontend:
1. Sign-in UI: Google button and one-tap (Google Identity Services) plus "Continue as guest".
2. Account creation as a short sheet flow, target under 60 seconds on mobile:
   username (live availability check) → pronouns (optional; chips + custom) → avatar grid →
   location (GPS button or search box; the client snaps to an H3 res-7 cell with h3-js, lazy-loaded,
   and sends only the cell) → "I'm 18 or older" checkbox → done.
   Copy under location: "Your dot sits within about a kilometre of you, never your exact spot."
3. Avatars: create a placeholder set of 24 on-theme SVG avatars (abstract, geometric, neon; no human
   faces), served as one sprite or a small folder. I will replace the art later, so keep ids stable.
4. Guests see "Save your dot with Google" in the account panel; implement the upgrade flow including
   the conflict dialog.
5. Settings: edit profile fields, socials (validated), delete account.
6. Remove the email/password screens and the MapLibre location picker (and MapLibre itself if nothing
   else uses it).

Not in scope: shades, globe, fist bumps, theme changes (use existing tokens for now).

Acceptance:
- New visitor → guest → finished profile in under 60 s at 390×844.
- Google sign-in works with a dev OAuth client. Write the exact Google Cloud setup steps (authorised
  JavaScript origins for localhost) in the report.
- Guest → Google upgrade keeps username, avatar and location; the conflict case shows the dialog.
- DevTools Network tab: no request ever contains latitude/longitude for the user's location (only
  the cell id). Search requests send text only.
- /auth/dev-login returns 404 when NODE_ENV=production.
- Tests: username validation, cell validation and NCR check, upgrade/link/conflict logic, guest cleanup
  job, auth flows with Google mocked.
```

---

## Phase 2 — Shades v3 and catalogue

```text
You are working on Shades. Phase 2: Shades v3 and catalogue.

Read first: docs/v3/AGENT_RULES.md, then spec §5 (all), §6.3, §18. Plan first and wait for approval.

Goal: people can fill Music, Film and Books shades from real catalogues with canonical ids; items are
de-duplicated and counted; the profile gate works; dev has realistic demo data.

Backend:
1. Shade definitions v3: music (artists, albums, songs), film (films, directors), books (books,
   authors), other (comingSoon: true). Max 5 per list, ranked; minimum 1 item total per shade.
2. Models: CatalogItem (spec §5.3) and UserShade v3 { userId, shade, lists: { <listName>: [{ itemId,
   rank }] }, version, embedding, updatedAt }.
3. Provider adapters + GET /catalog/search?kind=&q=:
   - Music: check what Spotify Search allows for our app today (artists, albums, tracks). If albums or
     tracks are not available, use Deezer or MusicBrainz for those kinds. Report what you found.
   - Film and directors: TMDb (add the required attribution in the UI).
   - Books and authors: Open Library (Google Books as fallback).
   - Cache searches in Redis ~24 h; rate-limit the endpoint; mock adapters for tests and for dev
     without keys.
4. Unverified "add as text" items: stored with a normalised text key, flagged unverified.
5. PUT /me/shades/:shade: validate, upsert catalogue items, keep userCount exact on add, remove,
   reorder (no change) and shade/account deletion; bump version; enqueue an enrichment job (genres/
   tags, creatorIds, year, language) and embedding regeneration (existing Gemini pipeline).
6. Migration script: delete v1 shade data; remove hobbies and mood; rename cinema → film.
7. A shared permission helper canViewFullProfile(viewer): has an account (guest or Google) AND at
   least one filled shade. Used by later phases; unit-test it now.
8. Seed rewrite (development only):
   - About 60 demo users spread across NCR cells, with varied, plausible taste (a mix of mainstream and
     niche, Indian and international) across all three shades. Some overlap so matching can be tested
     later, some rare items, a few users with only one shade.
   - Build a fixtures file of real catalogue items once (through the adapters) so the seed never calls
     external APIs.
   - All seeded users have isDemo: true. The seed script exits with an error when
     NODE_ENV=production.

Frontend:
1. Shade editor for each shade: one section per list, autocomplete (250 ms debounce, keyboard
   accessible, provider thumbnails in the picker where the provider's terms allow, with attribution),
   drag to reorder, remove, "Can't find it? Add as text", min-1 validation.
2. "Interlinked." toast each time an item is confirmed (debounced so rapid adds show one toast;
   reduced-motion friendly).
3. Other shade: a "Coming soon" card.
4. Onboarding continues after the profile from Phase 1: "Fill one shade to open profiles" → choose a
   shade → editor → done.

Acceptance:
- Saving with 1 item works; saving with 0 is blocked (client and server).
- Two users picking the same artist resolve to the same CatalogItem; userCount is correct after adds,
  removals and account deletion.
- Enrichment fills tags/creators for new items (show me how to inspect it).
- Seed creates ~60 demo users in dev and refuses to run in production.
- Tests: validation, count bookkeeping, adapters (mocked), migration, canViewFullProfile.
```

---

## Phase 3 — Theme and map shell

```text
You are working on Shades. Phase 3: Theme ("Delhi noir") and the single map shell.

Read first: docs/v3/AGENT_RULES.md, then spec §2, §7.1, §7.4, §15, §17. Plan first and wait for
approval.

Goal: one persistent map for the whole app, People | Events modes, and the Delhi noir theme replacing
Pop/Neon everywhere. People mode itself arrives in Phase 4.

Tasks:
1. Theme tokens: replace the Pop/Neon token sets with Delhi noir sets for dawn, day, dusk and night
   (CSS custom properties) and matching map palettes. Keep the existing technique: theme changes
   repaint layers in place and never rebuild the style. Override: Auto / Day / Night.
2. Fonts: Rajdhani (display), Inter (body), JetBrains Mono (HUD/data), with font-display: swap and
   Latin subsets. Remove Fredoka and Unbounded.
3. Persistent map shell: the root layout owns the single Mapbox instance. Other routes render as
   panels over it: bottom sheet with snap points on mobile, ~420 px side panel on desktop. Remove the
   separate /people page and its second map.
4. Top bar: People | Events toggle, shade chips (All, Music, Film, Books, Other disabled "soon"), bell
   placeholder, account button. People mode shows a simple placeholder for now; Events mode is fully
   usable.
5. URL state: ?mode=people|events&shade=all|music|film|books, plus selected item ids, so states are
   linkable and the back button works.
6. Restyle event signs (sodium amber), live dot (pink), count pills, road lights and the time scrubber
   for the new theme. Event types do not change yet.
7. Static grain/scanline overlay at low opacity, disabled with reduced motion.
8. Apply the tokens to every page (auth sheets, settings, admin).
9. Contrast audit: text meets WCAG AA in all four lighting states.

Acceptance:
- Switching modes, chips, routes and lighting never creates a second map. Add a dev-only counter that
  logs map instances and map loads, and show me it stays at 1 per page load.
- Lighting follows Delhi time; the override works; no flash when it changes.
- Screenshots of all four lighting states at 390×844 and 1440×900 in the report.
- Performance (spec §17): initial JS size before the map, map chunk size, and frame-rate observations
  while panning/zooming with 4× CPU throttle.
```

---

## Phase 4 — People globe

```text
You are working on Shades. Phase 4: the People globe.

Read first: docs/v3/AGENT_RULES.md, then spec §4.5, §7.2, §7.3, §17, §18. Plan first and wait for
approval.

Goal: People mode with three zoom tiers (taste labels → dot cloud → close-up pills), smooth on a
mid-range phone, honest counts, and the "claim your dot" mechanic.

Backend:
1. GET /people/dots?shade=all|music|film|books → compact list of visible users: id, username,
   avatarId, pos [lng, lat], shadesFilled, top item per shade (title + kind), foundingNumber, isGuest.
   - pos is a deterministic point inside the user's res-7 cell derived from a hash of the user id,
     within ~60% of the cell's inner radius. Never derived from anything but the cell.
   - A user is visible when they have a location AND at least one filled shade.
   - Exclude: guests inactive > 14 days; users blocking or blocked by the viewer; isDemo users when
     NODE_ENV=production.
   - Cache the shade payload in Redis (~60 s); apply viewer-specific block filtering after the cache.
2. GET /people/areas?shade= → tier-1 groups by res-6 parent cell: centroid of members' pos, count,
   localityName (most common among members), items[] (up to 8, ranked by distinctiveness = share in
   the group ÷ share across NCR; for groups under ~5 people, all their items). Cache ~5 min.
3. GET /people/stats → dots lit, founding count, next milestone.
4. foundingNumber: assigned atomically when a Google user completes their first shade while fewer than
   100 exist; also on guest → Google upgrade if they already have a shade. Must be race-safe.

Frontend:
1. People mode layers on the shared map:
   - GeoJSON source for dots; circle layer with zoom-based radius and opacity (tiers 2–3).
   - Symbol layer for usernames (tier 2) using Mapbox collision; symbol-sort-key from a priority value
     (stable random per user for now; Phase 5 switches it to match score).
   - Tier-3 pills: at most ~15 pooled, reused DOM nodes chosen on moveend/idle from features in view
     by priority.
   - Tier-1 taste labels: at most ~20 pooled DOM markers, greedy collision on moveend by count, text
     cycling every ~3.5 s with a CSS fade; cycling pauses during camera movement and shows a static
     item with reduced motion.
   - All tier thresholds and caps in one config file.
2. Taps: taste label → flyTo + area sheet (virtualised list of people, avatar, username, top items).
   Dot → preview sheet (avatar, username, pronouns, locality, top item per shade). If the viewer
   can't open full profiles (no account or no shade), show the gate prompt: "Fill any shade to see
   who" → onboarding. Shared-item counts in the gate prompt can wait for Phase 5.
3. Own dot highlighted in pink; subtle marker for founding dots.
4. HUD: "{n} dots lit in Delhi", next milestone, and a Claim your dot button (→ onboarding) for anyone
   without a dot.
5. Designed empty state per shade.
6. People mode max zoom ~15; the globe zoom-out and the NCR veil still work.
7. Dev-only script that generates 2,000 throwaway dev users (isDemo) for load testing, plus a way to
   remove them.

Acceptance:
- With the ~60 seeded users: tier transitions feel seamless; no overlapping labels; a dev log shows
  at most 25 DOM label/marker nodes at any time.
- With 2,000 generated users at 4× CPU throttle: pan and zoom stay smooth. Report the /people/dots
  gzipped payload size and frame-rate observations.
- Dot positions are identical across reloads; no payload contains anything more precise than pos.
- Blocking hides people both ways.
- Tests: jitter is deterministic and stays inside the cell; distinctiveness ranking; area grouping;
  visibility rules; founding assignment under concurrency.
```

---

## Phase 5 — Matching, profiles, fist bump, notifications

```text
You are working on Shades. Phase 5: matching, profile page, fist bump and notifications.

Read first: docs/v3/AGENT_RULES.md, then spec §6, §8, §9, §10, §18. Plan first and wait for approval.

Goal: opening a profile shows a meaningful match ("You both put X in your top 5. Only 3 people in
Delhi did."); people can fist-bump; accepted connections see socials; notifications arrive live and
by email.

Backend:
1. Matching service (pure functions, heavily tested) per spec §6: same item (idf-weighted, rank-aware),
   same creator, same corner (tags/era/language + embedding similarity). Build a fixture set that hits
   every calibration target in §6.2, tune the weights until the tests pass, and write the final formula
   into spec §6.2.
   - GET /match/:userId → { percent, perShade, reasons[], shared[] }; cached in Redis by
     (viewer, target, both shade versions).
   - POST /match/priorities with up to 200 user ids → { id: percent } for label priority on the map.
   - Reason sentences per §6.2; the "Only N people in Delhi" clause only when N ≤ 10.
2. GET /users/:username: full profile only if canViewFullProfile(viewer); otherwise preview fields
   only. Socials only for accepted connections. Enforced server-side.
3. FistBump model (replace or adapt ConnectionRequest): from, to, note, status (pending | accepted |
   withdrawn | expired), timestamps. Rules per §9: Google users only on both sides, 20/day, 50 pending,
   note ≤ 140 chars filtered, silent ignore, 30-day expiry job, withdraw. Attempts on a guest
   increment a counter and notify the guest.
4. Socket.io server: JWT auth on connect, a room per user. Notification model + GET /notifications,
   POST /notifications/read. Emit live on every notification type in §10.
5. Email adapter (console transport in dev) with templates: fist bump received, accepted, Interlinked
   result (template only; used in Phase 6), submission decisions (template only; used in Phase 8).
   Per-type unsubscribe tokens; 5 emails per user per day cap.
6. 1:1 chat routes stay behind the chat1to1 flag (off).

Frontend:
1. Profile panel /u/:username per §8: ranked lists per shade, match block (percent, reason sentences,
   shared items), founding badge.
2. Fist bump button states: send (with optional note), pending (withdraw), accepted, "Guest dot · can't
   receive fist bumps yet", and "Sign in with Google to fist-bump" (→ upgrade flow) for guests and
   visitors. First bump prompts for at least one social if the sender has none.
3. Accepting shows a short "Fist my bump" moment (with a reduced-motion version). Accepted profiles
   show socials and "Chat · coming soon".
4. Notifications bell with unread count and a panel; live via socket.
5. Connections list in the account panel.
6. Guests see "N people wanted to fist-bump you. Save your dot with Google to receive them."
7. People mode: label priority now uses match scores (fetched for features in view on idle, cached).
8. Gate prompt now shows the real shared count ("You and @riya share 3 artists").

Acceptance:
- Calibration tests pass and the formula is documented in the spec.
- Two browsers, two Google dev users: bump → live notification + email logged → accept → socials
  visible on both sides.
- Guest flows: can't send; can't receive; the counter and nudge work; upgrade unlocks bumps.
- Limits, expiry (test with mocked time), withdraw and blocks all behave per spec.
- Non-qualified viewers can't get full profile data even by calling the API directly.
```

---

## Phase 6 — Share loop

```text
You are working on Shades. Phase 6: shade cards, Interlinked test and link previews.

Read first: docs/v3/AGENT_RULES.md, then spec §6.3, §11 (all), §18. Plan first and wait for approval.
Turn on the interlinkedTest flag at the end of this phase.

Goal: everything people would share: a story-sized shade card, the Interlinked compare link, and
link previews that work on WhatsApp and Instagram.

Backend:
1. Rarity service per §6.3: percentiles recomputed hourly and cached; the ≥ 30 users rule.
2. archetypes.json: draft ~30 playful archetypes across music, film and books (id, name, one-line
   description, signal tags). They poke fun at taste only; never at religion, region, caste, community,
   gender or appearance. Mark the file DRAFT; I will rewrite it.
3. Archetype picker: Gemini call that must return strict JSON with one id from the list; cached per
   shade version; rule-based fallback on failure or invalid output.
4. Card renderer: satori → resvg-js → PNG, fonts embedded including a Devanagari-capable fallback.
   Templates: shade card (1080×1920), all-shades card, Interlinked result card, OG image (1200×630).
   Typographic design, no cover art (§11.1). Cache by shade version. Endpoints for each.
5. NCR outline: our own simplified SVG of the region (if derived from OpenStreetMap data, add the
   attribution). The user's area glows on it.
6. Link previews (§11.4): Express serves index.html for /u/:username, /i/:code and /e/:id with escaped
   og:title, og:description, og:image and twitter:card tags. Everything else unchanged.
7. Interlinked test: model { code, ownerId }, GET/POST endpoints, result computed with the matching
   service, verdict thresholds from §11.2, result card, notification + email to the owner.

Frontend:
1. "Share" on your own profile and shade editor: preview the card, then Web Share API with the image
   file where navigator.canShare({ files }) allows; otherwise download + copy link.
2. Interlinked flow at /i/:code: "How interlinked are you with @kabir?" → onboarding (guest or Google)
   → fill a shade (suggest the ones @kabir filled) → result screen with percent, shared items, top
   reason, verdict, share button and a fist-bump button (Google rules apply).
3. "Take the Interlinked test with me" on profiles copies or shares your test link.
4. Analytics hooks (no-op until Phase 9): test_created, test_opened, test_completed, card_shared.

Acceptance:
- Cards render in under 500 ms cached and under 2 s uncached locally; long titles (40+ chars) and
  Devanagari titles never overflow.
- curl on /u/:username, /i/:code and /e/:id returns correct, escaped OG tags.
- Full Interlinked flow works from a fresh browser profile; the owner is notified.
- Sharing works on Android Chrome and iOS Safari, with the fallback on desktop.
```

---

## Phase 7 — Base chat

```text
You are working on Shades. Phase 7: the Base group chat.

Read first: docs/v3/AGENT_RULES.md, then spec §4.1, §12, §18. Plan first and wait for approval. Turn
on the baseChat flag at the end of this phase.

Goal: one public, realtime room that guests and Google users can post in and visitors can read,
with basic moderation.

Backend:
1. Message model { room: 'base', userId, text, createdAt, deletedAt, reports }.
2. Socket events on the existing Socket.io server: join, message, delete broadcast, mute broadcast.
   For visitors, choose the cheaper option between a read-only anonymous socket and REST refresh every
   15 s, and explain the choice in the plan.
3. REST: GET history (paginated, newest first), POST report.
4. Rules: ≤ 500 chars, text only, links as plain text, profanity filter, 1 msg / 3 s and 30 / 10 min per
   user, muted users can't post, blocked users' messages hidden from each other.
5. Admin: delete message, mute user (24 h / permanent), slow-mode toggle (server-enforced).
6. 30-day retention job.

Frontend:
1. Chat panel over the map (bottom sheet on mobile, side panel on desktop), with an unread indicator
   on its button.
2. Message list (virtualised), composer with character count and rate-limit feedback, report action,
   tap a username to open their profile preview.
3. Visitors see messages and a "Join as guest or sign in to post" prompt.

Acceptance:
- Two browsers see each other's messages instantly.
- Rate limits, mute, slow mode, delete and blocks behave per spec.
- Visitors can read but cannot post, even by calling the API.
```

---

## Phase 8 — Events v3

```text
You are working on Shades. Phase 8: Events v3.

Read first: docs/v3/AGENT_RULES.md, then spec §7.4, §13, §14 (event parts), §18. Plan first and wait
for approval. Turn on the eventSubmissions flag at the end of this phase.

Goal: events tied to shades, a real time window, recurring events, venue search instead of typed
coordinates, public submissions with an admin queue, and shareable event links.

Backend:
1. EventType gains `shade`; migrate the 8 defaults (Music → music, Film & Art → film, Books → books,
   others → other).
2. Event gains status (draft | published | rejected | cancelled) and origin (admin | submission |
   import). Migrate existing events to published/admin.
3. Recurrence: weekly series with byDay and optional until; exceptions for cancelled dates; expansion at
   query time. GET /events accepts from/to; helpers for Today / Tomorrow / This weekend in IST (spec
   §7.4). Remove every "today only" assumption.
4. Venue model + search (geocoding proxy) + saved venues library.
5. Submissions (Google users, ≤ 5/day, behind the flag): create draft, notify admins (in-app + email),
   approve / edit / reject with reason, notify the submitter.
6. Duplicate warning on approval per §13; unit-test it.
7. GET /events/:id for deep links; /e/:id link preview already exists from Phase 6, so check it works.

Frontend:
1. Events mode: window chips (Today / Tomorrow / This weekend), shade chips filter by type shade, the
   scrubber works within the selected day, "who's going" on cards.
2. Event deep link /e/:id opens the card over the map.
3. "Submit an event" form for Google users (venue search + pin, required source link).
4. Admin: events list, create/edit with venue search, draggable pin and saved venues (no typed
   coordinates), recurrence editor, the submission queue with duplicate warnings, event types with
   shade.

Acceptance:
- A weekly event appears on the right dates across window edges, including around IST midnight
  (tests with fixed clocks).
- Submission → admin approval → visible on the map → submitter notified; rejection notifies with the
  reason.
- Duplicate warnings fire for near-identical events and not for distinct ones.
- No admin screen asks for latitude/longitude.
```

---

## Phase 9 — Intro, admin board, analytics, polish

```text
You are working on Shades. Phase 9: first-visit intro, admin launch board, analytics and polish.

Read first: docs/v3/AGENT_RULES.md, then spec §11.3, §14, §16, §17, §18. Plan first and wait for
approval. Ask me whether to use PostHog or Umami before integrating analytics.

Goal: the full first-visit experience, the owner's admin tools, analytics, and a final quality pass.

Tasks:
1. Intro overlay per §16: placeholder hero animation and copy, all strings and asset paths in one
   config file so I can swap the art direction later; shade multi-select + Skip; preselects chips;
   remembered after completion; "Replay intro" in settings. Prefetch the map chunk the moment the intro
   starts. Original art only (no film stills, footage or logos).
2. Admin: launch board (all metrics in §14), moderation screens complete, audit log (middleware that
   records every admin action), "Delhi's shade" chart images via the Phase 6 renderer with the ≥ 3
   people rule.
3. Analytics adapter for the chosen tool behind an env flag. Events (no personal data): intro_completed,
   shade_picked, account_created (guest | google), shade_filled, dot_claimed, profile_opened,
   gate_shown, fist_bump_sent, fist_bump_accepted, test_created, test_opened, test_completed,
   card_shared, event_opened, submission_sent, chat_message_sent.
4. Polish pass: empty states, error states, loading skeletons, focus order and labels, reduced motion,
   offline/slow-network behaviour.
5. Re-check every budget in spec §17 and report the numbers.
6. Final docs sync: spec status table, DECISIONS.md, CHANGELOG.md; move anything stale to archive.

Acceptance:
- A written end-to-end walkthrough (first visit → intro → globe → claim a dot → open a profile →
  match → fist bump → accepted → share card → Interlinked test → event card) passes at 390×844 with 4×
  CPU throttle and at 1440×900.
- All §17 budgets met, with numbers in the report.
```
