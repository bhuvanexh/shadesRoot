# Shades — Product & Status Briefing (1 of 2)

> **Who this is for:** an AI advisor with **no prior context and no access to the code**.
> The project owner will share this file, a second file (`02_SHADES_ARCHITECTURE.md`), and then
> their own problems and vision, to get opinions on where the product should go.
>
> **What this file is:** a factual snapshot as of **22 November 2026**. It covers what the product
> is meant to be, how it got here, what actually works today, where reality differs from the plan,
> and which questions are still open. It is a description, not a pitch. Where something is unknown
> or unverified, it says so.
>
> **What this file is not:** the owner's vision. Their goals, constraints and frustrations will come
> in the conversation. Treat the "intended product" below as *the current written plan*, which the
> owner may want to change.

---

## 1. One-paragraph summary

**Shades** is a web app, currently best described as *a playful, stylised live map of things to
do in Delhi NCR* (India's capital region: Delhi, Gurugram, Noida, Greater Noida, Ghaziabad,
Faridabad). Gigs, open mics, run clubs, food walks, meetups and screenings appear as small
neon-style signs on a custom map whose look changes with the time of day in Delhi: bright "Pop"
colours by day, glowing "Neon" at night. Anyone can browse without an account. Signed-in users can
save events, mark "I'm in", see who else is interested, and, as a **second social layer**, explore
anonymous dots of people grouped by taste (music, films, books and so on), then connect and
message them. It started life as a global, identity-free "taste map" social network (v1) and
pivoted in September 2026 to an events-first, single-city product (v2), because a social map is
empty without a large user base while an events map can be full from day one. **It is not
deployed, has no real users and no real event data.** It runs locally with demo data.

---

## 2. History: two versions and a pivot

### v1: "See the world through shades" (built May–June 2026)
- **Concept:** a social network that shows the world through *category lenses* ("shades") rather
  than identities. The five shades were Music, Cinema, Books, Hobbies & Travel, and Mood.
- **Core screen:** a stylised 3D globe (three.js). Users appeared as anonymous glowing dots
  clustered by geography. Cluster labels cycled through what people there liked, for example a
  cluster in Berlin showing *Bon Iver*, then *Mitski*, then *Phoebe Bridgers*. There were no faces
  and no usernames on the globe.
- **Forcing function: "no lurking".** To see the world through a shade, you first had to fill
  that shade for yourself.
- **Identity on request:** tap a dot to open a profile. A connection request, once accepted,
  revealed social handles and opened 1:1 text messaging.
- **Extras:** import tastes from Letterboxd or Goodreads, Spotify artist autocomplete, an
  AI-powered "Match" that found similar people using embedding similarity (5 runs per shade per
  week), a 2D flat-map alternative and a list view.
- **Tone:** chill and observational, in the spirit of *paperplanes.world*.
- **Status at audit (27 Sep 2026):** about 92% of its spec was implemented and smoke-tested end to
  end (36 API routes, 12 screens). It was not production-ready: there was no version control, no
  test suite, a placeholder security secret and no deployment setup.

### Why it pivoted (September 2026)
The written rationale: **a people-map is empty until there are many people on it** (cold start).
Events, on the other hand, exist whether or not anyone has signed up, so an events map *looks
alive on day one*. People become a second layer on top of that content. Launch was narrowed to a
single city, Delhi NCR, so the map can be dense rather than globally sparse.

### v2: "What's Delhi up to tonight?" (in progress since late Sep 2026)
- Events are the primary content. People are a secondary layer.
- The 3D globe was replaced by a Mapbox map that zooms continuously from a whole-world globe down
  to street level. Everything outside NCR is dimmed ("veiled") with "coming soon" pins for other
  cities.
- A strong visual identity: the time-of-day theme and the design described in §3.4.
- Most v1 social machinery is kept: accounts, profiles, shades, connections, messaging, blocking
  and reporting. AI Match, the list view, the 2D map and the Letterboxd/Goodreads imports are
  **parked**: the code still exists but is not linked or developed.

### Timeline
| When | What |
|---|---|
| May–Jun 2026 | v1 built (no version control at the time) |
| Jun–Sep 2026 | Apparent pause |
| 27 Sep 2026 | Full audit of v1, git introduced, pivot specs written, new Mapbox map built |
| 4 Oct 2026 | "Fusion" visual design (Pop by day / Neon by night) implemented and committed |
| ~6 Oct 2026 | Events backend, admin page, saved events, people globe and "near me" built. **This work is not committed to version control yet** |
| Since then | No recorded activity (about 6 weeks idle as of 22 Nov 2026) |

Development has been done largely by **AI coding agents** working from written phase prompts
(one phase at a time, reviewed by the owner). Specs and decision logs are unusually detailed for a
project this size.

---

## 3. The intended product (v2, as written in the spec)

### 3.1 Positioning and tone
- *"A playful live map of what's happening in Delhi NCR."* Light, fun, a little cheeky.
- Explicitly **not** a serious utility, **not** Google Maps and **not** a ticketing site.
- Design principle #1: *"The map is the fun part."* If a screen could belong to any generic app,
  it's wrong.
- Mobile-first web app (no native apps; an installable web app is acceptable).

### 3.2 Who it's for (implied; never formally defined)
- Young urban people in Delhi NCR looking for something to do, especially tonight or this weekend.
- Small organisers (run clubs, open mics, book clubs, heritage-walk guides) who mostly promote on
  Instagram.
- An internal admin (the owner) who curates the event calendar.

There is **no written persona research, market sizing, business model or monetisation plan.**
Ticketing and payments are explicitly out of scope.

### 3.3 Core concepts
| Concept | Meaning |
|---|---|
| **Event** | A dated, located happening in NCR: title, type, start/end, venue, area, map point, price (free / ₹ amount / unknown), source link. **Posters are not stored**; events link out to the original Instagram post or ticket page |
| **Event type** | Category for filtering. Defaults: Music 🎸, Comedy 🎤, Film & Art 🎨, Books 📚, Food 🍜, Move 🏃, Tech 💻, Walks 🏛️ |
| **Shade** | A person's taste profile in one category (e.g. their top artists and genres). Used for the people layer |
| **Sign** | The map marker for an event: a short word plus start time, e.g. `Jazz \| 9pm` |
| **Theme** | One of dawn / day / dusk / night, set by fixed hour bands in Delhi time |
| **People layer** | Anonymous dots of people who filled a given shade. Tap to open a profile |
| **Plans / Saved** | Events a user said "I'm in" to, or bookmarked |

### 3.4 Signature experience (the part most effort has gone into)
- **Pop by day, Neon by night.** At dawn and during the day the map is crisp and bright: white land,
  flat colour blocks, thin black roads, black-outlined signs with hard shadows. From dusk onwards
  the same city turns dark, roads glow and signs become flickering neon. The whole UI re-themes
  with it.
- A clock in the corner shows Delhi time and a mood line ("chai o'clock", "out and about",
  "lights coming on", "after dark").
- **First visit:** a globe intro line ("Delhi's still awake.") and then the camera flies into NCR.
- A pulsing red dot marks events happening right now. New signs "switch on". Nearby events merge
  into a count pill ("5 on").
- **Time scrubber:** drag through the day and the city re-lights from day to night as you go,
  showing what is on at that time.
- 🎲 **Surprise me** flies to a random event and opens it.
- Decorative moving "road lights" on major roads at dusk and night.
- The **minimal map** is part of the brand: land, water, parks, main roads, and Shades' own signs and
  locality names. No shop pins, no road labels, no transit.
- Respects reduced-motion settings.

### 3.5 User journeys
1. **Visitor (no login):** opens the site, sees today's events on the map, filters by type (and
   optionally by time), taps a sign to open a card with details, **Take me there** (Google Maps
   directions) and **View post** (the source link). Any social action prompts login and then returns
   the user to where they were. *Browsing never requires login.*
2. **Logged-in user:** can additionally save events, RSVP ("I'm in"), see who else is interested,
   explore the people layer, connect and message.
3. **People unlock (spec):** toggling "See people" for a shade you haven't filled shows a prompt
   to share yours first (a form that takes under a minute). Then your own dot appears in your
   locality.
4. **Organiser / anyone (spec, not built):** an "Add an event" form. Submissions become drafts for
   admin review and are never auto-published.
5. **Admin:** creates, edits and publishes events. In the spec, the admin also reviews drafts that
   come from submissions, link imports and an Instagram bot.

### 3.6 How events are supposed to get in (supply strategy, spec)
1. **Admin panel** (primary). *Built, in a basic form.*
2. **Paste-a-link import:** the admin pastes an Instagram post URL or caption, an LLM (Google
   Gemini) extracts the event fields, the venue is geocoded, and a draft opens for review. *Not
   built.*
3. **Public submission form** (login required, 5 per user per day). *Not built.*
4. **Instagram bot:** watches a curated list of organiser accounts through Instagram's *official*
   Graph API (no scraping) and turns new posts into drafts. *Not built; last phase.*
5. **Duplicate detection:** same type, start within ±90 minutes, venue within 300 m and a similar
   title are flagged for review rather than rejected. *Not built.*

Everything is human-reviewed. Nothing auto-publishes.

### 3.7 Privacy and safety rules (spec)
- People are never shown at an exact position. The v2 spec says **locality centroid** (the
  centre of the person's neighbourhood).
- To see a shade's people layer, you must have filled that shade yourself.
- Social handles stay hidden until a connection is accepted.
- Blocking is enforced server-side everywhere.
- Every free-text field passes a profanity filter.
- No real name, age, phone number or gender is collected.

### 3.8 Explicitly out of scope
Ticketing and payments, organiser self-publishing accounts, push and email notifications, group
chat, native apps, user-created categories, and cities beyond NCR (for now).

---

## 4. What actually exists today

Everything below runs **locally only**, using a local database, a seed script with demo data, an
admin account and 10 fictional demo people.

### 4.1 Feature status
| Area | Status | Notes |
|---|---|---|
| Public events map (home page) | ✅ Built | Mapbox, custom style, globe zoom-out with veil and city pins, intro flight |
| Pop/Neon time themes | ✅ Built | Auto (follows Delhi time) or pinned Night. The spec's 5-way manual override was simplified to 2 options |
| Event signs, live dot, count pills, switch-on/flicker | ✅ Built | |
| Event type filter | ✅ Built | Driven by admin-managed types (see drift, §5) |
| Time filter / scrubber | ✅ Built | Hidden by default and opened on request. Covers **today only** in half-hour steps |
| Surprise me | ✅ Built | |
| "Near me" (browser location, 25 km radius) | ✅ Built | Not in the original spec. Location is kept in memory and never saved |
| Event card (details, directions, source link) | ✅ Built | |
| "I'm in" / interest toggle with count | ✅ Built | Counts shown only to logged-in users |
| See who's interested in an event | ✅ Built | List of usernames and locations, respecting blocks |
| Save / wishlist + Saved page | ✅ Built | Separate from "I'm in" |
| Admin page | ✅ Built (basic) | One page: manage event types (name, emoji, colour, archive), create, edit and cancel events. **Coordinates are typed in by hand as longitude/latitude** (no venue search) |
| Event data | ⚠️ Demo only | 24 fictional events, re-dated to "today" each time the seed runs |
| People globe (`/people`) | ⚠️ Built, but v1-style | A separate map page, logins only, using the **v1** people system: 5 v1 shades, clusters by exact-ish pin location, tap to open a profile. **Not** gated on filling the shade |
| Accounts, profiles, shade forms | ✅ Built (v1) | Email + password. v1 forms for Music, Cinema, Books, Hobbies, Mood |
| Connections, messaging, block, report | ✅ Built (v1) | Text-only 1:1 chat, refreshed every 10 seconds |
| Paste-a-link LLM import | ❌ Not built | |
| Public event submission | ❌ Not built | |
| Draft / review queue, duplicate check | ❌ Not built | Events are either published or cancelled; there is no draft state |
| Instagram bot | ❌ Not built | |
| 8-category people shades, locality model | ❌ Not built | |
| Shareable event page / URL | ❌ Not built | Events exist only as cards on the map. There is no link to share a single event |
| Notifications of any kind | ❌ Out of scope | |
| Deployment / hosting | ❌ None | No production environment, domain, CI or Docker image for the app |
| Automated tests | ❌ None | Two manually run smoke scripts only |
| Analytics / metrics | ❌ None | |

### 4.2 Engineering health (short version; details in file 2)
- **Version control:** three separate git repositories (docs, backend, frontend). The latest
  feature work (about 6 Oct) is **uncommitted** in backend and frontend.
- **Docs:** extensive (thousands of lines) but **partly out of date**. The roadmap still marks
  events, admin and RSVP as "not started" although they are built, and the spec describes a
  draft/review system that doesn't exist.
- **Known gaps:** profanity filter covers only 1 of 5 required fields, avatar upload is
  misconfigured, there is no lint setup, and the map bundle is heavy (~540 kB gzipped).
- The core interactive map has had **limited hands-on browser QA**. Several "verify in a browser"
  checklist items are still unticked.

---

## 5. Where the build differs from the written spec

These differences are mostly undocumented decisions made during the October build. Each is a
place where the owner may want to decide deliberately.

| Topic | Spec says | Code does |
|---|---|---|
| Categories | One list of 8 "shades" shared by events **and** people | **Split.** Event types are admin-editable database records (8 defaults). People still use the 5 **v1** shades (Music, Cinema, Books, Hobbies, Mood). The two lists are unrelated |
| Event lifecycle | draft → published / rejected, with origins (admin / submission / import / bot) | published / cancelled only. Admin-created only |
| Time window | 24-hour scrubber from now; also "tonight / tomorrow / weekend" in older drafts | API returns **today in Delhi time** (now until midnight IST). The scrubber covers today only |
| Filters | "Vibe picker" (Chill, Loud, Hungry, Sweaty, Curious → several categories each) | The vibe UI component now shows **event types** directly |
| "I'm in" | Adds to "My plans" and shows an *anonymous* "N people are in" | Interest toggle **plus** a separate save/wishlist. Logged-in users can see the **list of interested usernames** |
| People layer | On the main map, per locality, anonymous bubbles, gated on filling that shade | A **separate page** with its own map, v1 cluster engine, not gated, positions from each user's own pin |
| People location | Snapped to a locality centre; no exact coordinates stored | v1 model: the user drops a pin wherever they choose (they can pick a vague spot) and those coordinates are stored |
| Theme override | Auto / Dawn / Day / Dusk / Night | Auto / Night |
| Event fields | `shortLabel` (≤12 chars) for signs, `organiserHandle` | Title is used as the label. No organiser field |
| Near me | Not specified | Built (25 km, opt-in) |

---

## 6. Risks and weak spots (as observed)

### Product
- **Event supply is the main dependency, and it is entirely manual today.** The pivot's premise
  ("the map is full from day one") holds only if someone fills it every day. Today that is one
  admin typing coordinates by hand. The automation that would make supply cheap (LLM import,
  Instagram bot) is unbuilt, and the bot depends on Instagram API access policies (the official
  Business Discovery API only reads Business/Creator accounts and requires an approved Meta app).
- **Freshness is unforgiving.** Events expire daily. A stale or empty map at 9pm on a Friday is
  worse than no map.
- **The people layer's purpose is unclear in v2.** It exists in v1 form on a separate page. The
  "fill a shade to see people" mechanic, connections and messaging are the remains of a different
  product. It is not settled whether people are meant to (a) find friends to go *to events* with,
  (b) find taste-matched people generally, or (c) serve as social proof on events.
- **No sharing loop.** There is no per-event link, no "invite a friend" and no notifications. Growth
  would have to come from people returning to the map unprompted.
- **No business model** has been written down. Ticketing and payments are out of scope.
- **Single-city focus** is deliberate but untested. There is no evidence yet of demand or of
  organiser willingness to submit events.
- **Crowded market.** Going-out discovery in Indian metros already has large and niche players
  (ticketing and going-out apps, event aggregators, and above all Instagram itself, where most
  small organisers announce). This landscape has **not been researched for this brief**. It is
  listed only so the advisor can probe it.

### Technical / operational
- Not deployed. No tests, CI, monitoring or analytics.
- Uncommitted work exists, so the risk of losing it is real.
- Mapbox free tier: 50,000 map loads a month. Each visit or reload counts. There is no plan for
  what happens at the cap.
- Single-page app with no server rendering, so event content is invisible to search engines and
  link previews.
- Several third-party dependencies are fragile. Spotify has already restricted most of its API
  for new apps (only artist search is used), Instagram access is policy-dependent, and LLM
  extraction needs human review.

### Strengths worth keeping in mind
- A distinctive, well-specified visual identity (Pop/Neon, word+time signs, time scrubber), which
  is uncommon in this category.
- Thorough privacy-by-default thinking, enforced in code for v1 features.
- A solid, reusable backend: auth, profiles, connections, messaging and moderation already work.
- Very good documentation and decision logs, which makes handing work to AI coding agents
  effective.

---

## 7. Open questions already on record

**Product (from the roadmap):**
1. What exactly do the time filters show? (now until midnight? until 5 am? tonight, tomorrow,
   weekend?)
2. What should the user see on a Saturday evening? The rest of this weekend or the next one?
3. Does an NCR boundary check use a rough hand-drawn outline or a real administrative boundary?
4. What counts as a "similar title" for duplicate detection?
5. How does the people layer cluster when zoomed out?
6. Do past plans accumulate forever?
7. If a published event changes time or venue, are interested users told? (Notifications are out
   of scope, so edits are currently silent.)
8. Which category does a cross-category event get, e.g. an Old Delhi *food walk*: Food or Walks?

**Technical:** where a canonical NCR locality list comes from; how admins are appointed and
audited; what happens at the Mapbox free-tier limit; how end times are stored when unknown.

**Bigger questions this brief implies but no document answers:**
- Who exactly is the first user, and what is the one job Shades does for them better than
  Instagram plus friends?
- Is Shades an **events product with a social layer**, a **social product that uses events as
  bait**, or a **brand/experience** (the beautiful map) looking for a use?
- What is the minimum supply operation needed to keep NCR's map credible every evening, and who
  does it?
- Should the people layer be kept, reshaped (e.g. "who's going" as the only social feature) or cut?
- What does success look like in 3 months: number of events per night, weekly visitors, organiser
  submissions, connections made?
- Is there an eventual business: organiser promotion, sponsored signs, affiliate ticket links,
  brand partnerships, or none (a passion or portfolio project)?

---

## 8. Glossary

- **NCR**: National Capital Region (Delhi and its satellite cities).
- **IST**: India Standard Time (UTC+5:30). All themes and "today" are computed in IST.
- **Shade**: a user's taste profile in one category. In v1 it was also the globe's viewing lens.
- **Event type**: an admin-managed event category used for filtering.
- **Sign**: an event marker (short word plus time).
- **Veil**: the dimming over everything outside NCR.
- **Pop / Neon**: the day and night visual families.
- **Parked**: code that still exists but is not linked or developed (AI Match, list view, 2D map,
  Letterboxd/Goodreads import).
- **Phase**: the delivery unit used with AI coding agents (0 hygiene, 1 docs, 2 map, 2b fusion UI,
  3 events backend, 4 admin and import, 5 people layer, 6 Instagram bot).
