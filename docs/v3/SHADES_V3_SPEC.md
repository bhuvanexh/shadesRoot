# Shades v3 — Product & Technical Spec

> **Status:** approved direction, 22 November 2026.
> **This file is the single source of truth for v3.** It replaces the v1 spec, the v2 pivot spec and
> the old roadmap, which move to `docs/archive/` as history only.
> If the code and this file disagree, raise it with the owner. Do not silently pick one.
> Items marked **[default]** were decided by the advisor to unblock work. The owner may change them;
> record any change in `docs/v3/DECISIONS.md`.

---

## 0. What changed from v2

| Area | v2 | v3 |
|---|---|---|
| Front door | Events map | **People globe**; events are one tap away on the same map |
| Theme | Pop by day, Neon by night | One **"Delhi noir"** palette; Day / Night is a pinned choice, Night by default |
| Shades | 5 v1 shades (Music, Cinema, Books, Hobbies, Mood) | **Music, Film, Books**, and Other ("coming soon") |
| Accounts | Email + password | **Google sign-in + guest accounts** |
| Identity | username, pinned location | username, optional pronouns, preset avatar. No gender, no real name |
| People location | user-dropped pin, stored exactly | **~1 km cell**; raw location never leaves the device |
| Connecting | connection request | **Fist bump** |
| Chat | 1:1 polling chat | One public **Base** room (realtime). 1:1 chat hidden |
| Events window | today only | **Today / Tomorrow / This weekend** |
| Event categories | unrelated to shades | every event type maps to a shade |
| Seeding | demo data | **No fake users in production.** "Claim your dot" launch |
| People page | separate `/people` page, second map | People is a mode of the **single shared map** |

---

## 1. The product in one paragraph

Shades is a noir-styled live globe of Delhi NCR where people with niche taste in music, films and
books find each other. Everyone appears as a dot. Zoomed out, each neighbourhood glows with what its
people love ("Mitski · Hauz Khas · 38"). You fill your shade (your top-5 lists), see how you match with
anyone, fist-bump them, and once they bump back you see each other's socials. Events (gigs,
screenings, book clubs and more) sit one tap away on the same map. It is a passion project whose goal
is real use in Delhi NCR.

**Positioning:** for people with niche taste. Matching rewards *rare* overlaps, not volume. Taste across
music, film and books together is what separates Shades from single-medium apps.

---

## 2. Principles

1. **Taste is the identity.** Username, optional pronouns, preset avatar. No real names, no
   gender, no face photos.
2. **The map is the fun part, and it must be smooth.** Lag on a mid-range Android phone is a bug.
3. **Nothing fake.** No fake users, counts or activity in production. Empty states are designed, not
   disguised.
4. **Rarity over volume.** A shared rare favourite outweighs a shared blockbuster.
5. **One world.** One theme, one map instance, one set of components on every page.
6. **Open to browse.** Anyone can open the site and see the globe and events. Nothing is invite-only.

---

## 3. Glossary

| Term | Meaning |
|---|---|
| **Shade** | A person's taste profile in one category: Music, Film or Books (Other is a placeholder) |
| **Item** | One entry in a shade list: an artist, album, song, film, director, book or author |
| **Catalogue item** | The shared, de-duplicated record of an item, keyed by provider + provider id |
| **Dot** | A person on the globe |
| **Cell** | The H3 resolution-7 hexagon (~1.2 km edge) a person is placed in |
| **Area group** | H3 resolution-6 parent cell used to group dots for zoomed-out labels |
| **Locality** | Human-readable area name for a cell, e.g. "Saket" |
| **Fist bump** | A connection request. Accepting it is **"Fist my bump"** |
| **Interlinked test** | A compare link: a friend fills a shade and both see how well they match |
| **Shade card** | A story-sized shareable image of someone's shade |
| **Archetype** | A playful taste label on the shade card, picked from a fixed list |
| **Founding dot** | One of the first 100 Google users to complete a shade |
| **Base** | The single public group chat |
| **Lighting** | The pinned variant of the theme: day or night (§15) |

---

## 4. Accounts & profile

### 4.1 Roles

| Role | How you get it | What you can do |
|---|---|---|
| **Visitor** | No account | Intro, the **Events** globe, event cards and pages (no attendee count or list: "Log in to see all attendees"), shared profile links, read Base chat. **Not the People globe** (Phase 23): choosing People shows the sign-in sheet |
| **Guest** | One tap, no email | Visitor + profile, shades, appear on the globe, open full profiles (after filling a shade), post in Base, take/create Interlinked tests, save events, "I'm in", **submit events for review** (Phase 15; they hear back in the app only) |
| **Google user** | Google sign-in | Guest + **send and receive fist bumps**, email notifications (incl. event review results), founding badge |
| **Admin** | Google user given the admin role by a CLI script | Admin console |

### 4.2 Guest accounts

- Created when a visitor first does something that needs an account: opening a full profile, posting
  in Base, starting a test, claiming a dot.
- **Created only when the profile sheet is finished** (one request with the whole profile), so there are
  no half-made accounts. At most 10 guests per IP per hour.
- Stored server-side as a user with `role: guest`; the browser keeps a long-lived token (365 days;
  Google users get 30 days). Clearing site data loses the account. The UI says so and offers
  **"Save your dot with Google"**.
- **Upgrade:** signing in with Google from a guest session links the Google identity to the *same*
  user and keeps everything. If that Google account already has a Shades user, sign in to the
  existing user and discard the guest after a confirm dialog. **[default]**
- Guests inactive for 14 days are hidden from the globe. Guests inactive for 90 days are deleted.
  **[default]**

### 4.3 Google sign-in

- Google Identity Services (one-tap plus button) on the client, shown **only on the sign-in sheet**.
  The backend verifies the ID token and issues the app's own JWT (keep the existing JWT pattern).
  Store `googleSub` and email (used for notifications, never shown to anyone but the user).
- A new Google user gets `{ needsProfile: true }`; the client runs the profile sheet and sends the
  token again with the profile.
- Development/tests only: `GOOGLE_AUTH_MOCK=true` accepts fake tokens `mock:<sub>:<email>`; refused in
  production.
- **Email + password auth is removed.** There are no real users to migrate. **[default]**
- **Dev login:** in development only, a "log in as demo user" picker for seeded users. The route must
  not exist when `NODE_ENV=production`.

### 4.4 Profile fields

| Field | Rules |
|---|---|
| `username` | Unique, 3–20 chars, `a–z 0–9 _ .`, profanity filter + reserved words. Changeable once per 30 days **[default]** |
| `pronouns` | Optional. she/her, he/him, they/them, or custom ≤ 20 chars (filtered) |
| `avatar` | One of a preset set of ~24 owner-supplied avatar images, stored as an id (`av01` …). Ids are permanent; the art behind an id can be swapped. Built from `frontend/avatars-src/` by `npm run avatars` (square crop, WebP for the app, JPEG for share cards). The first set is a placeholder pending the owner's review of theme. **User uploads are removed** (and the broken S3 path with them) |
| `location` | See 4.5 |
| `socials` | Optional: Instagram and Letterboxd usernames, one music link (Spotify or Apple Music, profile or playlist), and, behind icons, Goodreads (a profile link), Discord and X usernames and one other link. Validated; a pasted @name or profile URL is reduced to the username. **Visible only to accepted fist-bump connections.** Asked for at the first fist bump, editable in settings. The form shows Instagram, music and Letterboxd up front, the rest behind icons, and no hint text under fields (the placeholder is the example), so it and the fist-bump sheet never need scrolling |
| Age | "I'm 18 or older" confirmation when the account is created |

### 4.5 Location (privacy-critical)

- Input: browser GPS, or an area picked from **our own Delhi NCR areas list** (Phase 14: ~1,500
  areas and sectors, city > area > sub-area, searched on the device; no map search).
- **Snapping happens on the device.** The client converts the point to an H3 resolution-7 cell with
  `h3-js` (lazy-loaded) and sends **only the cell id**. Raw coordinates are never sent to the server,
  stored or logged. Copy for users: *"Your dot sits within about a kilometre of you, never your exact
  spot."*
- The server names the cell from our areas: the area picked (when the cell is within 3 km of it),
  else the nearest top-level area within 4 km of the cell centre. A sub-area is named by its parent
  (a sub-area can be one housing society). A GPS fix is named by the nearest area on the device.
- On the map, each person's dot sits at a **deterministic point inside their cell**, derived from a
  hash of their user id: stable between visits, different per person.
- The cell must be inside the NCR boundary. Outside it: "Shades is Delhi NCR only for now". They can
  still browse. The boundary is the 14-point launch hull in `backend/src/constants/ncr.js` (covers the
  launch cities in §1; not the administrative NCR region).
- **Location is optional.** Sign-up offers "Skip for now", with a warning that the dot won't be placed on
  the globe until a location is added. Settings can add, change or remove it.
- Locality name: our area (above), else the nearest curated NCR locality (≤ 6 km), else "Delhi NCR".
- API: `PUT /users/me/location` accepts `{ h3Cell, areaKey? }` only; any other key (e.g. lat/lng) is
  rejected. `GET /areas` (public, cached an hour) gives the list.

---

## 5. Shades

### 5.1 Categories

| Shade | Lists (each up to 5, ranked) | Minimum to save |
|---|---|---|
| **Music** | artists, albums, songs | 1 item in total across the three lists |
| **Film** | films, directors | 1 item in total |
| **Books** | books, authors | 1 item in total |
| **Other** | "Coming soon" card only | — |

- Drag to reorder; rank 1 is the favourite.
- **The crate (Phase 38):** in the shade editor each list shows its picks at a glance above the
  ranked rows: covers with rank badges for albums, songs, films and books, name chips for
  artists, directors and authors.
- **"Interlinked."** toast when an item is confirmed. Debounce so rapid additions show a single toast.
  Respect reduced motion.
- **Profile gate:** opening someone's *full* profile requires an account (guest or Google) **and any
  one** filled shade.

### 5.2 Items come from catalogues

Free text breaks matching, so items are picked from autocomplete and stored with a canonical id.

| Kinds | Provider (checked Phase 2, 22 Nov 2026) | Terms that matter |
|---|---|---|
| artist, album, song | **MusicBrainz** (artists, release groups, recordings) | Core data CC0; genres/tags CC BY-NC-SA 3.0 (non-commercial use). ~1 request/s per IP; User-Agent with contact required |
| film, director | **TMDb** | Free for non-commercial use with the TMDB logo + "This product uses the TMDB API but is not endorsed or certified by TMDB."; posters may be shown; ML/AI uses reserved |
| book, author | **Open Library** | Free; 3 requests/s with a contact User-Agent; covers may be shown |
| popularity for artist, album, song (Phase 12, checked 28 Nov 2026) | **ListenBrainz** (same MusicBrainz ids) | One call per second; User-Agent with contact. **The per-artist top-albums / top-songs lists need a user token** (`LISTENBRAINZ_TOKEN`, refused without one since late Nov 2026); sitewide charts (top 1,000 per range) and batch listener counts (1,000 ids per call) work without |
| music search and ranking for India (Phase 12b, checked 29 Nov 2026) | **Apple's catalogue (iTunes Search API, India storefront)** + Apple's free "most played in India" chart feed | No key; about 20 calls a minute **per IP**, so searches run in each person's browser (it allows cross-origin calls) and our server only looks up picked ids (up to 100 per call) and reads the chart once a day. Apple's terms describe the API as for promoting its store: items picked from Apple link back with "Listen on Apple Music", and results carry "Includes results from Apple Music". Grey area for a social app (DECISIONS); nothing breaks if Apple refuses: MusicBrainz stands in |
| album covers (Phase 12) | **Cover Art Archive** | No rate limit stated; 250 px thumbnails built from ListenBrainz's cover ids, or `/release-group/{mbid}/front-250` checked once. Some thumbnails 404 while the archive works through a backlog |

- **Spotify is not used** (DECISIONS, Phase 2): its Developer Policy forbids analysing Spotify content
  to build user profiles and ingesting it into AI models, which is what matching does; Development
  Mode also needs the owner's Premium and caps users.
- "Can't find it? Add as text" fallback: stored as *unverified*; matches only on its cleaned text
  (5.5: the same text always gives the same item). Profanity-filtered. Typed music items are
  reconciled nightly with the verified catalogue (5.5).
- Each provider sits behind a server-side adapter (pacing, one retry, mock for tests/offline dev).
  Live search results are cached in Redis (~24 h). Music search answers from the local index
  first (5.5); film and book search list items Shades users already picked first, then the
  provider. The album/song pickers suggest adding the artist.
- Images (Phase 12, owner): TMDb posters, Open Library covers and Cover Art Archive **album covers**
  (songs use their album's cover). **No images** for artists, directors or authors, and no made-up
  stand-ins (Phase 12c, owner): their rows are the name with its subtitle underneath (genre for
  Apple artists, area for MusicBrainz ones, "known for" for directors, best-known work for
  authors). Shown in the picker and the shade editor, in profile lists (title with its subtitle
  beside each tile), in the person preview (a strip of **real covers only**, shown only when at
  least two of the picks have one, up to five then "+n"; no stand-ins there; item names at 13 px,
  shade labels centred) and on share cards (11.1). On profile lists, **tapping a row opens a small
  card** next to it: full title, subtitle, a bigger cover, "Listen on Apple Music" for Apple items,
  a note on items typed in their own words; Escape, a press outside, scrolling or the cross close
  it. Never on the globe,
  map labels or pills. **Every album, song, film and book gets a tile** (Phase 12c, owner: covers
  stay, the UI must be consistent): one with no cover, or one that fails to load (the Cover Art Archive sometimes
  404s), shows a stand-in in the shade's accent with the kind's glyph (disc, note, clapper, book).
  **Cover speed** (Phase 12d): Apple's covers load in about 60 ms, Cover Art Archive's in about 3 s
  (two redirects to archive.org). A MusicBrainz album or song takes **Apple's cover when Apple has
  the same one** (same cleaned title and main artist): when it is picked (if an Apple copy is
  stored), when an import skips it because someone already picked it, when an admin adds it, and in
  a one-off pass (`npm run catalog:covers`). Only the cover changes.
  Albums and songs are square, films and books 2:3 posters; each sits in a fixed slot so titles
  line up across lists, and every row is at least 48 px, so a list of names lines up with a list of
  covers beside it. `GET /people/picks?covers=1` adds cover URLs; only the person preview
  asks for them, so the long people list stays small.
- **Music sources, in order (Phase 12b, owner):**
  1. **Our own database**, every keystroke, instant: what Shades users picked, what's trending,
     Apple's India chart (refreshed daily at 02:45) and the **core set**: about 460 hand-listed
     artists (`backend/src/constants/catalogCoreArtists.json`, Indian first, grouped by genre) with
     their best songs and albums, about 30,000 songs and 4,400 albums, ~130 MB in all. Depth is
     per group: focus groups (Indian hip-hop, Indian indie/pop/electronic, Pop, Hip-hop & rap,
     R&B & soul, Rock & alternative) up to 120 songs and 20 albums per artist; standard groups 60
     and 10; limited groups (Sufi/Pakistani, South Indian film, Indian classical) 20 and 5, except
     a short `limitedButPopular` list at standard depth. Songs are taken in Apple's popularity
     order for India (their own songs only, not features; no karaoke or slowed edits) plus every
     song of the last 18 months; albums skip singles and repeat editions. Built by
     `npm run catalog:core` (resumable, about 80 minutes at Apple's rate limit), kept current by a
     weekly job (Sundays 05:30) that adds new singles and albums, and by admins pasting an Apple
     Music link in the Catalogue tab. `appleIds` in the file pins an artist when automatic matching
     picks the wrong Apple entry (Apple often has several; the importer takes the fullest exact-name
     one and matches songs by Apple artist id, since credits vary: "Mohd. Rafi", "Sachet-Parampara").
     The old 150,000-item ListenBrainz index was archived to a file outside the database
     (`scripts/catalog-archive.js`; picked items were kept) and its importer is retired.
  2. **Apple's India catalogue**, from the person's browser, after a 400 ms pause and 3+ letters,
     unless our answer is already certain (the top local result is exactly what was typed, title or
     title + artist, *and* someone on Shades listed it or it's on the India chart). At most 12
     calls a minute per person, one at a time, answers remembered for the session; a refusal or
     failure makes it rest for a minute.
  3. **MusicBrainz through our server**, only when Apple can't answer (refused, resting, failed or
     found nothing) and our index has fewer than 3 real answers.
  4. The typed text, always offered last.
- **Ranking:** how well a result answers the typed words (exact title, or title and artist,
  first; exact artist name — "drake" is Drake, not Nick Drake — above partial; scattered words
  last), then how many people on Shades list it, then Apple's India chart, then Apple's order
  (popularity in India), then our index's order, then MusicBrainz's. The same song from two
  sources is one row.
- **The picker** is a plain text box until you type (ArrowDown on the empty box browses "Popular on
  Shades"). Once the order is final the best real answer is highlighted and is what **Enter
  takes**, with a short press animation (none under reduced motion); until then no row looks
  chosen and an early Enter waits (up to 3.5 s, then takes the best row there is). A loose match is
  never taken by Enter: with no real answer, Enter takes the typed text. Arrow keys move, Escape
  closes the suggestions, and the panel scrolls so open suggestions are fully on screen.
- **Picks from Apple** (`provider: 'itunes'`, Apple's id): the server looks the id up at Apple
  itself (titles and covers never come from the browser) and, when the catalogue already has the
  same song, album or artist from another source (same cleaned title and main artist name), uses
  that item, so two people picking one song always match.
- Titles always come from the provider (search cache or lookup by id), never from the client.
- Songs: many recordings of one song resolve to the same catalogue item (same cleaned title + main
  artist).

### 5.3 Catalogue and enrichment

- `CatalogItem` collection: one document per provider item with kind, provider, providerId, title,
  subtitle, year, language, genres/tags, `creatorIds` (artist for albums/songs, director for films,
  author for books) and `userCount`.
- Saving a shade enqueues a BullMQ job that enriches new items (tags, creators, year, language). In
  `dev:local` (no real Redis) the job runs in-process.
- `userCount` is recounted from the shades themselves after every save, shade delete and account
  delete, so it stays exact without transactions.
- The Gemini embedding pipeline is kept but **off by default** (`SHADE_EMBEDDINGS=false`), because
  provider terms restrict feeding their data to AI models. When on, only MusicBrainz, Open Library
  and text items are embedded (never TMDb). "Same corner" (6.1) works from genres/tags, era and
  language without it.
- API: `GET /shades` (definitions, public), `GET /catalog/search?kind=&q=[&source=local|live]`
  and `GET /catalog/popular?kind=` (account; 5.5), `GET|PUT|DELETE /users/me/shades/:shade`.

### 5.4 Migration from v1

There are no real users. Drop v1 shade data, remove the Hobbies and Mood shades, rename Cinema to
Film. The Letterboxd/Goodreads importers stay parked.

### 5.5 The local music index and the nightly reconcile (Phase 12)

**Index.** Popular artists, albums/EPs and songs live in `CatalogItem` itself (`source: 'import'`),
keyed by MusicBrainz ids, so an imported item and a live pick are the same item.

- **Importer** (`npm run catalog:import`, or the worker every 30 min when
  `CATALOG_IMPORT_ENABLED=true`): a work list of artists from ListenBrainz sitewide charts (6 ranges)
  and the artists behind the sitewide top songs and albums, plus the editable starter list
  `backend/src/constants/catalogSeedArtists.json` (mostly Indian artists, resolved on MusicBrainz by
  exact name; a single Indian artist wins a shared name; ambiguous names are skipped and listed in
  the admin status). Starter and admin-added artists go first.
- **Indian share.** ListenBrainz's charts hold almost no Indian music (its top 1,000 artists by
  country list 553 from the US and none from India), and Indian artists have small counts (an Indian
  artist's 20th song has ~100 listeners). So after the starter artists, Indian and other artists are
  taken **interleaved**, so that Indian artists hold about `CATALOG_INDIAN_SHARE` (default 40%) of the
  items imported at every point. An artist is Indian when it is on the starter list or MusicBrainz
  gives its area as India or Pakistan. Artists recorded with an Indian artist are queued as probably
  Indian (Bollywood and Punjabi music is very collaborative) and confirmed by their area; either side
  gives way when it has nobody left.
- **No listener floor** (owner, Phase 12): the target and the listener order bound the index.
  Measured on 20 artists, a small global artist's top 20 songs still have 80–1,600 listeners and an
  Indian artist's 20th song ~100, so a floor would remove almost only Indian music. Old English
  songs need no year rule: a Beatles song has hundreds of thousands of listeners, an obscure 1974
  B-side almost none, so it comes last.
- For each artist, 2 ListenBrainz calls give their top albums/EPs and top songs (one per song across
  recordings), with listeners, genres/tags, year and covers: **12 albums and 20 songs, or 20 and 50
  for an Indian artist.** Artists they record with join the work list. It stops at `CATALOG_INDEX_TARGET` music items (default 50,000), a deadline or an
  artist limit, and carries on from where it stopped. It needs `LISTENBRAINZ_TOKEN` (5.2) and stops
  cleanly with that message without one. Measured: 100k items ≈ 93 MB data + 15 MB indexes.
  **First full import (28 Nov 2026, local database):** 50,000 items in about 3 h of importing —
  36,582 songs, 10,455 albums and 2,963 artists; 19,321 (39%) from Indian artists, 30,726 from
  others. Storage 62 MB data + 42 MB indexes. Covers on 87% of albums and songs. About 7,500 artists
  were still waiting in the work list when it hit the target, so raising the target carries on.
  **Second import (29 Nov 2026):** target raised to 150,000 for the rest of the global queue, plus 80 more
  Indian starter artists: 150,029 items (101,404 songs, 41,758 albums, 6,867 artists); 20,450 (14%)
  from Indian artists, because the supply of Indian artists ran out. 183 MB data + 119 MB indexes.
  About 15,000 artists still waiting (mostly collaborators found along the way).
- **Obscure-artist cleanup (one-off, `scripts/catalog-prune.js`):** the import imports the biggest
  artists first, so few obscure ones were imported (a sample overstated this, being weighted toward
  small artists). An artist and their items are removed only when **all** hold: area is a country
  outside South Asia (a city area, no area, or a South Asian one is never judged); nobody picked
  any of their items; not in the starter list, not an Indian artist and not credited next to
  one; fewer than 5,000 ListenBrainz listeners; fewer than 10,000 YouTube subscribers (or no
  channel found; channels hiding subscribers count if they have 5M+ views); fewer than 5,000
  English Wikipedia views in the last 12 months (or no article). A failed lookup keeps the artist.
  Placeholders ("Traditional", "Jane Doe", `[unknown]`…) are removed whatever else is true. `plan`
  writes the decisions to a file, `apply` re-checks picks, saves a backup and deletes, `restore`
  puts the backup back. Removed artists are marked `removed` and never imported again. First run:
  22 artists and 470 items (0.3%), after four artists who look South Asian were kept by hand.
  Signals come from `signals.js` (YouTube Data API v3 `channels.list`, Wikidata, Wikimedia page
  views) and are not stored: YouTube asks stored API data to be refreshed or deleted. Spotify's
  artist followers and popularity were removed from its API in Feb 2026, so Spotify can't be used.
- **Rank:** `rankScore = (listeners + 100) × 10^boost`, boost 0–3 set by admins.

**Search** (`GET /catalog/search`):

- Every item keeps `searchKeys`: 1–10 character prefixes of every word of its title, artists and
  aliases, in one indexed field. A query becomes prefix tokens and one `$all` lookup.
- **Order:** items Shades users picked first (most picked first), then the rest by rank. An exact
  title counts like 10× the listeners and a title starting with the query like ~3×. Measured on
  100k synthetic items: p95 1.9 ms. Local results are cached 2 minutes, so a new pick shows up fast.
- `source=local`: index only, for every keystroke (240 a minute per person). `source=live`: the
  provider only, silent (`[]`) on failure or after 2.5 s. No `source`: music gives local results,
  plus MusicBrainz below them only when local finds fewer than 3, silently.
- `GET /catalog/popular?kind=`, "Popular on Shades" before typing: trending (picks in the last 7
  days), then most picked, then (music) the most listened.
- Typed items are never search results. Atlas Search (typo tolerance) stays a later option.

**Typed items:**

- Cleaned for identity (`typedKey`): case, accents, punctuation, a leading "the", "&" as "and",
  versions ("(Remastered)", "(Live)", "- 2011 Remaster") and "feat./ft." are ignored.
- Songs and albums typed as "Title - Artist" or "Title by Artist" become `title|artist`.
- Text an earlier merge folded into a verified item (an alias) resolves straight to that item.

**Nightly reconcile** (03:15 IST; `npm run catalog:reconcile` locally):

- Goes through typed music items people list, most listed first. Each is checked against the local
  index, then MusicBrainz (up to `CATALOG_RECONCILE_MB_PER_RUN` searches; typed "Title - Artist"
  uses a fielded title + artist query).
- It **auto-merges only when unambiguous:**
  - with an artist typed: exactly one item with that title by that artist;
  - otherwise one item with that title, or one with at least 10× the listeners of the next, **and**
    that item has ≥ 500 listeners or Shades picks. Songs and albums with no artist typed must also
    have been checked on MusicBrainz.
- **A merge:**
  - moves every pick at the same rank, drops a duplicate if the person already listed the target,
    and re-ranks;
  - bumps the shade version (match and card caches refresh) and recounts both items (rarity and
    matching never double count);
  - keeps the typed text as an alias and the typed item with `mergedInto`;
  - writes an audit row (`via: job`) and an `auto-merged` review row admins can **undo**.
- Anything else close goes to the admin **possible matches** list (`CatalogMatchReview`), with each
  candidate's reason: exact, same title / other artist, close spelling.
- Typed items that look like typos of each other (edit distance 1–2) go to the list as
  **duplicates**, never merged automatically.
- Re-checks come after 1, 3, 7, then every 30 days. An item an admin dismissed or un-merged is
  never re-checked.

**Freshness:**

- Picks join the index at once (search keys are written on save).
- Trending is recounted daily at 03:05 from list entries' `addedAt`.
- Listeners are refreshed weekly (Sundays 04:30, batches of 1,000).
- New albums/EPs from the last 14 days by the top 2,000 indexed artists and every picked artist are
  checked weekly on MusicBrainz (Saturdays 02:00, about 1.5 s per artist, no live or compilation
  releases).

**Admin API** (`/admin/catalog/*`; the screen is Phase 12 part B):

- `status`; `reviews` (list, merge into a candidate, dismiss, undo).
- `items` (search with boost and listeners) and `PATCH items/:id {boost}`.
- `index {ref}`: add an item by MusicBrainz link or id; an artist also jumps the import queue.
- `jobs/:job`: run now, queued with the worker, or in-process and bounded without one.

---

## 6. Matching

Computed server-side for a viewer A and a person B, on demand, cached, and invalidated when either
edits a shade.

### 6.1 Signals (for each shade both have filled)

1. **Same item** — the strongest signal, weighted by rarity:
   `idf(item) = ln((N + 1) / (n + 1)) + 1`, where N = users with that shade and n = users who list the
   item. Higher ranks count slightly more.
2. **Same creator** — e.g. A lists an artist and B lists that artist's album; both list films by the
   same director. Roughly half the weight of a same item.
3. **Same corner** — overlap of genres/tags, era and language (plus embedding similarity only if
   `SHADE_EMBEDDINGS` is turned on; see 5.3). Low weight.

### 6.2 Output

- `percent` (0–100) overall, averaged over shades both have filled, plus per shade.
- **Calibration targets** (enforced by `backend/src/services/matching/score.test.js`): identical
  lists → 100; one shared *rare* item → ≥ 50; no shared items but similar genres → 10–35; nothing in
  common → under 10. Measured on the fixtures (60 people per shade): identical 100, one item 2 people
  list 61, one item 3 people list 53, one item 40 people list 18, same corner only 18, nothing 0.
- **Formula (Phase 5)**, per shade both have filled (`services/matching/score.js`, `WEIGHTS`):
  - item weight `w = idf(item) × rankWeight(rank)`, `rankWeight = 1 + 0.25·(5 − rank)/4` (1.25 for #1,
    1 for #5); `norm = √(Σw_A · Σw_B)`
  - shared items: `Σ √(w_A·w_B)`; shared creators (from pairs of *different* items: an artist and
    their album, two films by one director): `0.5 · √(w_A·w_B)` each
  - `items = max(min(1, (shared + creators) / norm), floor)`, where a shared item sets
    `floor = 0.1 + 0.65 · rarity^1.5` (a shared creator half that), `rarity = 1 − ln(n)/ln(N)`
  - `corner = tagSim · (0.6 + 0.25·eraSim + 0.15·languageSim)`, each sim = ½ Jaccard + ½ overlap
    coefficient; era and language alone never count
  - `shade score = 1 − (1 − items)·(1 − 0.35·corner)`; `percent` = mean of shade scores × 100
- Cached by (viewer, person, both shade versions), so editing a shade invalidates it. Only viewers who
  can open full profiles get a match; `POST /match/priorities` scores up to 200 people at once.
- `reasons[]`, strongest first, shown as sentences:
  - "You both put *Paris, Texas* in your top 5. Only 3 people in Delhi did." (the "only N" clause only
    when N ≤ 10 **and** at least 30 people have that shade, the rarity threshold in 6.3)
  - "You both love Wong Kar-wai."
  - "Different picks, same corner: dream pop and shoegaze."
- `shared[]`: the shared items, for profiles and result cards.

### 6.3 Rarity (for shade cards)

- For each user shade: mean `idf` of their items → percentile among users with that shade →
  "Rarer than 84% of Delhi".
- **The line on a card** (Phase 12b): a percentile of **70 or more** shows "Rarer than 84% of Delhi".
  Otherwise, the person's rarest pick, if 2 to 10 people list it (the match clause's "only a few"
  bound): "Only 4 people in Delhi have “Masaan” in their list". An item only the person themself
  lists never gets a line (owner: it reads oddly). Otherwise "Founding dot #23", else "One of the
  first {n} dots in Delhi".
- The percentile exists only once that shade has ≥ 30 users; before that the rarest-pick and founding
  lines apply.
- Percentile = the share of *other* people with that shade whose mean idf is lower (ties share the
  lower value). Recomputed hourly by the `rarity-recompute` job and cached; development computes on
  demand with a 1-hour cache.

---

## 7. The map: one instance, two modes

### 7.1 Shell

- **Mobile first (Phase 38c):** every screen is checked at 360 × 740 and 390 × 844. Bottom sheets
  sit above the phone keyboard and inside the visible area (VisualViewport API), and a focused
  field's whole control scrolls into view.
- **One Mapbox map instance for the whole app**, mounted in a persistent root layout and never
  recreated while moving between routes. Profiles, chat, settings and connections open as panels over
  it: bottom sheets with snap points on mobile, a ~420 px side panel on desktop. The admin console may
  be a separate route with its own small map.
- Top controls: mode toggle **People | Events** (People by default) with the **stats button**
  beside it (Phase 37, §7.5), shade chips
  **All · Music · Film · Books** (Other shown faded; hover, focus or a tap shows "Coming soon"),
  notifications bell, account.
- Mode, shade and the selected person or event are kept in the URL so every state can be linked.
  Format: `/?mode=events&shade=music&event=<id>`; defaults (People, All) are omitted and each change
  is a history entry, so Back undoes it.
- Sign-in and onboarding are panels over the map too. Only `/admin` is a separate page. On desktop
  (Phase 36) sign-in, the profile steps, onboarding and the welcome boxes open as **one centred box**
  over the dimmed globe instead of the side panel; phones keep the bottom sheet. Toasts sit top
  centre.
- Until Phase 8 gives events shades, Events-mode chips map to event types on the client
  (Music → music, Film → film-art, Books → books).
- The intro's pick preselects the chips: one shade selects that chip; several, or Skip, select All.

### 7.2 People mode: three zoom tiers

Thresholds are starting values and live in one config file (`frontend/src/map/people/config.js`)
so they can be tuned. People mode opens at zoom 10, on the taste labels.

| Tier | Zoom | What is drawn |
|---|---|---|
| **1 · Taste labels** | < 10.5 | One label per **area group** (H3 res-6): an item people there love, **cycling every ~3.5 s**, subtitle "{locality} · {count}". At most ~20 labels on screen, chosen by count, never overlapping |
| **2 · Dot cloud** | 10.5–13.5 | Every person as a GPU-drawn dot. Usernames as Mapbox symbol labels with built-in collision; priority = match score with the viewer (stable random before Phase 5 or for visitors) |
| **3 · Close up** | ≥ 13.5, max ~15 | Dots plus up to ~15 label pills "{username} · {their #1 item in the active shade}", best matches first |

- **Which items appear on tier-1 labels:** prefer items *distinctive* to that area (share of people
  here who list it ÷ share across NCR), not the most popular overall. With fewer than ~5 people in a
  group, rotate through all their items. In "All", rotate across shades with a small shade icon
  (music note, clapperboard, open book: the same icons as the rest of the app).
  In groups of 5 or more, an item needs at least 2 people there to be ranked by distinctiveness.
- **Merging clusters when zooming out (Phase 10).** From zoom 10 up every local area has its label.
  Below 10, local labels that would collide on screen are replaced by their **region** label (Central,
  South, North, East and West Delhi, Gurugram, Noida, Ghaziabad, Faridabad: each area belongs to the
  nearest region anchor), and when even the three biggest regions can't fit, by one **Delhi NCR**
  label with the total. Region and NCR labels are compact (name and count; no cycling item line). The
  number on a merged label is always the sum of what it merges. Decided when the camera settles (§17), on the device,
  from the same area data. Tapping a region flies in so it splits into local areas (no list); tapping
  Delhi NCR flies in to the regions; only local labels open the area list.
- **A living globe (Phase 38a):** from zoom **11.5** each dot is the person's avatar in a ring of
  their shade's colour (cyan music, pink film, amber books; in All, their first filled shade; your
  own in pink with a white edge), drawn by Mapbox as GPU icons with the plain dot underneath as a
  fallback. Taste labels carry three faces of the people there. Every ~4 s three people in view
  softly light up (CSS glows, so the map doesn't redraw; skipped on low-end phones, Phase 38b), and every **6 s** one speech bubble rises over someone in view ("@name · their
  #1 pick", tap → preview; never over a label or off screen; not at close-up zoom, where pills
  name everyone). Both pause while the camera moves, in hidden tabs and behind panels or the intro,
  and are off with reduced motion. Thresholds in `map/people/config.js`.
- **"#1 item" of a shade** = rank 1 of its first non-empty list (Music: artist, then album, then song).
  In "All", pills show the #1 of the person's first filled shade (Music, Film, Books).
- **API:** `GET /people/dots?shade=` (compact rows: id, username, avatar, pos, shades filled, #1 item
  per shade, founding number, guest, pronouns, locality, area), `GET /people/areas?shade=`,
  `GET /people/stats`. Public; blocks applied per viewer after the shared cache. `pos` is the only
  location sent.
- **Taps:** tier-1 label → camera flies in and an **area sheet** lists the people there, sorted by
  match (virtualised list). Dot → **preview sheet**: avatar, username, pronouns, locality, top picks per
  shade (Phase 11: every pick `/people/picks` has for that shade, comma-joined on one truncated line,
  not just the single #1 item), and either the match line or the gate prompt. A static stranger-safety
  note sits below (not shown on your own preview). Each dot has an invisible hit area about 3× its
  size, and its username label is tappable too; where hit areas overlap, the nearest dot wins (Phase 10).
- **Area picks (Phase 37):** the area sheet's header shows the area's top 3 distinctive picks as
  chips ("loves · Kayan · Masaan · Murakami", each with its shade icon); a chip opens who picked
  it (§7.5).
- **People lists follow the shade chip (Phase 10).** In "All" a row shows each shade's #1 item on one
  line. With a shade chip on, a row shows only that shade, still one line: one list's top 2–3 titles,
  titles only ("ALBUMS Blonde, AM, In Rainbows"). Rows rotate through the lists every ~3.5 s (Music:
  albums → artists → songs; Film: films → directors; Books: books → authors), each person starting on a
  stable random list so the column looks varied; static with reduced motion. Titles come from
  `GET /people/picks?shade=&ids=` for the rows on screen (≤ 100 ids; top 3 per list; public, the same
  for visitors; blocks applied; only people on the globe in that shade).
- **"☰ N here" (Phase 10):** a pill under the globe button in People mode counts the other dots in
  the settled view (not your own). It opens a list with two tabs: **In view** (everyone else in the
  view when it was opened, by match) and **Near me** (everyone by distance from your own dot, "~3 km"; without
  a dot, a prompt to light one). Kept in the URL as `?list=view|near`. Distances use dot positions,
  never raw coordinates (§18).
- **"Quiet here" (Phase 11):** when the settled view at city zoom has nobody else in the current
  shade (People) or no plan matching the filters (Events), a pill in the "☰ N here" slot (People;
  the two never show together) or beside the locate button (Events) says what is nearest to where
  you are looking and how far: "Quiet here · 14 dots in Saket ↗ 4 km", "No plans here · 3 in Hauz
  Khas ↗ 6 km"; the arrow points at it. Tapping flies there (people: into that area's dots; plans:
  framing the nearest plan and any within 1.5 km); reduced motion jumps. It appears 0.5 s after
  the camera settles, is worked out on the device from what is already loaded (never during
  movement, §17), and is not shown when there is nothing anywhere, at globe zoom, or while a card,
  sheet or list is open. The camera never moves without a tap.
- **Search (Phase 10):** every people list (area sheet, In view, Near me) has a username search box. It's
  case-insensitive, matches anywhere in the name and ignores a leading @. In the area sheet it looks
  inside that area; in In view it looks at everyone on the map (so a person can be found from
  anywhere); Near me already holds everyone. Esc clears the text before it closes the panel.
- **Gate prompt** (viewer has no account or no filled shade): "Fill any shade to see what you and
  @riya share." → sign-in or the short onboarding. Such a viewer has no items yet, so there is no shared
  count; when @riya's #1 item is listed by only a few people (the "only N" rule) the prompt adds "Their
  #1 film, *Masaan*, is listed by only 4 people in Delhi."
- Viewers who can see matches get "{percent}% match · {strongest reason}" in the preview; labels, pills
  and the area sheet are ordered by match (scores fetched for people in view when the camera settles).
- Your own dot is highlighted (pink). Founding dots get a subtle marker.
- Empty shade → designed empty state: "No film dots yet. Be the first."

### 7.3 Claim your dot (launch mechanic, not invite-only)

- **A dot appears once someone has a location and at least one filled shade.** That is "claiming your
  dot".
- HUD line: **"{n} anons putting Delhi on the map"** ("1 anon" for one) and a **Claim your dot**
  button for visitors. Signed-in people (Phase 36) get a **"light your dot" checklist** instead:
  Shade, Area, then **Fist bump** (Google users; done once they have sent a bump or have a
  connection) or **Google** (guests: "Save with Google"), with the next step as the button, until all
  are done.
- **First-run tips (Phase 36):** three one-time hints above the HUD (what area labels mean, tap a dot,
  the shade chips), once per device, for a signed-in person when nothing else is open. The milestone text ("N more to 1000") was dropped in Phase 10; the
  server still returns `nextMilestone`.
- A dot is hidden while its owner is a guest inactive for more than 14 days.
- **Founding dots:** the first 100 Google users to complete a shade get `foundingNumber` 1–100, shown as
  a badge on the profile and the shade card. A guest who upgrades gets the next number if still under
  100.
- Counts include only real, active users. Demo users never count and never appear in production.
  (In development the HUD adds demo users so the local globe isn't empty; a hover tooltip says how many.)

### 7.4 Events mode

- The existing event signs, live dot, count pills, time scrubber, Surprise me and Near me, restyled
  for v3.
- Window chips: **Today · Tomorrow · This weekend**. "This weekend" is the Saturday–Sunday on or after
  today; on a Sunday it means today. The API takes `from`/`to` (or `window=`) and defaults to today;
  "Today" leaves out what has already ended. The window is in the URL (`?when=tomorrow|weekend`). The
  scrubber works within the selected day; for the weekend it has a Sat | Sun switch.
- No shade chips in Events mode (Phase 11): events are social plans; they're filtered by their own
  admin-made **kinds** (event types). The type filter takes several at once (`?types=<id>,<id>`).
- **Bottom dock (Phase 11):** only the dice (Surprise me), the count ("18 plans today in Delhi NCR")
  and a **Plans** button whose badge counts the active filters. Everything else lives in the Plans
  panel.
- **Plans panel** (`/plans`, a panel over the events globe): the title with the **All plans | Near me**
  switch at its right; a search box (this list only); then two collapsed controls: a **When** pill
  ("Today (18) ▾", opening Today · Tomorrow · This weekend · Next 7 days, each with its count) and a
  **Filters** button (badge = how many are on) that opens inline: Kind (only kinds with plans in the next
  30 days, plus any already picked), Price (Any · Free · Paid; `?price=free|paid`), "At a time" (the
  scrubber) and Clear filters. The When counts come from one "next 7 days" request and follow the Kind
  and Price filters, so each number matches its list. Filters are in the URL, so they apply to the globe
  too. Above the list: **Groups that keep hosting**. The list header reads "22 plans · Sort: Popular ▾"
  (Popular is the default, ties soonest first; also Soonest and Nearest). "+ Add an event" is at the
  bottom.
- **Near me (Phase 11):** the locate button asks for the location once, then frames you and the
  nearest one or two plans (within 25 km; otherwise the single nearest) and opens Plans on Near me,
  nearest first with distances ("900 m", "2.4 km"). A location the browser had already allowed only
  places the "you are here" dot: it never moves the map or filters anything by itself. The location
  stays on the device (§4.5).
- **Same place (Phase 11):** plans within 30 m share one sign ("Depot48 · 2 plans"), live first then
  soonest; tapping it opens a short list of them. Cluster bubbles count plans, not places.
- Event card keeps: details, directions, source link, I'm in, Save, and "who's going" (block-aware):
  everyone sees how many are going; signed-in people also see a few faces, never anyone blocked
  either way. A signed-in viewer with a shade also sees **"3 going also love *Prateek Kuhad*"**
  (Phase 37): the viewer's pick the most goers list, and how many (goers are active people other
  than the viewer, minus blocks; shown from 1). The event page shows the same line, and the Plans
  panel gets a **For you** sort (people with a shade only): plans with more such goers first, then
  the Popular order. Weekly events show "Every Tue · Sat". A **Share** button shares the `/e/` link. It
  also links to **More details** (Phase 11).
- **Event page** (`/e/:key`, Phase 11): a panel over the events globe, which flies to the event.
  Status (Live now / when), title, venue and distance, **I'm in** and **Take me there**, then **Share**,
  Save and **Add to calendar** (an .ics file), the organising group, who's going (signed-in viewers
  can open the list), description, kind, price, next dates, the source post. Shared links open here
  directly, with no intro.
- **Organising group page** (`/g/:slug`, Phase 11): name, what they do, Instagram / WhatsApp /
  website, counts (upcoming, held lately, went), and Upcoming | Past plans.
- "Add an event" (with `FEATURE_EVENT_SUBMISSIONS`) opens the submit form as a panel over the map.

### 7.5 Stats: Delhi's top picks (Phase 37)

- A chart button next to People | Events opens `/stats` (a panel over the People globe; visitors
  get the "find your people" sign-in). Music / Film / Books tabs and an **All time | This week**
  switch ("This week" counts picks added in the last 7 days; with none, "Nothing new this week
  yet" and a button back to all time).
- Each list (artists, albums, songs; films, directors; books, authors) shows its **top 5** picks
  among people on the globe, with how many list each; only picks **2+ people** list. Rows show
  the rank, the cover tile (§5.2 rules), title, subtitle and count, and a "you" tag on the
  viewer's own picks.
- A row opens `/stats/item/:id`: who on the globe lists it, best match first (the people list
  used elsewhere); a person opens their preview on the globe.
- API (accounts only): `GET /people/top?shade=&period=all|week` → `{ shade, period, lists: [{ id,
  items: [{ id, kind, title, subtitle, thumbUrl, count }] }] }`, shared 10-minute cache;
  `GET /people/by-item/:itemId` → `{ item, people: [{ id, rank, list }] }`, minus blocks either
  way, up to 500. `/people/areas` items are `[title, kind, id]`.

---

## 8. Profile page

- Route `/u/:username`. Opens as a panel over the map and also works as a direct link.
- Shows: avatar, username, pronouns, locality, founding badge, each filled shade (ranked lists,
  tinted by the shade's own accent — Phase 11, the same cyan/pink/amber as the share cards and the
  intro's shade chips), the match block (if the viewer qualifies), and buttons **Fist bump**,
  **Interlinked test** (Phase 11: shortened from "Take the Interlinked test with me" so it sits on
  one line next to **Share my card**), **Share**.
- Socials only for accepted connections. The server enforces this and the gate: viewers who don't
  qualify receive only the preview fields.
- **Shades | Events toggle** (Phase 11): the shades section sits behind a two-way toggle with
  **Events**. The choice is remembered per device (`ui.profileTab`); the dot preview's count line
  opens the profile straight on Events. Events has three sections, each hidden when empty:
  **Going** (upcoming events the person is in), **Interested** (events they've saved that are still
  ahead, minus the ones they're going to) and **Been to** (dates they said they were in for that
  have ended, last 60 days, newest first, up to 20 per list). "Been to" is built from "I'm in"
  taps, so it means "said they were going", not a verified check-in. Signed-in viewers only (like
  "who's going"; signed-out viewers see a sign-in prompt); blocked either way → hidden; the person
  can hide all three with one switch (Settings → Plans, `showPlans`) and still sees their own.
  `GET /users/:username/plans` → `{ visible, hidden, items, interested, past }`.
- The dot preview (spec §7.2) adds one line for signed-in viewers who can open profiles — "2 going
  · 1 interested · 5 been to" — and nothing when the person keeps events private or has none.
- Server-injected meta tags and an OG image for link previews (11.4).

---

## 9. Fist bump

- **Google users only, both to send and to receive.**
- On a guest's profile the button reads "Guest dot · can't receive fist bumps yet". The attempt is
  counted, and the guest sees: "2 people wanted to fist-bump you. Save your dot with Google to receive
  them." **[default]**
- Optional note ≤ 140 chars (filtered). Limits: 20 sent per Delhi day, 50 pending.
- One bump per person per direction every 30 days (after it expires or is withdrawn). If both people
  bump each other, they connect at once.
- The first fist bump requires at least one social: accepting a bump only reveals socials.
- The recipient can **Fist my bump** (accept) or ignore. Ignoring is silent; pending bumps expire after
  30 days. The sender can withdraw. **[default]**
- Once accepted, both see each other's socials, plus a "Chat · coming soon" placeholder. The 1:1 chat
  backend stays, behind a feature flag.
- Connections list in the account panel, with a silent "Remove connection". Block and report on every
  profile; a block ends pending bumps and the connection both ways.
- "Google user" means a full account (role user or admin); guests are role guest.
- API: `POST /fistbumps`, `GET /fistbumps/incoming|outgoing`, `POST /fistbumps/:id/accept`,
  `DELETE /fistbumps/:id` (withdraw), `GET /connections`, `DELETE /connections/:userId`. Statuses:
  pending, accepted, withdrawn, expired, ended.

---

## 10. Notifications

- **In-app:** `Notification` documents (type, actor, data, readAt). Bell with unread count, delivered
  live over the socket server shared with Base chat.
- **Types:** fist bump received, fist bump accepted, Interlinked result (someone took your test),
  "people wanted to fist-bump you" (guests), event submission approved/rejected, and for admins: new
  submission.
- **Email** (Google users only): fist bump received, accepted, Interlinked result, submission
  decisions. Per-type unsubscribe link (signed; one click; also `List-Unsubscribe` headers) and
  per-type switches in Settings. At most 5 emails per user per Delhi day; in-app notifications are never
  capped. The provider sits behind an adapter: `console` in development and tests, Resend's HTTP API
  in production (`EMAIL_TRANSPORT`, `RESEND_API_KEY`, `EMAIL_FROM`).
- API: `GET /notifications` (newest 50 + unread count), `POST /notifications/read` (`ids` or
  `all`). Socket events: `notification`, `notifications:unread`, `notifications:changed`.
  Notifications are kept 90 days.

---

## 11. Share loop

### 11.1 Shade card

- 1080 × 1920 PNG (story size), one per shade plus an "all shades" variant.
- **Typographic, with a small cover tile on each row that has one** (owner, Phase 12b): album and
  song covers, film posters, book covers. Artists, directors and authors have no tile; in a list
  where some rows have one, the others keep an empty gutter so titles line up. The server fetches
  each cover (only coverartarchive.org, image.tmdb.org and covers.openlibrary.org over https; 4 s
  each, 6 s for the card, 400 KB, JPEG/PNG/GIF only) and a missing one is simply left off; such a
  card is cached for 10 minutes instead of a week, so the cover comes back soon.
- Contents: username, avatar, ranked top-5 lists, archetype name plus one line, the status line
  (6.3), a small **plain, unlit** NCR outline (our own simplified SVG, not a map screenshot), and a
  short link to their profile. **No location of any kind** (owner, Phase 12b): no locality text and
  no lit area.
- **Archetypes:** a fixed list of ~30 in `backend/src/constants/archetypes.json` (id, shade, name, one
  line, signal tags; **DRAFT**, the owner rewrites it). Gemini (`gemini-3.5-flash-lite`, configurable)
  picks one id from the shade's list given the items and tags, as strict JSON constrained to the ids.
  Only items are sent, never anything about the person, and **film shades are rule-based only** (TMDb
  reserves AI uses of its data). The pick runs in the background when a shade is saved (it takes a few
  seconds) and is cached per shade version; cards never wait for it and use the rule-based pick (tag
  overlap, catch-all when nothing matches) until it is ready or if it fails. Archetypes are playful
  about taste only; never about religion, region, caste, community, gender or appearance.
- Rendered server-side (satori → SVG → resvg → PNG) and cached (by everything drawn on the card).
  Fonts are embedded (Rajdhani, Inter, JetBrains Mono, Noto Sans Devanagari; all OFL). Every text has a
  character budget and ends in "…", so long and Devanagari titles never overflow. The all-shades card
  shows each shade's top 3 and archetype name.
- The NCR outline is drawn from our own 14-point launch hull (not OpenStreetMap data), plain and
  unlit. (Phase 12b: it used to light the person's res-6 area.) The public profile link preview's
  footer says "Delhi NCR", not the person's locality.
- **Who can get which card:** your own shade and all-shades cards need your account
  (`GET /cards/me/:shade.png`, they carry full lists); OG images are public with preview-level
  information (`/cards/og/u|i|e/…`); Interlinked result cards are public behind an unguessable id.
- **Sharing:** Web Share API with the image file where supported (straight into Instagram stories on
  mobile); otherwise download plus copy link.

### 11.2 Interlinked test

- Any account can create its test link `/i/:code` (one per user, reusable).
- A friend opens it: "How interlinked are you with @kabir?" → short onboarding (guest or Google) →
  fill any shade (suggest the ones @kabir has) → result.
- **Result:** match percent, shared items, top reason, and a verdict: **Interlinked** (≥ 70),
  **Within baseline** (40–69), **Off baseline** (< 40). **[default thresholds]**
- A result card image (both usernames and the percent) with a share button. The test's creator gets a
  notification (and an email). The result screen offers a fist bump (Google rules apply).
- Creating a test needs a filled shade; taking one needs an account with a filled shade. The owner
  can't take their own test; blocked either way → not found. The latest result per taker is kept.
- API (behind `FEATURE_INTERLINKED_TEST`, on since Phase 6): `POST /interlinked`,
  `GET /interlinked/:code`, `POST /interlinked/:code/take`, `GET /interlinked/results/:id`.

### 11.3 "Delhi's shade" charts (admin)

- An admin page that renders weekly chart images for the owner's Instagram: top items per shade
  overall and per area, rarest items, new dots this week.
- Only items listed by ≥ 3 people are shown, so no individual is singled out. **[default]**
- Built (Phase 9): the Charts tab on `/admin` draws 1080 × 1350 PNGs with the share-card renderer.
  Top and rarest can be narrowed to one list (e.g. Artists) and to an area; an area is offered only
  when ≥ 3 people there have the shade. "New dots this week" counts dots (location + a filled shade)
  created in the last 7 days, with areas of ≥ 3 new dots. Demo users never count in production.

### 11.4 Link previews

- The SPA cannot produce link previews on its own. Express serves `index.html` for `/u/:username`,
  `/i/:code` and `/e/:id` with injected (escaped) `og:` and `twitter:` meta tags and an OG image URL
  (1200×630). No full SSR. Unknown or missing targets get the default tags.
- In production Express serves the whole built frontend (`FRONTEND_DIST_DIR`, default
  `../frontend/dist`) with an `index.html` fallback, so one server answers crawlers and people. If
  the frontend is hosted elsewhere (`SERVE_FRONTEND=false`), that host must proxy `/u/*`, `/i/*` and
  `/e/*` to the API. The web app's `/e/:id` opens the event card on the map.
- Analytics hooks (no-ops until Phase 9): `test_created`, `test_opened`, `test_completed`,
  `card_shared`.

---

## 12. Base chat

- One public room. Visitors can read recent messages; guests and Google users can post.
- Realtime with Socket.io (JWT checked on connect), shared with notifications.
- Text only, ≤ 500 chars. Links appear as plain text (no previews). Rate limits per user: 1 message
  per 3 s and 30 per 10 min. Profanity filter.
- Report a message (once per person); admin can delete messages, mute users (24 h or permanent) and
  turn on slow mode (1 message per 30 s per person, server-enforced). Reports are counted and shown to
  admins; nothing is hidden automatically.
- History kept 30 days (MongoDB TTL index), paginated newest first (50 per page).
- **Who sees what:** visitors read the shared newest page, refreshed every 15 s while the panel is open
  (no anonymous sockets); signed-in people get messages live over the socket while the panel is open.
  New messages are sent socket by socket, skipping anyone blocked with the author, and history hides
  blocked people both ways.
- Posting is over REST (`POST /base/messages`); refusals carry a code (`EMPTY`, `TOO_LONG`,
  `PROFANE`, `MUTED`, `RATE_LIMITED` with `retryAfter`). Text only: control characters are removed,
  links stay plain text.
- API (behind `FEATURE_BASE_CHAT`, on since Phase 7): `GET /base/messages?before=`, `GET /base/state`,
  `GET /base/latest` (newest time, for the unread dot), `POST /base/messages`,
  `POST /base/messages/:id/report`; admin: `DELETE /base/messages/:id`, `POST /base/mute/:userId`,
  `PUT /base/settings`, `GET /base/reports`. Socket: `base:join` / `base:leave` from the client;
  `base:message`, `base:deleted`, `base:muted`, `base:settings` from the server.
- The Base button sits in the top bar next to the bell, with an unread dot.
- **Named /b/ in the UI (Phase 10):** header "/b/ · GC no one asked for", "try to follow the rules of internet" (links to TV Tropes). Message actions open as a popover; a profile opened from /b/ closes back to /b/ at the same message.

---

## 13. Events

- Event types get a `shade` field: Music → music; Film & Art → film; Books → books; all others →
  other. The admin can change it.
- Lifecycle: `draft → published | rejected`, plus `cancelled`. `origin: admin | submission | import`.
- **Organising groups** (Phase 11): the communities behind events (a run club, a book circle), not
  groups of Shades users. Fields: name, slug, what they do (≤ 600, profanity-checked), emoji, colour,
  links (Instagram handle, WhatsApp group invite or channel, https website; each checked against its
  site), status `active | pending | rejected | hidden`. An event has at most one (`group`). Admins
  create and edit them. A submitter picks a live group or suggests a new one; the suggestion is
  `pending` and goes live when that event is approved (one review), or becomes `rejected` with it.
  Events carry a small summary (name, slug, emoji, colour) only while the group is live. API:
  `GET /groups` (live groups, most people going to their next-30-day plans first), `GET /groups/:slug`
  (upcoming = plans not yet ended in the next 60 days, the same number the list shows; past 90 days; counts); admin `GET /groups/admin/all`, `POST /groups/admin`,
  `PATCH /groups/admin/:id`.
- **Kinds of plan** (event types) are admin-driven; `GET /events/types` also returns `upcoming`
  (plans in the next 30 days) so filters show only kinds with something coming up.
- Windows: `today | tomorrow | weekend | week` (week = today and the next six days, Phase 11).
- **Recurring events:** weekly on chosen weekdays, with an optional end date. Stored as a series;
  occurrences are expanded at query time for the requested window; single dates can be cancelled via
  exceptions. All date logic in IST. The series' first start gives the time of day and length (up to
  24 h per occurrence). An occurrence belongs to the IST date it starts on and is shown while it runs,
  so a 23:30–02:00 set appears on Sunday morning too. One-off admin events can run up to 14 days.
- **Occurrence ids:** `<eventId>` for a one-off, `<eventId>_<YYYYMMDD>` for one date of a weekly event
  (links, I'm in, link previews). A bare weekly id opens its next date.
- **I'm in** and "who's going" are per occurrence (stored in `eventgoings`), so weekly lists reset
  each date. **Save** keeps the whole event; saved lists show its next date.
- **Venues (Phase 14):** searched in **our own places list** only: ~1,200 seeded Delhi NCR places
  (metro and railway stations, malls, cinemas, theatres and auditoriums, music venues and clubs, bars,
  museums, galleries, stadiums, parks, landmarks, markets, campuses; from Overture Maps and Wikipedia,
  "© OpenStreetMap contributors, Overture Maps Foundation") plus what admins add and approved
  submissions save. No geocoder in any form people fill in (admin AI drafts suggest a spot from
  OpenStreetMap Nominatim, §13.1). **Address first** (Phase 15): the form always shows the venue **name,
  full address and area** (all required, free text). Under a **collapsed "Optional" section** sits one search of our
  places and areas (a place fills the fields and the spot; an area sets `areaKey` and puts the
  event near its centre). The **Google Maps link** (optional) sits with the fields; admins also get a **Coordinates** box (paste "latitude, longitude", Phase 35). With neither, the event has **no map position** (`location` absent)
  and is marked **approximate**. **Approving needs an exact spot**: the admin sets it in the review
  editor (our places, a link or pasted coordinates) and the server refuses otherwise (`LOCATION_REQUIRED`).
  **Admins** (Add an event, review editor) see the same form, with the Coordinates box (no map; Phase 35); the address is only required when there is no place or spot (area optional). Events store `address`, `areaKey` and `approximate`;
  "Take me there" opens Google Maps with the name and address when the point is approximate. Places
  must be inside Delhi NCR. Renaming or moving a place updates its upcoming events.
- **Places library (admin):** search and filter by kind, rename, change kind, fix a spot with a Google
  Maps link, hide or show, delete (seeded places are hidden instead), and add a place from a link. The
  seed (`npm run places:seed`, run by `deploy.sh`) upserts by key, never deletes, and skips anything
  an admin edited or hid.
- **Submissions** (any signed-in account, guests included since Phase 15; ≤ 5 per IST day, counting every submission): title, type, date/time,
  venue (search + pin), price (Free / Paid / Not sure, an amount in ₹, and an optional **price
  details** note of up to 80 characters for ranges or passes, e.g. "Monthly pass ₹399"; Phase 18),
  source link (required), note to the admin. One-off events only, ending
  in the future and starting at most six months ahead; the profanity filter covers the title,
  details, note, price details and venue name. On the event card the price details replace the amount;
  text over 24 characters is trimmed and opens in full in a small popover on tap. The Free / Paid
  filter uses the kind only.
- **Bulk import** (Phase 17–18): `npm run events:import -- <file.json> --as <admin> [--apply]
  [--allow-remote]` creates events from a JSON file through the admin create path (same checks),
  marked `origin: import`; a dry run unless `--apply`. Rows with coordinates publish, others become
  drafts; `repeats` takes once, daily, weekly or weekdays with an optional `until`; price text that
  isn't a number becomes the price details; missing types are created; the group must exist; an event
  with the same title, start, venue name and area is skipped. They become drafts; the admins are notified (in the app and by email);
  the submitter is notified of the decision (approved, or rejected with the reason) and can see their
  submissions and statuses in the form.
- **Automatic rejections (Phase 39, owner).** An AI draft is rejected at the moment it is made when
  its date is before today (IST) or its weekly series has ended (**past**), or when it is a
  **certain duplicate**: the same IST date, the same venue (name or within 300 m), a title at least
  70% alike, and a start within 90 minutes of a **published** event or an **older open draft** (the
  first copy stays). A match with no start time on either side is not certain. Each says why in its
  reject note ("Automatic: …") and can be restored from the Rejected tab; everything less certain
  stays a warning. An event happening today is never rejected for being past. The daily 04:15 sweep
  still catches drafts that went past while waiting.
- **Duplicate warning** at approval: same shade, start within ±90 min, venue within 300 m, similar title
  (Jaccard overlap ≥ 0.5 of the title words after lower-casing, removing accents and punctuation, and
  dropping filler words such as "live", "night", "the", "presents"). Compared with published events,
  other drafts, and each date of weekly events.
- **Shareable event link** `/e/:id`: opens the card over the map, with a link preview. It works for
  events outside the selected window (the card is fetched on its own and the map flies there).
- API: `GET /events?window=|from=&to=&type=&shade=` (≤ 31 days), `GET /events/:key`,
  `POST /events/:key/interest|save`, `GET /events/:key/people`; submissions `POST /events/submissions`,
  `GET /events/submissions/mine`; admin under `/events/admin/*` (events, publish, cancel, single-date
  `exceptions`, `queue`, `approve` with optional edits, `reject` with a reason, `duplicates`, types);
  venues `GET /venues/search`, `GET /venues/reverse` (Google users and admins) and the admin library
  `GET|POST|PATCH|DELETE /venues`.
- **Group logos (Phase 39, owner).** A group can have a logo besides its emoji and colour: PNG, JPEG
  or WebP (SVG is refused), at most 150 KB, centre-cropped and shrunk to 256 px WebP by the admin's
  browser. It is **stored in the database** (collection `GroupLogo`, no S3, backed up with the
  nightly database backup) and served publicly at `GET /groups/:slug/logo?v=<hash>` with a one-year
  immutable cache (the hash changes with the image) and a sandbox policy; hidden groups serve
  nothing. Groups and event summaries carry `logoHash`; the app shows the logo wherever the emoji
  showed (group page, Catalogue chips and list, event page and rows) and falls back to the emoji.
  Admin: `PUT|DELETE /groups/admin/:id/logo`. A group drafted from Instagram can take the
  account's profile picture as its logo when the admin confirms (a ticked box when creating):
  fetched then (the link expires) from Instagram's picture CDN only, over https, size-capped, and
  shown publicly (this reverses Phase 33's admin-only rule for pictures the admin approves).
### 13.1 AI event drafts (Phase 31; Instagram watching Phase 32; group drafts Phase 33)

Events are found in organisers' posts by AI and wait as **drafts** for the admin. **Nothing is ever
published without the admin** (owner, Phase 31).

- **Source.** The admin pastes a post in Admin → Drafts (post link, Instagram handle, group,
  caption, up to 6 screenshots shrunk in the browser and not kept). With Instagram connected
  (Phase 32) the link alone is enough: the caption and images come from Meta's Instagram Graph API
  (Business Discovery reads the account's last 50 posts and picks the one with that link).
- **Instagram watching (Phase 32).** The admin connects Instagram in Admin → AI with the Meta App ID,
  App Secret and a Graph API Explorer token; the server swaps it for a long-lived token and keeps
  the Page token (which doesn't expire), all encrypted with `SECRETS_KEY`. Every active group with
  a handle, unless paused, is checked at **09:00, 14:00 and 20:00 IST**: its newest 10 posts, ignoring
  posts older than 21 days. A **scan** (offered after creating a group with a handle, "Scan now" on
  any group, and once for every never-checked group when Instagram is first connected) reads its
  last 5 posts (Meta's API doesn't mark pinned posts; Phase 34). Every post read is logged (`SocialPost`,
  `ig:<shortcode>`), so a post is never read twice by either route. Business and creator accounts
  only; personal and private accounts and Stories need the paste flow. Each group shows its last
  check, newest post, drafts found and last error. One-off drafts whose date has passed are rejected
  as "past" every day at 04:15 IST. **When AI fails** (Phase 34): each post goes through the
  provider chain, so one key running out moves the read to the next provider; a post every provider
  failed on is read again at the next checks (3 tries in all, or by pasting it again), and a check
  stops as soon as every provider fails, leaving the remaining groups unread for the next run. Expired image links are fetched again when a draft is opened.
- **Already-read posts are never read again (Phase 39 confirms and tightens).** Every post read is
  logged by its id; a scan skips any logged post. Only a read that **failed** (up to 3 tries) or
  **never finished** (still pending after 30 minutes, e.g. the server stopped mid-read) is tried
  again. Admin → Instagram shows, per group, how many posts the last check skipped as already read
  and how many drafts it rejected automatically.
- **Reading.** The AI gets the caption and up to 4 images (`AI_MAX_IMAGES`; ~1,100 tokens each);
  a **line-up** carousel (more slides than that, and a caption with "this week", "schedule",
  "swipe", two or more weekdays or two or more dates) gets up to 12 (`AI_LINEUP_MAX_IMAGES`, Phase 34). It
  answers in a fixed JSON shape: post kind (announcement, teaser, recap, not an event) and one entry
  per event (a weekly line-up gives several). It must use only what the post says.
- **Our own checks** (`services/drafts/normalize.js`): IST dates; a date before the post or more than
  4 months out is flagged; a 00:00 start is treated as no time; repeats map onto daily / weekly /
  weekdays, and a series whose first date has passed starts from its next date; our event type is
  matched; price text is read as for imports; words the filter refuses are flagged. The AI's
  address is kept for reference only.
- **Where.** The venue is matched against our places, then OpenStreetMap Nominatim (admin drafts
  only; ≤ 1 request a second, attribution shown), then the area's centre; area short forms (GCR,
  CP, HKV, GK) are spelled out first. It is a **suggestion with a confidence**: a confident match
  with our own place starts selected, anything else needs one tap ("Use this spot"), and publishing
  still needs an exact spot.
- **Duplicates.** Same IST date and a similar title, or the same venue (name or within 300 m), and
  starts within 3 hours, against listed events and other open drafts.
- **Draft.** Editable fields (title, description, type, group, date, start, end, repeat, venue name,
  address, area, price, link) plus **metadata for reference only**: what the AI read, how to join,
  teaser details, missing and unsure fields, warnings, evidence, the suggested spot, duplicates,
  provider and model. Status: **ready** (name, date, start time and venue read, not past) or
  **incomplete** (teasers land here); then **published** or **rejected** (with a reason: not an
  event, duplicate, already over, read wrongly, other). A group's own handle attaches the group.
- **Publishing** goes through the admin create path (all its checks), origin `ai`.
- **AI providers** (Admin → AI): Gemini, Groq, OpenRouter or any OpenAI-compatible API, tried in the
  admin's order; when one fails (limit, outage, bad key, unreadable answer) the next reads the post,
  and `GEMINI_API_KEY` from the server's environment runs last. Keys are pasted in the panel,
  encrypted with `SECRETS_KEY` (AES-256-GCM) and only ever shown as their last 4 characters. Each
  provider has a text model, a vision model, an optional daily cap, a Test button and usage per day.
  Free tiers are allowed to use what they read (owner, Phase 31).
- API (admin only): `GET /admin/drafts?tab=`, `GET /admin/drafts/counts`, `GET /admin/drafts/posts`,
  `POST /admin/drafts/from-post`, `POST /admin/drafts/posts/:id/rerun`, `GET|PATCH /admin/drafts/:id`,
  `POST /admin/drafts/:id/reject|restore|publish`; `GET /admin/ai/status`, `GET|POST /admin/ai/providers`,
  `PATCH|DELETE /admin/ai/providers/:id`, `POST /admin/ai/providers/:id/test`,
  `POST /admin/ai/providers/order`, `GET /admin/ai/usage`; `GET /admin/instagram/status`,
  `PUT|DELETE /admin/instagram/connection`, `POST /admin/instagram/test`, `POST /admin/instagram/check-all`,
  `POST /admin/instagram/groups/:id/scan`, `POST /admin/drafts/posts/:id/refresh-media`; group
  `watch.enabled` through `PATCH /groups/admin/:id`; `GET|POST /admin/group-drafts`,
  `PATCH /admin/group-drafts/:id`, `POST /admin/group-drafts/:id/create|reject`,
  `GET /admin/group-drafts/suggestions`, `POST /admin/group-drafts/suggestions/:handle/ignore`.
- **Group drafts (Phase 33).** In Admin → Groups the admin pastes an Instagram handle or profile link;
  the account's profile (name, bio, website, followers, picture) and its latest 6 posts, with one
  image from each up to 4 (`AI_MAX_IMAGES`), are read (Phase 34), and the AI drafts the group: name, description (≤ 600), emoji,
  colour, kind, a WhatsApp or Telegram link and website only if written, plus regular sessions and
  areas for reference. Our checks: links validated as in the group form, emoji and colour fall back,
  word filter, a warning when the account looks like a brand or media page rather than an organiser.
  The profile picture is shown in admin only. **Create** goes through the normal group path, then
  offers a scan of its posts. One open draft per handle; an existing group's handle is refused.
- **Groups you might add (Phase 33).** Every post read counts the accounts it tags (@handle, minus
  the poster and existing groups; a post counts once). Accounts tagged **at least twice** are listed
  with who tagged them, **Draft this group** and **Ignore**.

---

## 14. Admin console (`/admin`, admin role)

- **Events:** list and filter; create/edit with venue search, pasted **coordinates** (latitude, longitude, as Google Maps gives
  them: right-click a place) or a Google Maps link, and a **saved venues** library; recurrence;
  publish and cancel. A spot set this way shows "Open in Google Maps ↗" to check it by eye.
  `/admin` has no map of its own (Phase 35). Tabs live in the URL
  (`/admin?tab=queue`).
- **Drafts** (Phase 31, §13.1): events the AI found in posts, by Ready / Incomplete / Possible
  duplicates / Published / Rejected, with a badge for open drafts; paste a post; each draft shows its
  source and what the AI read (reference only) above the event editor, with a one-tap suggested
  spot, Save draft, Publish, Reject with a reason and Re-run with a chosen provider.
- **AI** (Phase 31): providers and their keys, order, on/off, daily cap, Test, usage for 7 days;
  **Instagram** (Phase 32): connect, test, check all now, disconnect, and each watched group's last
  check with Scan now and Pause.
- **Groups** (Phase 33): "Draft a group" from Instagram above the list, its drafts, and "Groups you
  might add".
- **Venues:** the saved venues library: search, rename (updates upcoming events), delete when unused.
- **Queue:** submissions with duplicate warnings; approve, edit, or reject with a reason.
- **Event types:** name, emoji, colour, shade (kept for the charts), archive.
- **Groups** (Phase 11): organising groups: create, edit, hide / show; suggested ones show as
  pending. The event editor has an organising-group picker; the queue shows a suggested group's
  details next to its event.
- **Moderation:** reports, Base chat messages (delete), mute and ban, force-rename a username.
  - Reports: every type, with what they point at; mark reviewed or actioned.
  - **Ban:** the person is signed out at once and can't sign in again ("This account is suspended").
    Their dot, profile, messages and plans are hidden everywhere, not deleted, so an unban restores
    everything. Admins can't be banned, and no admin action works on your own account.
  - **Force-rename:** the admin types the new name (same rules and profanity filter as everyone);
    the person gets an in-app notification.
- **Launch board** (the default tab): dots lit, founding count, users per shade, guests vs Google,
  Interlinked tests created / opened / completed, fist bumps sent / accepted, submissions. Each is a
  total plus the last 7 days. Demo users never count (development has an "include demo" switch).
  "Opened" counts opens of a test link by anyone but its owner.
- **Charts:** Delhi's shade images (11.3).
- **Catalogue** (Phase 12): music index status and job runs, the "possible matches" list (merge,
  dismiss, undo), add by name, add to index by link, and boosts (5.5). Four sections: **Overview**
  (counts, storage, each job's last run and "Run now"; the import asks first), **Possible matches**
  (filters by state, kind and type; every merge says exactly what it will do and can be undone; the
  tab shows a badge with what is waiting), **Add by name** and **Paste a link & boost**.
  **Add by name** (Phase 12d, owner): pick a kind (song, album, artist, film, book, director,
  author), type or paste up to 20 names one per line, and the server searches each (music: Apple's
  India catalogue, then MusicBrainz for what Apple lacks; films: TMDb; books: Open Library), marking
  results already in the catalogue. The admin **reviews** every name (best match pre-selected, or
  skip) and presses "Add n selected". What belongs to an item comes with it: an Apple artist joins
  the core list at a chosen depth (default Standard: 60 songs, 10 albums; or 120/20, or 20/5) with
  their songs and albums, an Apple album brings its songs, a song is added alone, a film brings its
  director and a book its author as items. Everything added is **lifted slightly in search**
  (`boost` 1, ×10 in ranking; never lowered if it is already higher; typed items never). Adding
  something already there only lifts it. Apple search from the server is used for this screen only,
  one call at a time (people's searches still run in their browsers).
- **Audit log** of every admin action: every admin request that changes something is recorded once
  it succeeds (who, the action, the target, a short summary with secrets hidden; no IP addresses),
  and so is `npm run admin:promote`. Kept forever. **[default]**
- Product analytics through **Umami** (the owner's pick), behind `VITE_ANALYTICS_*` (off when unset).
  Events never include personal data: only allow-listed event names and values, no ids, usernames,
  text or URLs with identifiers; page views (Phase 13g, owner request: visitor counts) carry only the
  scrubbed path and no referrer, and admin pages are not counted; off with Do Not Track or Global
  Privacy Control. Umami adds country and city from the visitor's IP on its own server and stores no
  IP. The admin Launch board links to Umami's share page (`VITE_ANALYTICS_DASHBOARD_URL`).
  Events: intro_completed, shade_picked, account_created (guest | google), shade_filled,
  dot_claimed, profile_opened, gate_shown, fist_bump_sent, fist_bump_accepted, test_created,
  test_opened, test_completed, card_shared, event_opened, submission_sent, chat_message_sent,
  welcome_shown (people | events) and tips_done (Phase 36), stats_opened (Phase 37).

---

## 15. Theme: Delhi noir

- **One palette family, two lightings** (Phase 11: dropped the time-of-day auto-follow and the
  dawn/dusk in-between states — a plain pinned choice instead):

| Lighting | Look |
|---|---|
| Day | Smoggy amber haze, a little lighter, still dark-leaning. No white "Pop" look |
| Night (default) | Blue-black land, deep slate water, faint roads, neon accents |

- **Accents:** holo cyan = people, sodium amber = events, neon pink = live, highlights and your own
  dot.
- **Fonts:** Rajdhani for display (squared and techno; its name means "capital"), Inter for
  body text, JetBrains Mono for HUD and data, all self-hosted. Map labels drawn by Mapbox use a
  Mapbox-hosted font (DIN Pro). Fredoka, Unbounded and Manrope are removed.
- Map chrome uses near-opaque glass, never `backdrop-filter` blur over the moving map (§17).
  Exception (Phase 10): on desktop, page panels (profile, settings, Base, notifications…) dim the map
  behind them with a light blur (3 px); map animations pause while it's up, a click on it closes the
  panel, and the top bar stays sharp above it. The person preview, area list and Submit an event have
  no backdrop because they need the map.
- **Motion:** panels slide in and out, content fades between pages in a panel, the People | Events
  highlight slides, presses shrink slightly, skeletons shimmer, and a thin bar shows first loads.
  Transform and opacity only; all off with reduced motion.
- Input placeholders read as hints: lighter, softer colour, slightly italic.
- **One panel style (Phase 38):** every panel opens with the same header (`PanelHead`): a mono
  kicker with a katakana tag in the panel's accent, a display-font **lowercase** title with one
  word lit in neon, and a muted line. Section labels are mono and uppercase; cards inside panels
  have a hairline neon edge and faint scanlines, the main card HUD corner brackets. Titles and
  empty states are written in the intro's voice and live in `frontend/src/theme/voice.js`;
  buttons, form labels and error messages stay in sentence case.
- **The clock** names the time of day in Delhi (morning, afternoon, evening, after dark), not the
  lighting (Phase 38).
- **Mapbox logo and attribution** always stay visible (Mapbox terms). The attribution is the
  compact ⓘ beside the logo; a panel's backdrop leaves them uncovered.
- **Place names on the dot cloud:** the names of the busiest places (Connaught Place, Saket, Hauz Khas,
  Dwarka…) show from zoom 10.5, as soon as the dots do, a size up and fully opaque; the other localities
  follow from 10.9. Their layers sit above the usernames, so a crowd of usernames can't push a place name
  out (Mapbox places top layers first).
- **Place names** (localities, cities, the area name on taste labels) are amber and bold so they
  never read as usernames; the amber is paler than the event accent and set per lighting.
- **Coming soon** is never a word on the item: it is faded, and hover, keyboard focus or a tap
  (2 s) shows "Coming soon" (Other chip, intro, onboarding, Me, "Chat" on connections). Globe cities
  that aren't live show a faded name; hover or tap shows "Mumbai · coming soon" (Phase 10).
- Theme override: Day / Night. Night is the default; the choice is remembered per device, never
  tied to the time of day.
  On phones (≤ 720 px) the switch is on the account page, not the top bar (Phase 38c), so the bar
  fits a 360 px screen. Visitors on phones keep the default (Night).
- Texture: a light static grain or scanline overlay, off with reduced motion and on low-end devices.
- Text contrast meets WCAG AA in every lighting state.
- **Original art only.** No film stills, footage, logos, or recreations of copyrighted characters or
  scenes.

---

## 16. First-visit intro (landing)

- Shown on the first visit as an overlay **on top of the globe**, so the map loads behind it and the
  intro doubles as a loading screen. Remembered afterwards; "Replay intro" in settings.
- Steps: animated hero → **"Where do you want to start?"** with two options (Phase 23, owner):
  **Events** ("No login needed, until you wanna join one") and **People** ("Pro tip: you can use a guest
  account"), plus **Skip** (= Events) → fades into the globe. Events opens the Events globe. People opens
  the People globe for a signed-in person; for a visitor it opens the sign-in sheet with a "Find your
  people" banner (Google or guest), and after signing in they land on the People globe. The same sheet
  opens when a visitor taps the PEOPLE toggle or opens `?mode=people`. The People API (`/people/dots`,
  `/areas`, `/picks`) needs an account on the server too; `/people/stats` stays public. The old shade
  pick is gone (the shade chips start on All); the intro's seen-flag is v5, so everyone sees it once more.
- The People card carries a line that glows in and out, **"take part in the census"** (Phase 36;
  opacity only, steady with reduced motion). Choosing **Events** (not Skip) opens the **events
  welcome box** (Phase 36): "your weekend, sorted", the plan count and up to 8 kinds of plan with
  counts; a kind opens the globe filtered to it.
- **Art direction and final copy belong to the owner.** Build it with placeholder visuals and copy that
  are easy to swap (all strings and asset paths in one config).
- Current version (Phase 10, owner's direction): neon-noir over a full-screen still (a film still as a
  stand-in until Shades has art it owns, NOTICED N80). Frame 1 is one line, "you look lost CUH", which decodes in from katakana and terminal glyphs ("CUH"
  is the punchline: capitals, the display font, bigger, hot-pink neon, with a flicker);
  the frame tears (RGB split, slices, flash) into frame 2, "SHADES can fix that." with the tagline;
  then "Pick your shade", with "shade" (the platform name) in neon. Each shade picked shows a quick
  "Music, interlinked!" toast (one at a time; un-picking is silent). The whole sequence takes about
  4 seconds to reach the picker. Rain, a slow push-in on the art and a flickering neon
  wash run underneath; all of it is transform/opacity only. Screen readers get the plain lines.
- Budget: intro assets ≤ 300 kB before the animation's first paint; the map chunk starts prefetching
  immediately.
- Built (Phase 9): copy, art paths and timings live in `frontend/src/intro/introConfig.js` (bump its
  `storageKey` to show the intro to everyone again). It plays on the first visit to the globe itself;
  a first visit through a shared link (a profile, an event, an Interlinked test) goes straight to what
  was shared, and the intro waits for the next plain visit. Escape or "Skip intro" skips. With reduced
  motion there is no scramble, rain or glitch (the words simply swap) and the camera jumps instead of
  flying. Settings → "Replay intro"
  opens `/?intro=1`.

### 16.1 Onboarding and the welcome box (Phase 36)

- **Profile in three steps:** username and pronouns → avatar → area (or "Skip for now") and the 18+
  box → Create my dot.
- **First shade, one decision at a time** (`/onboarding`): Music / Film / Books (Other faded) → which
  list (artists, albums, songs; films, directors; books, authors) → add up to 5 with the picker →
  **Done** (at least one item). Chips add the other lists of the same shade without leaving. Someone
  who already has a shade is sent on. Later edits use the full editor (`/shades/:id/edit`), which no
  longer has a "Later" button.
- **Welcome box** (`/welcome/:shade`, after the first save):
  - the pick the person shares with the **most others** on the globe: "12 others in Delhi have
    *Drake* in their top artists" (a tie goes to their higher-ranked pick); with none, "Nobody here
    has your picks yet. You're early. Start exploring.";
  - their archetype and the share card's status line (§6.3, §11.1);
  - their **3 best matches** (score above 0, strongest reason), each opening the person's preview;
  - **Share my card** and the **Interlinked test**; without an area, "Add your area to light your
    dot".
  - **Start exploring** (or closing the box) goes back to where they were headed; on the globe the
    camera flies to their new dot and pulses it pink (one temporary marker; reduced motion jumps and
    shows a still ring).
- "Others" are the people the globe counts (§7.3 rules), minus anyone blocked either way. API:
  `GET /users/me/shades/:shade/welcome` → `{ shade, common: { others, item } | null, taste:
  { archetype, line }, matches: [{ id, username, avatarId, pronouns, locality, percent, reason }],
  hasDot }`.

---

## 17. Performance budgets

These are acceptance criteria for every phase that touches the map.

- **Reference device:** a mid-range Android phone (~₹12–15k) and Chrome DevTools with 4× CPU throttle
  and Fast 4G.
- Pan, zoom and fly at a steady ~60 fps; no main-thread task over 50 ms during camera movement.
- At most **25 DOM nodes** used as map labels or markers at any moment. Everything else is drawn by
  Mapbox layers.
- No React state updates on `move`/`zoom` events. Update on `moveend`/`idle`, throttled.
- Initial JS before the map ≤ 200 kB gzipped. The map chunk is lazy-loaded and prefetched during the
  intro.
- People payload ≤ 150 kB gzipped at 2,000 users. Revisit with vector tiles beyond ~5,000.
- Animations use transform and opacity only, and pause during camera movement, in hidden tabs and with
  reduced motion.

---

## 18. Privacy & safety rules (invariants)

1. No raw coordinates for people ever reach the server.
2. Socials are visible only to accepted fist-bump connections.
3. Blocks are enforced everywhere: globe, area labels, profiles, matching, fist bumps, Base chat,
   "who's going", Interlinked tests.
4. Profanity filter on usernames, custom pronouns, fist-bump notes, Base chat and event submissions.
5. 18+ confirmation when an account is created.
6. Deleting an account removes everything, including the user's contribution to catalogue counts.
7. Demo/seed users exist only in development. Production code paths exclude `isDemo`, and the seed
   script refuses to run in production.
   **Exception (owner, 2026-12-06):** ~20 made-up guest dots from `scripts/seed-guests.js` live in
   production as ordinary guests (DECISIONS). `./deploy/admin.sh seed-guests --remove` deletes them.

---

## 19. Out of scope for v3

1:1 chat UI, more chat rooms, native apps, ticketing and payments, the Instagram bot, cities beyond
NCR, content for the Other shade, AI Match, a list view in place of the map (the People list over
the map is in scope since Phase 10), the 2D map, Letterboxd/Goodreads import,
and deployment/hosting (the owner decides later).

---

## 20. Build phases

| # | Phase | Depends on |
|---|---|---|
| 0 | Hygiene and reset | — |
| 1 | Accounts and profile | 0 |
| 2 | Shades v3 and catalogue | 1 |
| 3 | Theme and map shell | 0 |
| 4 | People globe | 2, 3 |
| 5 | Matching, profiles, fist bump, notifications | 4 |
| 6 | Share loop | 5 |
| 7 | Base chat | 5 (socket server) |
| 8 | Events v3 | 3 |
| 9 | Intro, admin board, analytics, polish | all |
| 10 | UX pass after review (owner's list) | 9 |
| 11 | Events overhaul: dock, Plans panel, near me, organising groups, event page, plans on profiles | 10 |
| 12a | Shades and the music catalogue, part A: music index importer, local search, nightly reconcile of typed items, freshness jobs, admin catalogue API | 11 |
| 12b | Part B: share card without location, rarity line, covers in lists, picker UI, admin Catalogue tab, leftover UI fixes | 12a |
| 12c | UI polish: shade panel buttons, popups, covers, detail card | 12b |
| 12d | Admin add by name | 12c |
| 12e | Hover and press feedback | 12d |
| 14 | Our own Delhi NCR areas and places (no map search), event addresses | 13 |
| 36 | Onboarding rework: centred box, 3-step profile, step-by-step first shade, welcome boxes, census line, tips, light-your-dot checklist | 35 |
| 37 | Stats panel (top picks and who picked them), events linked to taste, area taste | 36 |
| 38 | Look-and-feel pass: the intro's style in every panel, copy in its voice, small fixes | 37 |

Run them in order. The prompts are in `docs/v3/PHASE_PROMPTS.md`.

---

## 21. Status

Update this table at the end of every phase.

| Phase | Status | Date | Notes |
|---|---|---|---|
| 0 | Done, awaiting owner review | 2026-11-22 | `v2-final` tags, `v3` branches, docs archived, ESLint/Prettier/Vitest, feature flags (all off), parked features hidden. Nothing pushed (owner pushes) |
| 1 | Done, awaiting owner review | 2026-11-22 | Google + guest accounts, profile sheet, ~1 km on-device location, settings, dev login, guest cleanup job. Real Google sign-in needs the owner's OAuth client (steps in the Phase 1 report). Branch `v3-phase-1-accounts` |
| 2 | Done, awaiting owner review | 2026-11-22 | Music, Film, Books from MusicBrainz / TMDb / Open Library (Spotify dropped on policy grounds), shade editor, onboarding step, 60-person seed. Branch `v3-phase-2-shades` |
| 3 | Done, awaiting owner review | 2026-11-22 | Delhi noir (4 lightings, Auto/Day/Night, AA-tested), one persistent map shell, People/Events modes, shade chips, URL state, pages as panels. Branch `v3-phase-3-shell` (frontend + docs) |
| 4 | Done, awaiting owner review | 2026-11-22 | People globe: `/people/dots|areas|stats`, dots inside the cell, distinctive taste labels, dot cloud, pills, preview/area sheets, HUD + Claim your dot, founding numbers, 2,000-user load script. Branch `v3-phase-4-people` |
| 5 | Done, awaiting owner review | 2026-11-22 | Matching (formula in §6.2), public profiles with server-side gate, fist bumps (replace connection requests, migration 005), live notifications (socket.io), email adapter (console/Resend), match-ordered map. Branch `v3-phase-5-bumps` |
| 6 | Done, awaiting owner review | 2026-11-23 | Rarity, draft archetypes + Gemini picker (film rule-based), satori/resvg cards (shade, all-shades, Interlinked, OG), link previews for /u /i /e, Interlinked test (flag on), Share with Web Share API + fallback. Branch `v3-phase-6-share` |
| 7 | Done, awaiting owner review | 2026-11-23 | Base chat: one public room, live for accounts, 15 s refresh for visitors, rate limits, slow mode, mute, delete, reports, blocks, 30-day TTL; flag on. Branch `v3-phase-7-base` |
| 8 | Done, awaiting owner review | 2026-11-24 | Events v3: shades on types, windows (Today / Tomorrow / This weekend), weekly recurrence with single-date cancels, per-date "who's going", venue search + pin + saved venues, submissions with an admin queue and duplicate warnings, deep links; `FEATURE_EVENT_SUBMISSIONS` on. Branch `v3-phase-8-events` |
| 9 | Done (merged into `v3`) | 2026-11-24 | First-visit intro (config-driven placeholder, pick → chips, replay), admin launch board, moderation (reports, ban, force-rename, mute, Base), Delhi's shade charts, audit log, Umami analytics adapter (off until configured), polish (skeletons, error and offline states, axe clean), §17 re-check, end-to-end walkthrough. Branch `v3-phase-9-polish` |
| 10 | Done (merged into `v3`) | 2026-11-26 | Owner-supplied avatar images, demo events kept current on `dev:local`, clearer film/book icons, wider dot hit area and tappable usernames, compact Mapbox attribution, multi-select event types, desktop panel backdrop, motion pass, placeholder style, "interlinked" toasts; then amber place names, faded "coming soon" with a hint, people lists that follow the shade (`/people/picks`), and the "☰ N here" list (In view / Near me). Branch `v3-phase-10-ux` |
| 11 | Done (merged into `v3`) | 2026-11-29 | Events overhaul: calm bottom dock, Plans panel with every filter, near me that frames you and lists by distance, same-place signs, full event page with share and calendar, organising groups (admin + suggested with submissions), plans on profiles, kinds instead of shade chips, intro on first switch to People for link visitors; then the "Quiet here" pill, a richer person preview with a stranger-safety note, an account-page tidy-up, and the theme simplified to two pinned lightings (Day / Night, no more time-of-day auto-follow). Branch `v3-phase-11-events` |
| 12a | Done (merged into `v3`) | 2026-11-29 | Music index (ListenBrainz importer with starter list, resumable; needs the owner's `LISTENBRAINZ_TOKEN`), local prefix search with a quiet MusicBrainz fallback and "Popular on Shades", stronger cleaning of typed items, nightly reconcile with strict auto-merge, review list and undo, typo duplicates, trending / weekly listeners / weekly new releases, admin catalogue API, migration 007. Backend only (+ docs). Branch `v3-phase-12a-music-index` |
| 12b | Done (merged into `v3`) | 2026-11-29 | Music search now mixes our database, Apple's India catalogue (from the browser) and MusicBrainz, ranked for India; a daily India-chart job; Share cards without location (plain unlit NCR outline) with the new rarity line and cover tiles; covers in profile lists and the person preview; the picker as a text box (popular on Shades, instant local results, quiet live results, best match highlighted and taken by Enter, always a typed-text row, scrolls into view); the admin Catalogue tab; the obscure-artist cleanup tooling and its first runs. No migrations. Branch `v3-phase-12b-music-ui` |
| 12c | Done (merged into `v3`) | 2026-11-29 | Leftover UI fixes: the shade panel's action bar is short icon buttons (Save, Share, and a red Remove that confirms first; the panel's ✕ returns to the account page), tighter evenly spaced popups, consistent cover tiles everywhere (a stand-in glyph when there is no image; people stay name + subtitle; profile rows open a small detail card; the person preview's strip shows real covers only, from two up), and every button in the app gets a lit gradient (main action), a hairline border (quiet action) and a red `danger` style for anything that deletes. Frontend only. Branch `v3-phase-12c-button-polish` |
| 12d | Done (merged into `v3`) | 2026-11-29 | Admin **Add by name**: search a name in every source, review the matches, add with what belongs to it (an artist's songs and albums at a chosen depth, an album's songs, a film's director, a book's author), slightly boosted in search. Backend `GET /admin/catalog/lookup`, `POST /admin/catalog/add-by-name`; admin Catalogue tab. No migrations. Also faster covers: MusicBrainz albums and songs take Apple's cover when Apple has the same one (50 of the owner's 59 slow ones changed; old covers saved and restorable). Branch `v3-phase-12d-admin-add` |
| 12e | Done (merged into `v3`) | 2026-11-29 | Hover, focus and press feedback for buttons and links (CSS only). Branch `v3-phase-12e-hover` |
| 13 | Done (merged into `v3`) | 2026-11-30 | Production setup in root `deploy/`: one image (website + API), Compose with Caddy (automatic HTTPS; Cloudflare variant), worker, MongoDB and Redis on the server; `deploy.sh` (pull, build, migrate, health-wait, roll back), nightly S3 backups, catalogue import, admin helper. Backend: real client IP behind the proxy, shared outside-API pacing across API and worker, production refuses mock providers. First live on `3-111-10-201.sslip.io`. Branch `v3-phase-13-deploy` |
| 14 | Done (merged into `v3`) | 2026-12-01 | Our own Delhi NCR areas (1,534) and places (1,207) from Overture Maps and Wikipedia (`tools/places/`), seeded on every deploy; area picker for people's dots; venue search from our list; unlisted venues with name, full address, area and a Google Maps link or pin (approximate without); admin places library; MapTiler removed. Also 13h–13i: all upcoming plans by default, globe button and favicon. Branch `v3-phase-14-places` |
| 15 | Done (merged into `v3`) | 2026-12-01 | Events need a typed venue name, full address and area; our area list and the exact spot (link or pin) are optional and collapsed; approving needs an exact spot, set by the admin; unplaced submissions have no map position; the area search no longer gets stuck on an empty cached list (`/areas` revalidates). No migrations. Branch `v3-phase-15-address-first` |
| 16 | Done (merged into `v3`) | 2026-12-01 | Submit panel sections and date row; one merged places-and-areas search (Google Maps link beside the fields, pin admin-only, desktop backdrop); address toggle and venue name on the event card; own dot refreshes at once; globe "Plans" renamed "Catalogue"; area labels made distinct and well-known places added (reseed). Branch `v3-phase-16-submit-polish` |
| 17 | Done (merged into `v3`) | 2026-12-01 | Bulk event import from JSON (`npm run events:import`), dry run by default; first file `import/all-things-fun.json`. Branch `v3-phase-17-import-events` |
| 18 | Done (merged into `v3`) | 2026-12-02 | Price details text note (card popover), repeating events and price text in the import, the Takeover and board gaming files. Branch `v3-phase-18-price-note` |
| 19 | Done (merged into `v3`) | 2026-12-02 | "Who's going" closes with its card; bigger, brighter people dots. Branch `v3-phase-19-outside-click-dots` (built on 18) |
| 20 | Done (merged into `v3`) | 2026-12-02 | A repeating event shows its next two dates in the globe, catalogue and group lists; cluster taps frame their people; Who's going panel with pictures and links; date dividers in chat. Branch `v3-phase-20-series-cap-cluster-zoom` |
| 21 | Done (merged into `v3`) | 2026-12-02 | Event page crash fix (hook order); hook-order lint is an error. Branch `v3-phase-21-eventpage-hook-fix` |
| 22 | Done (merged into `v3`) | 2026-12-02 | Dice loader: the open plan closes, a "Picking a plan" loader shows, then the next plan opens. Branch `v3-phase-22-dice-loader` (built on 21) |
| 23 | Done (merged into `v3`) | 2026-12-02 | Intro asks Events or People; People needs an account (sign-in sheet with a banner, enforced on the server); visitors see "Log in to see all attendees". Branch `v3-phase-23-intro-modes` |
| 24 | Done (merged into `v3`) | 2026-12-02 | Onboarding: no Later, a hint to add one favourite; People mode: Find my dot. Branch `v3-phase-24-onboarding-mydot` (built on 23) |
| 25 | Done (merged into `v3`) | 2026-12-02 | Lodhi Reads weekly event import file; Lodhi Garden place moved to its real spot. Branch `v3-phase-25-lodhi-reads` |
| 26 | Done (merged into `v3`) | 2026-12-02 | Catalogue Groups tab (all groups, kind chips, search) and popular order (going first, then random). Branch `v3-phase-26-groups-panel` |
| 27 | Done (merged into `v3`) | 2026-12-02 | Chat composer layout fix; "god" allowed by the profanity filter. Branch `v3-phase-27-chat-fixes` |
| 28 | Done (merged into `v3`) | 2026-12-02 | "I'm in" join box (official links); mild words allowed by the filter. Branch `v3-phase-28-join-box` (built on 27) |
| 29 | Done (merged into `v3`) | 2026-12-02 | Misfits Korea event import file. Branch `v3-phase-29-misfits-event` |
| 30 | Done (merged into `v3`) | 2026-12-02 | A repeating event shows its next date only (cap 1). Branch `v3-phase-30-series-one` |
| 31 | Done (merged into `v3`) | 2026-12-03 | AI event drafts from pasted posts (Drafts inbox, our own checks, place suggestions, duplicates) and AI providers in the admin panel (keys encrypted, fallback order, usage). Branch `v3-phase-31-ai-drafts` |
| 32 | Done (merged into `v3`) | 2026-12-03 | Instagram connection in the admin panel, groups checked at 09:00/14:00/20:00 IST, group scans (pinned + last 5), post links fetch caption and images, past drafts expire. Branch `v3-phase-32-instagram-watch` |
| 33 | Done (merged into `v3`) | 2026-12-03 | Group drafts from an Instagram account (pinned posts first) and "Groups you might add" (accounts tagged twice or more). Branch `v3-phase-33-group-drafts` |
| 34 | Done (merged into `v3`) | 2026-12-03 | No pinned-post guess (Meta doesn't mark them); a group draft reads 6 posts, one image each up to 4. Branch `v3-phase-34-lean-reads`. Also: up to 12 slides for line-up posts, failed reads retried (3 tries), a check stops when every AI provider fails, Reject from the drafts list. |
| 35 | Done (merged into `v3`) | 2026-12-04 | The admin pin map is removed; admins paste coordinates (latitude, longitude) or a Maps link. Branch `v3-phase-35-coordinates` |
| 36 | Done (merged into `v3`) | 2026-12-04 | Onboarding in a centred box on desktop, profile in 3 steps, first shade step by step, welcome box (shared pick, taste, best matches, share) that lights up your dot, events welcome, "take part in the census", one-time globe tips, light-your-dot checklist. Branch `v3-phase-36-onboarding` |
| 37 | Done (merged into `v3`) | 2026-12-06 | Stats panel (top 5 picks per list with counts, all time or this week, who picked each), area picks as chips, "N going also love X" on events and a For you sort. Branch `v3-phase-37-stats` |
| 38a | Done (merged into `v3`) | 2026-12-06 | A living People globe: faces from zoom 11.5 with shade-coloured rings, faces on taste labels, a soft twinkle, one rotating speech bubble. Frontend only. Branch `v3-phase-38a-living-globe` |
| 38b | Done (merged into `v3`) | 2026-12-06 | Twinkle moved off the map canvas (CSS glows): idle redraws from ~8–10/s to ~0, long tasks back to baseline; off on low-end phones. Branch `v3-phase-38b-twinkle-fix` |
| 38c | Done (merged into `v3`) | 2026-12-06 | Mobile pass: Day/Night moved to the account page on phones, top bar fits 360 px, Plans switch wraps, sheets stay above the keyboard. Branch `v3-phase-38c-mobile-pass` |
| 38 | Done (merged into `v3`) | 2026-12-06 | Look pass: one panel header in the intro's style on every panel, lowercase titles from one copy file, neon-edged cards, mono labels, the shade editor's crate, clock by time of day, event-sign ellipsis, link tap areas. Branch `v3-phase-38-look-pass` |
| 38d | Done (merged into `v3`) | 2026-12-07 | Admin "Add an event": Submit no longer throws on a new event; disabled buttons no longer show a wait cursor; Maps link lookup times out at 12 s. Branch `v3-phase-38d-admin-submit-fix` |
| 39 | Done, awaiting owner review | 2026-12-11 | Drafts that are past or certain duplicates are rejected at once (restorable); group logos (stored in the database, uploaded in admin, shown everywhere the emoji was, Instagram picture suggested by the group draft helper); posts never re-read, stuck ones retried. Branch `v3-phase-39-drafts-logos` |
