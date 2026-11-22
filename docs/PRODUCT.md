# Shades — Product Specification (v2: Delhi NCR)

> **Single source of truth** for product flow, business rules and feature behaviour.
> Every contributor and AI agent must read this file before generating any code.
> Also read: `BACKEND_ARCHITECTURE.md`, `FRONTEND_ARCHITECTURE.md`, `PROJECT_FLOW.md`, `SESSION_CONTEXT.md`.
>
> **v2 replaces v1.** The v1 spec (global social globe, identity-free taste clusters) is archived at
> `docs/archive/PRODUCT_v1.md`. Where v1 and v2 disagree, **v2 wins**. Do not build toward v1 behaviour.
>
> Visual reference: `docs/prototype/ncr-fusion-prototype.html` (open in Chrome). It is the approved look
> and feel for the map, themes, event signs and UI chrome.

---

## 1. Product Overview

Shades is a **playful live map of what's happening in Delhi NCR**. Meetups, gigs, open mics, food
walks, run clubs, workshops and screenings appear as word-and-time signs on a stylised map that changes
colour with the time of day in Delhi.

Events are the primary content, so the map is full from day one without needing a large user base.
People are a **second layer**: inside any shade, a user can reveal anonymous dots of people who share
that taste, but only after filling that shade for themselves.

**Tone:** light, fun, a little cheeky. Not a serious utility, not Google Maps, not a ticketing site.
The feeling is "what's Delhi up to tonight?", with the map itself as the fun part.

**Launch geography:** Delhi NCR only (Delhi, Gurugram, Noida, Greater Noida, Ghaziabad, Faridabad).
The rest of the world is visible on the globe but veiled as "coming soon".

---

## 2. Core Concepts

### 2.1 Event type
Event types belong to the event calendar and are independent from personal shades. Admins manage
their names, emoji, colours, and ordering; those values drive the public event filters.

| id | Name | Emoji | Covers |
|---|---|---|---|
| `music` | Music | 🎸 | Gigs, jams, DJ nights, qawwali, dance socials |
| `comedy` | Comedy | 🎤 | Stand-up, open mics, improv |
| `film_art` | Film & Art | 🎨 | Screenings, galleries, workshops, theatre, zines |
| `books` | Books | 📚 | Book clubs, swaps, readings, poetry |
| `food` | Food | 🍜 | Food walks, supper clubs, markets, pop-ups |
| `move` | Move | 🏃 | Run clubs, cycling, yoga, trekking, sports socials |
| `tech` | Tech | 💻 | Meetups, demo nights, hackathons, board-game nights |
| `walks` | Walks | 🏛️ | Heritage walks, photo walks, nature walks |

### 2.2 Personal shade
Personal shades power the signed-in people globe and remain separate from event types. The current
people API uses Music, Cinema, Books, Hobbies & Travel, and Mood; Mood represents a user's current
vibe. These are filled through the existing profile forms.
The system must stay extensible: adding a ninth shade is data, not a rewrite.

### 2.2 Event
A dated, located happening that belongs to exactly one shade. See §6 for the data model.

### 2.3 The Map
A stylised Mapbox map with globe projection. It opens on Delhi NCR. Zooming out reveals the whole
globe, where everything outside NCR is veiled and other cities show a "soon" pin. There is no separate
globe or 2D mode: one continuous map from world view down to street level.

### 2.4 Time-of-day Themes
The entire product (map colours, UI colours, copy) follows the current time **in Delhi (IST)**, using
fixed bands. These are for feel, not accuracy; do not compute real sunrise/sunset.

| Theme | IST hours | Mood line |
|---|---|---|
| `dawn` | 05:00–07:59 | chai o'clock |
| `day` | 08:00–16:59 | out and about |
| `dusk` | 17:00–19:59 | lights coming on |
| `night` | 20:00–04:59 | after dark |

`dawn` and `day` use the bright Pop map family. `dusk` and `night` share the Neon map and UI
family. The theme follows the time scrubber while it is moved; otherwise it follows the current
IST time. Users can override the theme manually (Auto / Dawn / Day / Dusk / Night). The choice persists.

### 2.5 People Layer
Inside a shade, a toggle reveals anonymous dots of people who have filled that shade. Dots sit at the
**centre of the person's chosen locality**, never at an exact position. Tapping a dot opens a profile
drawer (§4.8). Viewing the people layer for a shade requires having filled that shade yourself.

---

## 3. User Journeys

### 3.1 Visitor (not logged in)
1. Opens the site. First visit: globe intro with a theme-appropriate line ("Delhi's still awake."),
   then the camera flies into NCR. Later visits open directly on NCR.
2. Sees today's ongoing and upcoming events as signs. Filters by event type; the optional time
   filter stays tucked away until requested.
3. Taps a sign: event card with details, "Take me there" (directions) and "View post" (source link).
4. Taps "I'm in" or "See people": prompted to sign up or log in, then returned to where they were.

**Login is never required to browse events.**

### 3.2 Logged-in user
- Everything a visitor can do, plus: save events to their wishlist, see their saved list, RSVP,
  and view the people interested in each event.
- Can unlock the people layer of any shade by filling that shade (§3.3).
- Can connect with and message people (§4.9).

### 3.3 Unlocking the people layer for a shade
1. User toggles "See people" inside a shade they haven't filled.
2. A friendly sheet explains: "To see people into {shade}, share yours first."
3. User fills the shade form (§5). Takes under a minute.
4. The people layer for that shade turns on, and the user's own dot appears in their locality.

### 3.4 Organiser / anyone: submit an event
A public "Add an event" form (login required, to limit spam). Submissions land in the admin review
queue as drafts and are never auto-published.

### 3.5 Admin
Reviews drafts from all sources (submissions, link imports, bot), edits and publishes. Can create
events directly. See §7.

### 3.6 Signup
Email + password, username, and **locality** (picked from a searchable NCR locality list or by dropping
a pin, which is then snapped to its locality). No shade is required at signup anymore.

---

## 4. Feature Specifications

### 4.1 Map
- Engine: Mapbox GL JS v3, **custom minimal style** built from `mapbox-streets-v8` vector tiles:
  land, water, parks, main roads (secondary roads from zoom 12), soft extruded buildings from zoom 13.5.
  No POIs, no road labels, no transit, no basemap place labels.
- Globe projection with themed fog/sky (stars at night).
- Outside NCR: a veil polygon (world with NCR cut out) dims everything. NCR edge: dotted accent line.
- Globe-level city pins below zoom ~4.2: "📍 Delhi NCR · live" (tap to fly in) and several "soon" cities.
- Locality names: a curated list of NCR localities people actually use, shown from zoom 11.
- Default camera on NCR: centre 77.17, 28.585; zoom ~10.6; pitch 55; bearing −10.
- A single round button toggles 🌍 zoom out to world / 📍 back to Delhi.
- Mapbox attribution must remain visible (terms of service).

### 4.2 Event signs
- Each event is a sign with its short word and start time (for example, `Jazz | 9pm`).
- Day signs use flat shade fills, black outlines and hard offset shadows. Neon signs glow after dark.
- A pulsing red dot marks an event happening at the effective time. Newly added signs switch on;
  neon signs flicker subtly. Reduced-motion preferences disable these effects.
- Nearby events group into a rounded count pill such as `5 on`. Tapping zooms in.
- Only events matching the active filters are shown. Expired events never appear.

### 4.3 Filters
- **Vibe picker:** Chill (Books, Walks, Film & Art), Loud (Music, Comedy), Hungry (Food), Sweaty
  (Move), Curious (Tech, Walks, Film & Art). Single-select; tapping the active vibe clears it.
- **Time scrubber:** 48 half-hour steps from now through the next 24 hours, in IST. Events are
  shown when they start within two hours after the selected time and have not ended.

### 4.4 Event card
Shade emoji badge, day + time (or "Happening now · started 8pm"), venue + area, title, short description, price
(Free / ₹ amount / "Paid"), organiser handle. Actions: **I'm in** (saves to plans; login required),
**Take me there** (opens Google Maps directions to the venue), **View post** (source URL, if any).
Mobile: bottom sheet above the bottom controls. Desktop: floating card below the theme controls.
**Surprise me** flies to a random visible event and opens its card; if no event is visible it invites
the user to slide ahead.

### 4.5 My plans
List of saved upcoming events, sorted by start time. Past plans move to a collapsed "Been there" list.

### 4.6 Themes
See §2.4. The map theme updates without reload using paint changes and fog. Scrubbing changes the
effective theme immediately. Pop surfaces use hard shadows; Neon surfaces use dark glass and glowing
accents. Clock HUD (top-left) shows live IST time and the mood line.

### 4.7 People layer
- Toggle per shade, shown only when a single shade is selected (not on "Everything").
- Dots are grouped per locality: a locality shows one bubble with a count. Tapping it lists people
  (username, avatar if any, a one-line preview of their shade).
- Never shows exact coordinates. The API never returns them.

### 4.8 Profile drawer
Username, locality, all filled shades rendered readably, and actions: Connect, Block, Report. If
connected: Message + visible social handles.

### 4.9 Connections & messaging (retained from v1)
Connection request with optional 280-char note; accept/decline (decline is silent). On accept, a 1:1
conversation opens and social handles become visible. Text-only messages, max 500 chars, polling every
10s while open. Max 50 pending outgoing requests.

### 4.10 Settings
Change password, change locality, edit/delete any filled shade, block list, delete account (hard delete).

---

## 5. People-side Shade Forms

Every shade form is short (under a minute). Free-text fields pass the profanity filter.

| Shade | Required | Optional |
|---|---|---|
| Music | Top artists (1+, Spotify autocomplete), genres (1+) | One line about your taste (200) |
| Comedy | Favourite comedians (1+) | Formats you like (stand-up / improv / open mic / sketch) |
| Film & Art | Favourite films or artists (1+) | Directors, art forms, one line (200) |
| Books | Favourite books (1+) | Authors, genres, currently reading |
| Food | Cuisines you love (1+) | Favourite spots, dietary preference (veg / non-veg / vegan / Jain / any) |
| Move | Activities (1+) | Level (easy / regular / serious), usual time (morning / evening) |
| Tech | What you're into (1+) | What you're building (200) |
| Walks | Kinds of walks (1+: heritage / food / nature / photo) | Favourite places |

Each filled shade keeps a `labelPool` (short strings for previews) and may keep an embedding for a
future matching feature, but matching itself is parked (§11).

---

## 6. Events: Data Model & Lifecycle

### 6.1 Fields
| Field | Type | Notes |
|---|---|---|
| `title` | string, ≤ 90 | Required |
| `shortLabel` | string, ≤ 12 | Required for published events; fallback is a truncated title |
| `shade` | enum (§2.1) | Required |
| `description` | string, ≤ 400 | Optional |
| `startsAt` | Date (UTC stored, IST displayed) | Required |
| `endsAt` | Date | Optional; if absent, treated as `startsAt + 3h` |
| `venueName` | string | Required |
| `area` | string | Locality or area name, e.g. "Hauz Khas" |
| `location` | GeoJSON Point | Required; must fall inside the NCR boundary |
| `price` | `{ kind: 'free' \| 'paid' \| 'unknown', amountInr?: number }` | |
| `organiserHandle` | string | e.g. "@lodhi.runners" |
| `sourceUrl` | URL | Link to the original post or ticket page |
| `status` | `draft` \| `published` \| `rejected` | Expiry is derived, not stored |
| `origin` | `admin` \| `submission` \| `import` \| `bot` | |
| `submittedBy` | userId | For submissions |
| `goingCount` | number | Denormalised count of "I'm in" |

### 6.2 Rules
- An event is **visible** when `status = published` and `endsAt (or startsAt + 3h) > now`.
- **No poster images are stored or rehosted.** Link to `sourceUrl` instead.
- Duplicate check on create: same shade, start within ±90 minutes, venue within 300 m, similar title →
  flag as possible duplicate in the admin queue.

---

## 7. Getting Events In

1. **Admin panel (primary).** Create, edit, publish, reject. Review queue of drafts with origin badges
   and duplicate warnings.
2. **Paste-a-link / paste-caption import.** Admin pastes an Instagram post URL or caption text. An LLM
   (Gemini) extracts title, shade, date/time, venue, area and price into a draft. The venue is geocoded
   (MapTiler, biased to NCR). The draft opens in the editor for review.
3. **Public submission form.** Logged-in users submit events; they arrive as drafts.
4. **Instagram bot (later phase).** Watches a curated list of organiser accounts via Instagram's official
   Graph API (Business Discovery). New posts go through the same LLM extraction into drafts.
   **No scraping.** Everything goes through human review.

---

## 8. External Services

| Service | Use |
|---|---|
| **Mapbox** | Map rendering and vector tiles. Free tier 50k map loads/month. Token restricted by URL. |
| **MapTiler** | Geocoding (forward + reverse), proxied server-side. Retained from v1. |
| **Gemini** | Event extraction from captions (import + bot). Embeddings kept for future matching. |
| **Spotify** | Artist autocomplete in the Music form only. |
| **Instagram Graph API** | Bot phase only. |

Retired from active use: Letterboxd, Goodreads, TMDb, react-globe.gl, three.js. Code may stay in git
history; do not build on it.

---

## 9. Business Rules & Privacy

- Browsing events never requires login.
- A person's position is their **locality centroid**. Exact coordinates are not stored for people in v2;
  if a pin is dropped, it is snapped to the nearest locality before saving.
- Viewing a shade's people layer requires having filled that shade.
- Social handles stay hidden until a connection is accepted.
- Blocking is enforced server-side everywhere (people layer, profiles, requests, messages).
- All free-text user input (usernames, shade text, notes, messages, event submissions) passes the
  profanity filter on submission.
- Rate limits: 5 event submissions per user per day; normal API limits as in v1.
- Admin actions require an `admin` role on the user.

---

## 10. Design Principles

1. **The map is the fun part.** It should make people want to poke around. If a screen could belong
   to any generic app, it's wrong.
2. **Light and playful, never serious.** Pop map by day, Neon by night, readable word-and-time signs,
   and subtle light animations. Surfaces stay tactile by day and glow after dark.
3. **Less on screen.** Only land, water, parks, main roads, and our own event signs and locality names.
   If it doesn't help someone find something to do, it doesn't go on the map.
4. **Delhi's time sets the mood.** Pop palettes by day; one Neon family from dusk through night.
5. **Browse freely, give to get people.** Events are open to all; people are unlocked by sharing.
6. **Privacy by locality.** People are never pinpointed.
7. **Mobile first.** Most visits are on phones; design for thumbs, then scale up.
8. **Respect motion preferences.** `prefers-reduced-motion` turns off sign flicker, switch-on and live-dot pulse.

Typography: Unbounded for display and Fredoka for body text. Palettes and tokens: see
`FRONTEND_ARCHITECTURE.md` and `docs/prototype/ncr-fusion-prototype.html`.

---

## 11. Out of Scope / Parked

Parked (code may remain, not in navigation, not being developed): 2D map view, list view (may return as
an events list), AI Match, Letterboxd/Goodreads/TMDb imports, avatar upload changes, cities beyond NCR.

Not in v2: ticketing or payments, organiser accounts with self-publishing, push/email notifications,
group chats, native apps (PWA-friendly web only), user-created shades.

---

## 12. Delivery Phases

| Phase | Scope |
|---|---|
| 0 | Git, secrets, repo hygiene |
| 1 | Docs rewrite for v2 (this file + architecture docs) |
| 2 | New map + theme system in React, replacing the globe; sample events on the client |
| 3 | Events backend, seed data, public events API, filters wired to the API, My plans |
| 4 | Admin panel, paste-a-link import, public submission form |
| 5 | People layer: 8-shade catalog, new forms, locality snapping, people bubbles |
| 6 | Instagram bot |

---

## 13. Glossary

- **Shade** — one of the eight interest categories; used for both events and people.
- **Sign** — an event marker showing a short word and start time.
- **Group pill** — a grouped event marker showing a count.
- **Vibe** — a one-tap event filter mapped to one or more shades.
- **Veil** — the dimming layer over everything outside NCR.
- **Theme / band** — one of dawn, day, dusk, night, chosen by IST hour or user override.
- **People layer** — anonymous locality-level dots of people who filled a shade.
- **Plans** — events a user marked "I'm in".
