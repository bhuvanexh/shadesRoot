> Archived. Superseded by docs/PRODUCT.md (v2).

# Shades — Product Specification

> **Working name:** Shades. Final product name to be finalised.
> Single source of truth for product flow, business rules, and feature behaviour.
> Every contributor and AI agent working on this project must read this file before generating any code.
> Also read: `BACKEND_ARCHITECTURE.md` (server-side patterns), `FRONTEND_ARCHITECTURE.md` (client-side patterns).

---

## 1. Product Overview

Shades is a social platform that shows the world through **category lenses** rather than identities. Instead of usernames and profile pictures on a map (like Snap Map or Locket), the globe surfaces what people *care about* at each location — the songs they're listening to, the films they love, the books on their nightstand, the moods they're in.

The user picks a **shade** — Music, Cinema, Books, Hobbies & Travel, or Mood — and the globe re-renders the world through that lens. A cluster of 200 people in Berlin might show *Bon Iver*, then *Mitski*, then *Phoebe Bridgers*, shuffling every 10 seconds. You get a feel for a place without seeing a single face.

**Tone:** chill, observational, paper-plane-aesthetic. Not Instagram. Not LinkedIn. Not Geoguesser. Closer to *paperplanes.world* in feel, with the seriousness of a real social product underneath.

**The forcing function:** to view the world through a shade, the user must first fill that shade for themselves. Lurking is not allowed.

---

## 2. Core Concepts

### 2.1 Shade
A *shade* is a thematic filter applied to the world view. When a shade is active, the globe stops showing identity and starts showing content. Five shades ship in v1:

| Shade | What it captures | External integration |
|---|---|---|
| Music | Artists, songs, genres, taste | Spotify search (autocomplete only) |
| Cinema | Films, directors, genres | Letterboxd RSS |
| Books | Titles, authors, genres | Goodreads RSS (best-effort) |
| Hobbies & Travel | Activities, places visited, bucket list | None |
| Mood | One-word or short-phrase feeling | None |

Each shade has its own form schema, optional external data source, embedding strategy, and globe-label rendering rule. Shades are extensible — adding a 6th later (e.g., Food, Career, Political Views) is a v2 concern but the system must be built to accommodate it.

### 2.2 The Globe
A stylised 3D rendering of Earth with political boundaries. Faceted low-poly geometry, pastel palette, soft atmospheric background. Users appear as soft glowing dots clustered by geography. Cluster labels float above and rotate through representative content based on the active shade.

A 2D stylised flat-map view is available as an alternative aesthetic — same data, different render. It is not a fallback; it is a deliberate stylistic option.

### 2.3 The Abstraction Layer
Identity is hidden by default. Usernames, profile pictures, and exact locations do not appear in the globe view at any zoom level. Identity is revealed only when:

1. A user explicitly taps a single dot to open a profile, OR
2. A connection request is sent and accepted (unlocks social links + DMs)

This is the platform's privacy-by-default mechanism. It is not optional; it is the product.

---

## 3. User Journey

### 3.1 First-Time User Flow

```
[Landing] → [Sign Up] → [Username + Location] → [Unlock First Shade] → [Globe]
```

1. **Landing page** — short pitch, animated globe preview, "Get Started" CTA.
2. **Sign up** — email + password. Email verification deferred to v1.1.
3. **Identity setup**:
   - Username (3–20 chars, unique, alphanumeric + underscore)
   - Location: user picks granularity (country / state / city / locality / exact). The system stores both the granularity and the resolved coordinates.
4. **Unlock first shade** — onboarding screen titled *"To see the world in your shade, first share yours."* Five shade cards displayed; Music featured first.
   - User picks one shade.
   - Two paths offered: **Fill it yourself** (form) or **Drop a link** (Letterboxd handle for Cinema, Goodreads RSS for Books — link option is only shown for shades that support it; Music is fill-only with Spotify-powered artist autocomplete inside the form).
   - On link drop: loading state with a paper-plane animation while the background job analyses. User then reviews/edits the extracted data before confirming.
5. **Land on globe** with their newly-unlocked shade active. Auto-rotate animation pauses on the user's own location with a soft highlight pulse. A subtle hint nudges them to drag/zoom.

### 3.2 Returning User Flow
1. Log in → land on the globe with the last active shade.
2. If they have unread connection requests or messages, a soft indicator appears on the appropriate icon.

### 3.3 Unlocking Additional Shades
A user can unlock more shades at any time from the shade-switcher menu. Locked shades appear greyed out with a small "Unlock" tag. Tapping a locked shade opens the same fill-form-or-drop-link flow as onboarding.

---

## 4. Feature Specifications

### 4.1 Authentication
- Email + password (bcrypt hashed, 10 rounds minimum)
- JWT tokens, 7-day expiry, refresh on activity
- No social login in v1
- Password reset flow: deferred to v1.1
- One active session per user (re-login invalidates old token) — **Open Decision**

### 4.2 Profile

A user's profile contains:

**Always visible (to anyone tapping their dot):**
- Username
- Location — set via an interactive map picker. Users either grant browser geolocation permission for auto-fill OR drop a pin themselves. Precision is in the user's control: they decide where the pin sits. The system stores coordinates plus a human-readable place name from MapTiler. Default for users without permission is Delhi (28.6139, 77.2090).
- All unlocked shades with the data they've filled
- Avatar image (if uploaded — does not appear on globe, only on profile)

**Hidden until connection accepted:**
- Optional social handles for Instagram, Twitter, Discord, LinkedIn, Snapchat, GitHub, plus a free-form website URL. Handles only — no full URLs.

**Never collected:**
- Real name
- Age
- Phone number
- Gender (unless a future shade explicitly captures it)

**User actions on a profile:**
- Send connection request (with optional 280-char note)
- Open conversation (if already connected)
- Block or report

### 4.3 Shades — General Behaviour

Each shade follows the same lifecycle:

```
[Locked] → [Filling] → [Analysing (if external)] → [Review] → [Unlocked]
```

- **Locked**: shade card shown in the switcher but greyed out. Tapping opens fill flow.
- **Filling**: form-based input OR external link drop.
- **Analysing**: background job runs (Spotify/Letterboxd parse + embedding generation). User sees a loading state with friendly copy.
- **Review**: extracted data shown back to the user with edit affordances. They can add, remove, or modify before confirming.
- **Unlocked**: shade becomes selectable in the globe-view switcher. User's data is now part of the cluster pool for that shade.

A user can re-edit any unlocked shade at any time. Edits trigger re-embedding in the background.

### 4.4 Globe View

The default and signature view. Behaviours:

- **Auto-rotate** when idle (slow, ~one revolution per 60 seconds). Stops on any user interaction. Resumes after 10 seconds of idle.
- **Drag to rotate**, scroll/pinch to zoom, two-finger drag to tilt.
- **Clusters break apart** as the user zooms in. Cluster size thresholds are zoom-level dependent (precomputed server-side — see `BACKEND_ARCHITECTURE.md`).
- **Cluster labels** float above each cluster and rotate through representative shade content:
  - Music cluster: cycles through top artists in that cluster
  - Cinema cluster: cycles through top films
  - Mood cluster: shows the most common mood word (no rotation needed)
- **Rotation timing**: each cluster has its own internal clock with a randomised phase offset (8–12s dwell, varied per cluster) so flips never feel synchronised.
- **Dot interaction**: at maximum zoom, individual user dots are visible. Tapping a dot opens the profile drawer. Tapping a cluster zooms into it.
- **Country names** fade in at globe view, **state names** at country-level zoom, **city names** at state-level zoom. Locality names only at full zoom.

### 4.5 List View

An alternative to the globe, accessed via a toggle in the top bar.

- Scrollable feed of users with their data under the active shade
- **Filters:**
  - Location (country / state / city — multi-select)
  - Shade-content search (e.g., search "Bon Iver" within Music)
- Each list entry shows: username, location label, shade preview (e.g., top 3 artists), connect button.
- Infinite scroll with pagination (page size 30).

### 4.6 2D Map View

An alternative to the 3D globe. Stylised flat illustrated world map with the same data. Same interaction patterns (pan, zoom, tap cluster, tap dot). Different aesthetic — atlas-like, hand-drawn feel. User can toggle between 3D / 2D / List from the top bar.

### 4.7 Profile Drawer

Slides up from the bottom on mobile, slides in from the right on desktop. Triggered by tapping a single user dot or a list entry.

Contents:
1. Avatar (if present) + username + location label
2. Shade cards — one per shade the user has unlocked. Each card shows the user's data for that shade in a readable format (not raw JSON).
3. Action row: **Send Connection Request** | **Block** | **Report**
4. If already connected: **Open Conversation** + visible social links

### 4.8 Connection Requests & Messaging

**Request flow:**
- Sender taps "Send Connection Request" on a profile.
- Optional 280-char note.
- Recipient sees a pending request in their inbox.
- Recipient accepts or declines.
- On accept: 1:1 conversation is created, both users see each other's social links.
- On decline: sender is not notified explicitly; request silently disappears.

**Messaging:**
- 1:1 only. No group messaging in v1.
- Text only — no images, voice, or files in v1.
- Message length: **Open Decision** — proposing 500 chars to keep conversations snappy.
- No real-time websockets in v1 — frontend polls for new messages every 10 seconds while a conversation is open.
- No typing indicators in v1.
- No read receipts in v1.

**Limits:**
- Max 50 pending outgoing connection requests per user
- Max 100 conversations per user (open decision — soft cap)

### 4.9 AI Match

A limited, intentional feature — not a primary navigation mode.

- Available on Music, Cinema, Books shades only (not Hobbies & Travel, not Mood — these embeddings are too fuzzy for confident matching).
- User taps **Find your people** on their own shade card.
- Backend computes cosine similarity between caller's shade embedding and all other users' embeddings for that shade.
- Returns top 10 most similar users.
- Results displayed as a list with shade preview + connect button.
- **Rate limit:** 5 uses per user per shade per 7-day rolling window. Counter resets via Redis TTL.
- Counter visible to user ("3 of 5 uses left this week").

### 4.10 Settings

- Change password
- Update location / location granularity
- Edit any unlocked shade
- Delete account (hard delete — wipes user, shades, embeddings, conversations)
- Block list management
- **Open Decision:** account export (data download)

---

## 5. Shade Definitions — Detailed

### 5.1 Music

**Manual fill form:**
| Field | Required | Notes |
|---|---|---|
| Top artists | Yes (1+) | Multi-select with Spotify-powered autocomplete — start typing an artist name and pick from real Spotify results with genre tags |
| Top songs | No | Free-text tag input |
| Genres | Yes (1+) | Multi-select from curated list of ~40 genres |
| Mood description | No | Free-text, 1 sentence, max 200 chars |

**External integration:** None at form-submit time. The "Top artists" field uses the Spotify search API (`/v1/search?type=artist`) for in-form autocomplete only; selected artist names are persisted to the shade exactly like any other manually-entered value.

**Globe label:** rotates between user's top artist names
**Embedding source:** concatenated string of `artists + genres + mood description`

> **Note (Mar 2026):** the Spotify playlist URL flow was removed in March 2026 due to Spotify Web API access restrictions for new apps (Nov 2024 + Feb 2026 policy changes locked Client Credentials apps out of `/v1/playlists/*`, `/v1/audio-features/*`, and `/v1/recommendations`). Manual fill with Spotify-powered artist autocomplete is the supported path.

### 5.2 Cinema

**Manual fill form:**
| Field | Required | Notes |
|---|---|---|
| Top films | Yes (1+) | Free-text tags |
| Top directors | No | Free-text |
| Favorite genres | Yes (1+) | Multi-select from TMDb's 19-genre vocabulary |
| What cinema means to you | No | Free-text, 1 sentence, max 200 chars |

**External integration:** Letterboxd **username** (not URL)
- Frontend submits the bare username; the worker builds the RSS URL (`letterboxd.com/{username}/rss/`)
- Films rated 4★+ are treated as candidates for "favorites"
- Each film is then enriched via TMDb to derive genres (Letterboxd RSS doesn't expose genre). The unioned genre set is presented as a multi-select on the review step where the user can refine before confirming.

**Globe label:** rotates between user's top film titles
**Embedding source:** `films + directors + genres + line`

### 5.3 Books

**Manual fill form:**
| Field | Required | Notes |
|---|---|---|
| Top books | Yes (1+) | Free-text |
| Favorite authors | No | Free-text |
| Genres | Yes (1+) | Multi-select |
| Currently reading | No | Free-text, 1 book |

**External integration:** Goodreads RSS (best-effort, marked as beta)
- Goodreads RSS reliability has degraded — system falls back gracefully if feed fails
- User can also paste Storygraph profile URL in v1.1

**Globe label:** rotates between user's top book titles
**Embedding source:** `books + authors + genres`

### 5.4 Hobbies & Travel

**Manual fill form:**
| Field | Required | Notes |
|---|---|---|
| Hobbies | Yes (1+) | Tag-based — curated list + free-text additions |
| Places visited | No | Free-text city/country list |
| Bucket list places | No | Free-text |
| One-liner | No | Free-text, max 200 chars |

**No external integration.**
**Globe label:** rotates between hobby names
**Embedding source:** `hobbies + places visited + bucket list + one-liner`
**AI Match:** disabled (embeddings too fuzzy)

### 5.5 Mood

**Manual fill form:**
| Field | Required | Notes |
|---|---|---|
| Mood | Yes | One-word or short-phrase, max 50 chars |
| Description | No | Free-text, max 200 chars |

**No external integration.**
**Globe label:** the mood word itself (no rotation — moods are singular)
**Embedding source:** `mood + description`
**AI Match:** disabled
**Refresh:** user can update mood anytime; older moods are not retained.

---

## 6. External Integrations

The platform integrates with five third-party providers:

- **MapTiler** — geocoding (forward + reverse) + map tiles for the LocationPicker. See §6.4.
- **Spotify** — artist autocomplete only. The playlist-analysis flow was retired (Nov 2024 / Feb 2026 policy changes). See §6.1.
- **Letterboxd** — public RSS feed for the user's film diary. Accepts a username, not a URL. See §6.2.
- **TMDb** — genre enrichment for films pulled from Letterboxd (Letterboxd doesn't expose genre). See §6.5.
- **Goodreads** — public RSS feed for the user's read shelf; marked beta. See §6.3.
- **Gemini** — embeddings (see §7).

### 6.1 Spotify Web API
- **Auth:** Client Credentials flow (server-side only — no user OAuth in v1). Token cached in Redis for 50 min with auto-refresh on 401.
- **Endpoints used:**
  - `GET /v1/search?type=artist` — artist autocomplete for the Music fill form
  - `GET /v1/artists?ids=...` — bulk artist details (name + genres)
- **Endpoints NOT used (restricted for new apps as of Nov 2024 / Feb 2026):** `/v1/playlists/*`, `/v1/audio-features/*`, `/v1/recommendations`, `/v1/audio-analysis/*`. These return 403 regardless of scope, so the playlist-URL flow was retired.
- **Caching:** artist search results cached in Redis for 1 hour per lowercase query.
- **Rate limits:** respect `Retry-After` headers; backoff on 429. Auto-refresh token on 401 (one retry).
- **Failure mode:** if Spotify is down or rate-limited, the autocomplete dropdown silently shows no matches; the form remains submittable with whatever the user has typed.

### 6.2 Letterboxd
- **No official API** — use public RSS
- **Input:** username (the worker constructs `https://letterboxd.com/{username}/rss/`)
- **Parse:** XML → recent diary entries (titles, years, ratings, dates)
- **Caching:** 24h per username
- **Genre enrichment:** films are then run through TMDb (§6.5) since Letterboxd RSS does not expose genre
- **Failure mode:** if RSS unavailable or malformed, fall back to manual fill

### 6.3 Goodreads
- **Public RSS:** `https://www.goodreads.com/review/list_rss/{user_id}?shelf=read`
- **Input:** the full RSS URL (the numeric user id can't be inferred from a handle)
- **Status:** marked beta — Goodreads has been deprecating community APIs since 2020
- **Failure mode:** graceful fallback to manual fill is the default expectation

### 6.4 MapTiler (geocoding + maps)
- **Free tier:** 100K map loads + geocoding requests per month, no credit card. Sign up at maptiler.com.
- **Used for:** map tiles (vector style `basic-v2`, rendered via MapLibre GL in the LocationPicker) and the geocoding API (forward + reverse).
- **Endpoints used:**
  - `GET /geocoding/{query}.json` — forward search for the picker's autocomplete
  - `GET /geocoding/{lng},{lat}.json` — reverse lookup whenever the pin moves
- **Caching:** forward results cache 24h per query; reverse results cache 30d at ~100m precision.
- **Frontend access:** the browser does NOT call MapTiler's geocoding API directly — requests proxy through `/api/v1/geo/*` so we authenticate + rate-limit + cache server-side. Map tiles, however, are loaded directly from MapTiler with the public key (restrict by HTTP referrer in the MapTiler dashboard for production).

### 6.5 TMDb (film genre enrichment)
- **Free** for non-commercial use, ~40 req/sec per IP. Get a Read Access Token at themoviedb.org/settings/api.
- **Used for:** mapping each film extracted from Letterboxd → genres. Letterboxd RSS does not include genre, so without TMDb the Cinema shade ends up with an empty genre set.
- **Endpoints used:** `GET /search/movie` (per film), `GET /genre/movie/list` (one-shot for the id→name map).
- **Caching:** genre map 30d; per-film hits 30d; per-film misses 1d (so typos eventually re-resolve when the film page lands on TMDb).
- **Failure mode:** if TMDb is down or the token is misconfigured, the Cinema fetch still succeeds with an empty genres array — the user picks genres manually on the review step.

---

## 7. AI / Embedding Layer

- **Service:** Google Gemini `gemini-embedding-001` (768 dimensions, free tier)
- **Auth:** API key from Google AI Studio. No credit card, no expiration.
- **Endpoint:** `embed_content` via the official Gemini Node SDK (`@google/generative-ai`)
- **Free tier capacity:** ~10M tokens/min — vastly more than we will ever consume. A full user shade payload is ~200 tokens, so the ceiling is effectively unreachable for an MVP.
- **Trigger:** generated on every `UserShade` create or update — runs as a background job after the user confirms the shade.
- **Storage:** the vector is stored in the `UserShade` document and indexed for similarity search.
- **Similarity:** cosine similarity, computed on demand for AI Match queries.
- **Rate limit (product-side):** 5 AI Match queries per user per shade per 7-day rolling window (Redis counter with TTL). This is a product cap, independent of the Gemini API quota.

**Data use note:** Gemini's free tier permits Google to use submitted inputs to improve their models. The data being embedded is non-sensitive shade content (artists, films, hobbies, etc.) that users are already publishing to the platform, so this is an acceptable tradeoff for v1. If the product ever moves toward paid hosting or stricter privacy guarantees, switch to Gemini's paid tier or Vertex AI for the no-training contract.

**Backend implication:** the embedding layer is implemented as an `EmbeddingService` abstraction (see `BACKEND_ARCHITECTURE.md`) so the underlying provider can be swapped without touching call sites.

**Open Decision:** whether AI Match results should be persisted (so a user sees the same suggestions if they hit the button twice in a day) or computed fresh every time.

---

## 8. Business Rules

### 8.1 Mandatory at Signup
- Email (unique, valid format)
- Password (8+ chars, no other complexity rules in v1)
- Username (3–20 chars, unique, `[a-zA-Z0-9_]` only)
- Location: drop a pin on the map (auto-filled from browser geolocation if permitted, else default to Delhi)
- At least 1 shade unlocked before accessing the globe

### 8.2 Optional
- Avatar image (does not appear on globe, only on profile)
- Any individual shade beyond the first
- Most fields within a shade (only "Top X" fields and Genres tend to be required)
- Social links (hidden until connection accepted)

### 8.3 Hard Constraints
- 1 user per email address
- Username uniqueness enforced server-side
- Max 50 pending outgoing connection requests per user
- Max 100 active conversations per user (soft cap — **Open Decision**)
- Max 5 AI Match queries per shade per 7-day window
- Avatar image: max 2MB, JPEG/PNG/WebP only

### 8.4 Privacy Rules (Non-Negotiable)
- The globe view never shows username or pfp at cluster level
- Location precision is entirely user-controlled at signup: they decide where the pin sits. The exact coordinates of that pin appear on the globe at maximum zoom.
- Social handles are hidden until a connection request is accepted
- Block list is one-directional and enforced server-side (blocked user cannot see blocker's dot or send requests)
- Reported content goes into a moderation queue (manual review in v1 — automated moderation deferred)

### 8.5 Content Moderation
- All free-text fields (mood, descriptions, usernames, connection notes, messages) pass through a basic profanity / hate-speech filter on submission
- Users can report any profile or message
- Repeated reports trigger admin review
- Admin tooling: deferred to v1.1 (manual DB ops for v1)

---

## 9. Out of Scope (v1)

The following are explicitly **not** part of v1 and should not be designed for:

- Forums or group spaces
- Private profiles (everyone is publicly discoverable on the globe at minimum)
- Following / followers (only connection requests)
- Notifications beyond in-app indicators (no email digests, no push)
- Mobile native apps (web-first, PWA-friendly is a plus)
- User-created custom shades
- Real-time presence ("X is online now")
- Voice / video / image messaging
- Group conversations
- Content recommendations beyond AI Match
- Monetisation (no payments, subscriptions, or ads)

---

## 10. Design Principles

These are the rules that arbitrate ambiguity. When a product decision is unclear, refer back to these.

1. **Abstraction over identity.** The default world view hides identity. Identity is opt-in, never opt-out.
2. **Chill over engagement.** No infinite scroll dopamine. No streaks. No daily-login pressure. No FOMO mechanics.
3. **Forcing functions over freemium.** Lurking is not a feature. You can't see a shade without filling it.
4. **Specificity over generality.** Five well-crafted shades beat fifteen half-baked ones. Adding the 6th shade is a v2 conversation.
5. **The globe is the home.** List view and 2D map are alternatives. They exist as deliberate stylistic choices, not as fallbacks for users who "don't like 3D."
6. **Pastel over neon.** The aesthetic is paper-plane-soft, not gamer-RGB. Type is restrained, motion is gentle, colors are washed.
7. **Quiet over loud.** No toasts spam, no urgent reds, no exclamation marks. The product should feel like a window seat on a calm flight.

---

## 11. Open Decisions

Items flagged elsewhere in this doc that need a final call:

| # | Decision | Default if no choice made |
|---|---|---|
| 1 | Final product name | Use "Shades" |
| 2 | Email verification at signup | Defer to v1.1 |
| 3 | One active session per user | Yes, re-login invalidates old token |
| 4 | Max message length | 500 chars |
| 5 | Max conversations per user | 100 soft cap |
| 6 | AI Match result persistence | Compute fresh each time |
| 7 | Account data export | Defer to v1.1 |
| 8 | 6th shade for v1 | None — ship with 5 |

---

## 12. Glossary

- **Shade** — a thematic filter (Music, Cinema, etc.) applied to the world view. Also the data a user fills for that filter.
- **Unlock** — the act of filling a shade for oneself, which then grants access to view the world through that shade.
- **Cluster** — a group of nearby user dots aggregated at a given zoom level on the globe.
- **Embedding** — a vector representation of a user's shade data, used for similarity matching.
- **AI Match** — the feature that returns top-N similar users for a given shade.
- **Globe view / List view / 2D view** — the three ways to browse the platform.
- **Connection** — a mutual relationship between two users established via accepted connection request, which unlocks DMs and social link visibility.

---

*All AI agents working on this codebase must read this file before generating any product, backend, or frontend code. Architectural specifics live in `BACKEND_ARCHITECTURE.md` and `FRONTEND_ARCHITECTURE.md`.*
