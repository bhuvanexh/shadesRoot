# Shades — Changelog

Newest first. One section per phase.

## Phase 39 — Cleaner drafts and group logos (2026-12-11)

- **Drafts:** an AI draft whose date has passed, or that is clearly the same event as one already listed (same day, same venue, near-identical name, within 90 minutes), is rejected automatically, with the reason, and can be restored from the Rejected tab. Less certain duplicates still just carry a warning.
- **Group logos:** add a logo to any group in Admin → Groups (also when adding one). It shows wherever the emoji did: group page, Catalogue, event page and rows; without one, the emoji stays.
- **Drafting a group from Instagram** offers its profile picture as the logo; creating the group with the box ticked confirms it.
- **Instagram scans** never read a post twice; a read that crashed halfway is now retried instead of staying stuck. Admin → Instagram shows how many posts were skipped and how many drafts were rejected automatically.
- Also: the Catalogue's small heading no longer wraps beside its tabs.

## Phase 38d — Admin "Add an event" fix (2026-12-07)

- Fixed: Submit did nothing on a new event in the admin form (a missing price-note field threw an error). Editing, approving and drafts were not affected.
- Fixed: the Google Maps link's **Use** button (and other disabled admin buttons) showed a "loading" cursor while merely disabled. A Maps link lookup now gives up after 12 seconds with a clear message.

## Phase 38 — Look pass (2026-12-06)

- Every panel now opens like the intro: a katakana tag and a small kicker, a big lowercase title with one word lit in neon ("tune your dot", "your people", "plans you're eyeing", "put a plan on the map"). Cards get a thin neon edge and faint scanlines; section labels are small mono caps.
- New empty states: "dead chat. fix that", "no one's in yet. be the first", "nothing yet. go bump someone".
- Shade editor: a crate above each list, your covers with rank badges (or name chips for artists, directors and authors).
- The clock says morning, afternoon, evening or after dark, from the actual time.
- Event signs end in "…" instead of being cut mid-word.
- Small links (data credits, "rules of internet") are easier to tap.
- All the wording is in one file, `frontend/src/theme/voice.js`.

## Phase 38c — Mobile pass (2026-12-06)

- Phones: the Day/Night switch is on your account page now; the top bar fits small phones (360 px) without anything overlapping or squeezed.
- The Catalogue's All plans | Near me | Groups switch wraps under the title on small phones.
- The phone keyboard no longer hides what you're typing: sheets move above it, and the chat box (with its Send button), search boxes, pickers and form fields scroll into view.
- Bigger tap area for Edit on your shade cards.

## Phase 38b — Twinkle without lag (2026-12-06)

- The twinkle no longer makes the map redraw: it was redrawing ~8–10 times a second while idle (measured at 4x CPU throttle). It's now three small CSS glows every 4 seconds, skipped on low-end phones. Idle redraws are back to ~0.

## Phase 38a — A living People globe (2026-12-06)

- Zoom in past 11.5 and every dot becomes the person's avatar, ringed in their shade's colour (yours in pink with a white edge).
- Taste labels show three faces of the people there.
- A few dots softly light up every couple of seconds, and every 6 seconds a speech bubble pops up over someone in view with their #1 pick; tap it to open their preview.
- All of it stops while you pan or zoom, behind panels, in background tabs and with reduced motion.

## Phase 37b — Seed guest dots (2026-12-06)

- `scripts/seed-guests.js` (`npm run seed:guests`, or `./deploy/admin.sh seed-guests` on the server) adds ~20 made-up guest dots from `scripts/data/seed-guests.json`: dry run by default, `--apply`, `--refresh`, `--remove`. Picks come from our catalogue, then the provider, then typed text. Owner decision; see DECISIONS.
- `deploy/admin.sh` gains the `seed-guests` command.

## Phase 37 — Stats panel and taste links (2026-12-06)

- **Stats:** a chart button next to People | Events opens "what delhi loves": Music / Film / Books, All time | This week, the top 5 picks of each list with how many people list them (2+ only), covers, and a "you" tag on your own. Tap a pick to see who on the globe listed it, best match first.
- **Area sheet:** "loves" chips with the area's top 3 picks; each opens who picked it.
- **Events:** "3 going also love *Prateek Kuhad*" on the event card and page for signed-in people with a shade; Plans has a **For you** sort.
- API: `GET /people/top`, `GET /people/by-item/:itemId`; events carry `taste`; area items carry their id. The smoke script checks the stats endpoints.

## Phase 36 — Onboarding rework (2026-12-04)

- **Intro:** the People card says "take part in the census", glowing in and out.
- **A centred box on desktop** for sign-in, the profile steps, onboarding and the welcome boxes, with the intro's corner brackets and a mono kicker with katakana. Phones keep the bottom sheet.
- **Profile in 3 steps:** username and pronouns, avatar, then area and the 18+ box.
- **First shade, step by step:** pick Music, Film or Books → pick a list (artists, albums, songs…) → add up to 5 → Done. Chips add the other lists without leaving.
- **Welcome box:** "N others in Delhi have *X* in their top artists" (or "you're early, start exploring"), your archetype and card line, your 3 best matches, Share my card and the Interlinked test, and a nudge to add your area. **Start exploring** flies to your dot and pulses it pink.
- **Events welcome** after choosing Events in the intro: the plan count and kinds of plan with counts; a kind opens the globe filtered to it.
- **Globe:** three one-time tips above the HUD, and a "light your dot" checklist (Shade, Area, then Fist bump, or Save with Google for guests).
- No more **Later** in the shade editor; toasts sit top centre.
- API: `GET /users/me/shades/:shade/welcome`. The smoke script checks it (and runs again: its queue stubs were missing the queues added since Phase 9).

## Phase 35 — Coordinates instead of the admin pin map (2026-12-04)

- The map and "Drop a pin" are removed from the admin event editor. The editor no longer creates a Mapbox map, so no `map-sessions` call.
- New **Coordinates (latitude, longitude)** box: paste what Google Maps gives on right-click (`28.5245, 77.2066`) and press Use or Enter. Junk is explained, a longitude-first pair is flipped and reported, anything outside Delhi NCR is refused, and our nearest area fills in. A set spot shows **Open in Google Maps ↗**.
- Still available: our venue list search, the Google Maps link, and an AI draft's **Use this spot** (now with a "Check it in Google Maps" link). An area-centre suggestion is no longer a one-tap spot.
- The reason Publish/Approve is disabled now shows right above the button.

## Phase 34 — Leaner Instagram reads (2026-12-03)

- Pinned posts are no longer guessed (Meta's API doesn't mark them, and the guess didn't work). Scans read a group's last 5 posts.
- "Draft a group" reads the latest 6 posts (was 12), with one image from each up to 4.
- Reminder: a check of an account with no new posts uses no AI tokens; only posts never read before go to the AI.
- **Line-up posts:** a carousel with more slides than `AI_MAX_IMAGES` whose caption reads like a weekly line-up ("this week", "schedule", "swipe", several days or dates) gets up to 12 slides read (`AI_LINEUP_MAX_IMAGES`). Other posts keep 4.
- **When AI fails:** a post every provider failed on is read again at the next checks (3 tries), or when you paste it again; a check stops as soon as every provider fails, and the remaining groups wait for the next run instead of failing one by one.
- **Reject from the list:** each draft in the inbox has Reject… (reason and note) without opening it.

## Phase 33 — Group drafts from Instagram (2026-12-03)

- **Admin → Groups → Draft a group:** paste an Instagram handle or profile link. The AI reads the bio and 12 posts (pinned ones first, with up to 4 images) and drafts the group: name, description, emoji, colour, WhatsApp/Telegram and website links (only if written), plus kind, regular sessions and areas for reference. Check it in the usual group form, then **Create group**, **Save draft** or **Reject**; creating asks to scan its posts for events.
- **Groups you might add:** accounts tagged in posts we read at least twice, with who tagged them, **Draft this group** and **Ignore**.
- The profile picture shows in admin only. Needs Instagram connected (Admin → AI).

## Phase 32 — Instagram watching (2026-12-03)

- **Admin → AI → Instagram:** connect with the Meta App ID, App Secret and a Graph API Explorer token (swapped for a lasting Page token, stored encrypted). Test, Check all now, Connect again, Disconnect. Each group with a handle shows when it was last checked, its newest post, drafts found and any error, with **Scan now** and **Pause**.
- **Automatic checks** at 09:00, 14:00 and 20:00 IST: each active, unpaused group's newest 10 posts (under 21 days old). A post is never read twice, whether it came in automatically or was pasted.
- **Scans** read a group's pinned posts and its last 5: offered when you create a group with a handle, from Scan now, and for every never-checked group when Instagram is first connected.
- **A post link alone is enough** in New draft from a post: the caption and images come from Instagram. If it can't be fetched (personal or private account, or too old), you're told and what you pasted is read instead.
- A post read before opens its draft. Expired post images are fetched again. One-off drafts whose date passed are rejected as "Already over" each morning.
- New env: `INSTAGRAM_WATCH_ENABLED`, `META_GRAPH_VERSION`.

## Phase 31 — AI event drafts and AI providers (2026-12-03)

- **Admin → Drafts:** paste an organiser's post (caption, post link, Instagram handle, group, up to 6 screenshots, shrunk in the browser and not kept). The AI reads it and every event it finds becomes a draft: **Ready**, **Incomplete** (teasers, missing date/time/venue), **Possible duplicates**, then **Published** or **Rejected** (with a reason). Nothing is published without you.
- **Reviewing:** the source panel shows the post, what the AI read, how to join, teaser details, missing and unsure fields, warnings and possible duplicates (reference only). Below it, the usual event editor, prefilled, with a **one-tap suggested spot** (our places → OpenStreetMap → area centre), **Save draft**, **Publish**, **Reject…**, **Restore**, and **Re-run** with a chosen provider.
- **Our own checks** on what the AI says: IST dates; past, before-the-post and far-off dates flagged; a 00:00 start treated as no time; repeats (daily, weekly, weekdays) with a passed first date moved to the next one; type, price and word filter; the AI's address never used for the map; GCR / CP / HKV / GK spelled out.
- **Admin → AI:** add Gemini, Groq, OpenRouter or any OpenAI-compatible provider by pasting its key (stored encrypted, shown as the last 4 characters), set models, order, on/off and a daily cap, Test it (lists its models), and see calls, tokens and failures for 7 days. If one provider fails the next one reads the post; the server's `GEMINI_API_KEY` runs last.
- Events published from drafts are marked origin **AI drafts** (filter in Admin → Events, which can also filter imports).
- New env: `SECRETS_KEY` (required to save keys), `AI_DRAFTS_ENABLED`, `AI_GEMINI_MODEL`, `AI_MAX_IMAGES`, `AI_PROVIDER_MOCK` (refused in production), `NOMINATIM_URL`, `NOMINATIM_MOCK`.

## Phase 30 — A repeating event shows one date (2026-12-02)

- The cap from Phase 20 is now **one**: a daily or weekly event is one plan in the globe, catalogue, type counts and group lists (its next date), not two. `SERIES_CAP = 1` in `events.query.js`. The event page still lists the coming dates, and an explicit from/to range is returned in full.

## Phase 29 — Misfits Korea event import (2026-12-02)

- `import/misfits-korea.json`: "Gurgaon, Korea Is Calling" at One8 Commune, Golf Course Road, Sunday 6 Dec 2026, 5 to 9 PM, ₹499, type Social, group "Misfits | Gurgaon" (create it in the admin panel first). The shipped-files test covers it.

## Phase 28 — "I'm in" shows where to join officially; milder word filter (2026-12-02)

- **"I'm in" box:** tapping I'm in (event card and event page) opens a box: "You're in. Now make it official. Shades is a catalogue: we list what's on, we don't run it. To officially join, use the links below." It shows the plan's details (when, where, price) and the ways to join: the event's own link (post or tickets), the group's chat (WhatsApp or any link), Instagram and website, a link to the group's page and "Take me there". Visitors get the same box with "Log in to mark I'm in". Removing yourself from a plan shows no box. Only http(s) links are ever shown. Backend: the group summary on an event now carries the group's `links`.
- **Word filter:** the mild words hell, damn, crap, bloody, poop, butt, sex, sexy and ass are allowed too (with god from Phase 27). Swearing, slurs and compounds such as "asshole" are still blocked.

## Phase 27 — Chat fixes (2026-12-02)

- **Composer:** the message box is one field with the text on top and a row under it holding the character count (left) and the send button (right). Long text scrolls inside the box and can no longer run under them (the Phase 10 bottom padding did not help once the text scrolled).
- **Filter:** "god bless you" was blocked ("keep it friendly") because the profanity word list contains "god". "god" and "gods" are removed from the list for every text field. Test in `profanity.test.js`.

## Phase 26 — Catalogue: Groups tab, popular order (2026-12-02)

- **Groups tab:** the Catalogue now has three tabs, All plans, Near me and **Groups** (`/plans/groups`, the same panel, content fades). It lists every live group, with or without plans: "Hosting now" (plans coming up) first, then "No plans right now". Each row: emoji, name, a two-line description, "N upcoming · M going · next Sun, 6 Dec" and the kinds of plan the group hosts. A search box and **kind chips** (Books, Music, Move…, derived from the groups' events, past and upcoming) filter it. Rows ease in one after another; reduced motion is respected. Backend: `GET /groups` now returns every live group (cap 200) with `types`.
- **Popular order:** plans (and "Groups that keep hosting") with people going come first, most going first; **everything else is in a random order** that stays put while the panel is open (a new shuffle each visit). `frontend/src/events/popular.js`.

## Phase 25 — Lodhi Reads import (2026-12-02)

- `import/lodhi-reads.json`: one weekly series, "Sunday Reading at Lodhi Garden", Sundays 10:30 AM to 1:30 PM from 6 Dec 2026, no end date, free, type Books, group "Lodhi Reads" (create it in the admin panel first). The shipped-files test covers it.
- **Data fix:** "Lodhi Garden" in the places file was at 28.5923, 77.2341 (near Nizamuddin); moved to the owner's pin (28.5933, 77.2197) and its area changed from Nizamuddin to Lodhi Estate. Takes effect with the next places seed (the deploy runs it).

## Phase 24 — Onboarding hint, find my dot (2026-12-02)

- **Onboarding ("Fill one shade"):** the "Later" button is gone; in its place a line: "Just put in any one of your favourite movies, songs or books." The panel's close button still leaves.
- **Find my dot:** in People mode a crosshair button (under the "N here" list button, shown only to someone who has a dot) flies to and zooms into your own dot. It goes to the dot's place on the globe, never your exact location.

## Phase 23 — Intro: Events or People; People needs an account (2026-12-02)

- **Intro:** after the animation, "where do u wanna start ?" with two neon cards replacing the shade pick: **EVENTS** and **PEOPLE** (display font, HUD corner brackets, a number and a katakana tag, an arrow on hover), each with an italic hint underneath ("no login needed, until you wanna join one" / "pro tip: you can use a guest account"). Skip goes to Events. The intro's seen-flag is bumped to v5 so everyone sees it once more. Analytics `intro_completed` now carries `mode` (events | people) instead of `picks`; `shade_picked` is no longer sent from the intro.
- **People needs an account:** a visitor who chooses People in the intro, taps the PEOPLE toggle or opens `?mode=people` gets the sign-in sheet with a "Find your people" banner (`introConfig.peopleBanner`); a visitor's map always reads as Events. After sign-in they land on the People globe. **Server:** `GET /people/dots`, `/areas`, `/picks` now return 401 without an account (`/people/stats` stays public); tests and the auth smoke script updated.
- **The People gate looks like People:** while the "Find your people" sheet is open the toggle already reads PEOPLE and the globe behind is veiled hard (a heavy backdrop on phones and desktop). Closing the sheet without signing in, or tapping EVENTS, puts the toggle back on Events and clears the sheet's `?reason=` and `?next=` from the address.
- **Attendees:** visitors see "Log in to see all attendees" on the event card and the event page (no count, no faces).
- Amends the AGENT_RULES invariant on browsing (see DECISIONS).

## Phase 22 — Dice loader (2026-12-02)

- The dice on the events globe: the open plan closes at once, the dock shows a spinner and "Picking a plan for you…" while the globe flies, the dice keeps turning (and is disabled), and the new plan opens on arrival. It never picks the plan that was just open (unless it is the only one). A 6 second safety stops the loader if the flight never ends. Reduced motion shows the text without spinning.

## Phase 21 — Event page crash fix (2026-12-02)

- **Fix:** the event page crashed ("Minified React error #310") because the "who's going" note timer added in Phase 20 was a hook placed after the page's early returns, so the first render (still loading) ran fewer hooks than the next. Moved it above them. Confirmed in a browser: the committed version never rendered the page, the fix does.
- **Guard:** `react-hooks/rules-of-hooks` is now an error in the frontend lint (it was a warning, which is why it slipped through).

## Phase 20 — A repeating event shows its next two dates (2026-12-02)

- A daily or weekly event is now two plans in the globe and catalogue lists (the next two dates), not
  one per day for 90 days (five daily board-gaming series had made 449 plans). The same cap applies to
  the type counts, the groups list and a group page's upcoming and past lists. The event page still
  lists the upcoming dates. An explicit from/to range is returned in full. `capSeries` in
  `events.query.js`; `SERIES_CAP = 2`.
- **Cluster tap (People globe):** tapping a merged label ("Delhi NCR", a region) now zooms to frame
  the people inside and always at least about one zoom step closer, landing where the smaller labels
  show; if that would not be a real step (it would not split), it goes on into the dot cloud. Before, it
  flew to a fixed zoom that could leave the same cluster in place. Clusters carry a `bounds` box.
- **Chat date dividers:** a line with "Today", "Yesterday" or the date (IST; the year too for another year) appears between messages from different days in /b/ and in 1:1 chats, and above the oldest loaded message. `frontend/src/events/chatDays.js`.
- **Who's going on the globe:** a small solid panel listing each person's picture and @username (each a
  link to their profile) instead of bare text. With nobody going it says so and goes away by itself
  after 1.5 seconds; the event page's empty note does the same.
- Test fix: the Phase 15f change to the group chat link had left one groups test expecting a wa.me link
  to be refused; it now checks a javascript: link.

## Phase 19 — Outside click closes "Who's going"; bigger, brighter people dots (2026-12-02)

- The "Who's going" list now closes with the event card (a click on the globe, Escape, or opening another event).
- People dots are about 1.5x bigger and brighter, and their glow is larger and stronger where it is drawn (zoomed in; still not at the city-wide zoom, for the frame rate). Values are in `frontend/src/map/people/layers.js`.

## Phase 18 — Price details text, repeating imports (2026-12-02)

- **Price details:** an optional free-text note (max 80 characters, profanity-filtered) beside Free / Paid /
  Not sure and the amount, for ranges and passes ("Monthly pass ₹399"). The Free and Paid filters still use
  the kind. On the event card a note longer than 24 characters is trimmed with "…" and opens in a small
  popover on tap; the event page shows it in full. Entered on the Submit form and in the admin editor.
  New field `price.note`; no migration.
- **Import:** `repeats` accepts "daily", "weekly" or weekdays ("mon,wed,fri") with an optional `until`;
  `price` text that isn't a number becomes the note (`priceNote` adds one); the duplicate check now
  includes the area (two branches of one chain no longer count as one event). New files:
  `import/takeover.json`, `import/board-gaming.json` (5 daily game nights, 8 to 11:30 PM, from 5 Dec).

## Phase 17 — Bulk event import (2026-12-01)

- `npm run events:import -- <file.json> --as <admin username> [--apply] [--allow-remote]`: creates events
  from a JSON file through the admin create service (same checks, venue saving and spot rule), marked
  `origin: import`. A dry run unless `--apply`; re-running skips events with the same title, start and
  venue. Rows with coordinates publish; rows without are saved as drafts; price defaults to "not sure";
  missing event types are created; the group must already exist. First file: `import/all-things-fun.json`.
  Code: `backend/src/services/events/importEvents.js`, `backend/scripts/import-events.js`.

## Phase 16 — Submit panel polish, one search, catalogue, dots (2026-12-01)

- **Submit panel:** sections ("The event", "When", "Where", "More details") with clear headings; Date on its
  own row, Starts and Ends side by side (no overlap in the 420 px panel); field labels smaller and dimmer.
- **One search:** the optional section is a single box that finds our places and our areas together
  (areas are tagged "Area"; picking one sets the area and puts the event near its centre). The Google
  Maps link sits with the fields (optional). The pin button is admin-only.
- **Backdrop:** on desktop the Submit panel dims and blurs the globe, like the other page panels.
- **Event card:** the address is behind a Show/Hide address button; the line under the title is the
  venue's own name (the area only when there is none).
- **Dots:** when your dot first lights (shade filled and location set) the globe's people data is re-read
  at once; other people's dots still refresh every 2 minutes (server cache 60 s).
- **Catalogue:** the globe's "Plans" button and panel title read "Catalogue" (routes unchanged).
- **Areas data:** 66 repeated area names get distinct labels ("JJ Colony, near Ravi Nagar"; the same name in
  two cities gets the city); 15 well-known places added (Akshardham, Delhi Cantt, Burari, Basant Lok, Khan
  Market, Red Fort, India Gate, Munirka, JNU, Sundar Nagar, Cyber Hub, Golf Course Road, MG Road,
  Botanical Garden, Hauz Khas Village). `tools/places/apply-fixes.cjs` redoes this after a rebuild.
  Run `npm run places:seed` (the deploy does) to load it; admin-edited areas are left alone.

## Phase 15 — Address first for events, optional pin, area search fix (2026-12-01)

- **Events:** every event needs a venue name, a **full address** and an **area** (free text). Our area
  list and an exact spot (a Google Maps link or a pin) are optional extras under "Optional: match our
  area list and the exact spot". Without them the event has no map position yet.
- **Admin:** the review editor warns when a submission has no exact spot and **Approve waits** until
  you set one (search our places, paste a Google Maps link or drop the pin). The server enforces it
  (`LOCATION_REQUIRED`), also when publishing an admin event. Duplicate warnings skip unplaced events.
- **Pin map:** optional and collapsed; a note says a Google Maps link is the surest way (the map has
  no street names).
- **Fix:** the area search in Settings (and sign-up and the venue form) said "No area by that name"
  in browsers that had cached the empty list from before prod was seeded. `/areas` now revalidates
  (ETag) instead of a 1-hour `max-age`, and an empty list is treated as an error and retried.
- **Admin add/edit (15b):** the spot comes first (a place from our list, a Google Maps link or a pin);
  the address is only required when there is no spot, and the area is optional. Public submissions
  are unchanged (name, full address and area required).
- **Any group link (15f):** the group's chat link in the admin form accepts any http(s) link (WhatsApp, Telegram…); other schemes are refused as the link is an href. The public button reads "Join them".
- **Address first (15e):** the submit form and the admin editor show venue name, full address and area
  straight away; the places search, area list, Google Maps link and pin map are one collapsed "Optional"
  section (the admin's map too). A listed place fills the fields; its address can still be typed.
  The API now accepts `venueId` with `place`. Search input style fixed (double border).
- **Guests (15d):** guests can submit events for review (the owner's change; supersedes the 15c idea of
  sending them to Google first). Server: submissions and venue lookups need an account, not a Google
  one. They hear back in the app (no email) and the page says so. "Add an event" is also on the
  profile page.
- **Data model:** `Event.location` is optional (absent only on an unplaced draft). No migration.

## Phase 14 — Our own Delhi NCR areas and places (2026-12-01)

- **Data:** 1,534 areas (city > area > sub-area, e.g. "Sector 14, Dwarka") and 1,207 places (246 metro
  and 18 railway stations, malls, cinemas, theatres, music venues and clubs, bars, museums, galleries,
  stadiums, parks, landmarks, markets, campuses) built from Overture Maps and Wikipedia with
  `tools/places/`, shipped in `backend/src/seed/data/`, loaded by `npm run places:seed` (deploy.sh runs
  it after the migrations; it never overwrites admin edits).
- **People:** "Use my location" or pick your area from our list (searched on the device). The dot is
  named from our areas; only the cell and the area's key reach the server.
- **Events:** the venue picker searches our places. "Can't find it? Add the venue": name, full address
  and area, plus a Google Maps link or a pin for the exact spot; without one the event sits at the area,
  marked approximate (admins see a warning). The address shows on the event card and page, and
  directions use it when the pin is approximate.
- **Admin:** the Venues tab is now **Places**: search, filter by kind, rename, fix a spot with a Google
  Maps link, hide/show, delete, add a place from a link.
- **Removed:** MapTiler geocoding (`/geo` endpoints, `MAPTILER_API_KEY`, `GEOCODING_PROVIDER`).

## Phase 13, part I — Globe button and favicon (2026-12-01)

- The 🌍/📍 icons are back, a little larger. Zoomed in past the NCR view, the first tap returns to it;
  from the NCR view it goes to the world; from the world back to Delhi. New favicon.

## Phase 13, part H — All upcoming plans by default (2026-11-30)

- Events open on "All upcoming" (today and the next 89 days); "No events found." for the dice.

## Phase 13, part G — Visitor counts (2026-11-30)

- Page views are sent to Umami (one per route change, scrubbed path only, no referrer, not for
  `/admin`); `/g/:slug` joins the scrubbed paths. Umami shows visitors, devices, countries and cities.
- The admin Launch board shows a link to the Umami share page when `VITE_ANALYTICS_DASHBOARD_URL` is
  set (new build setting in the Dockerfile, compose and `.env.prod.example`).

## Phase 13 — Deploy (2026-11-30)

- **Production setup** in the root repo's `deploy/`: a two-stage `Dockerfile` (builds the website,
  then a small Node image with the API serving it), `compose.prod.yml` (Caddy, API, worker, MongoDB 7
  with a small cache, Redis with no eviction), `Caddyfile` (automatic HTTPS) and
  `Caddyfile.cloudflare` (origin certificate, Cloudflare's real visitor IP), `.env.prod.example`.
- **Scripts:** `deploy.sh` (pull, build, migrate, wait for health, roll back to the previous image if
  unhealthy), `backup.sh` (nightly database copy to S3), `catalog-import.sh` (load the laptop's music,
  film and book index and clear its test picks), `admin.sh` (promote, logs, database shell, restore).
- **Backend:** real visitor IPs behind the proxy (rate limits work per person again); outside-API
  pacing shared between API and worker through Redis; production refuses mock sign-in or catalogue;
  `promote-admin` works in production with `--confirm-production`; the migration runner exits when
  done (it waited forever on the open Redis connection); access logs in the standard format.
- `docs/v3/DEPLOY_STEPS.md` Part B now has the exact commands, first on the IP address, then the domain.

## Phase 12, part E — Hover and press feedback (2026-11-29)

- New `frontend/src/theme/interactions.css`, loaded last. Buttons and links that had no hover state
  now ease in a response: solid actions (profile CTA, "Bump", event primary) rise 1px and glow;
  outlined and quiet ones take an accent border and a faint fill; tabs brighten; round icon
  buttons get a ring and the icon grows slightly; map controls brighten and glow; text links
  brighten. The shared `.btn-*` buttons get a stronger glow, and the quiet and red ones a lift.
- Every rule is wrapped in `:where()`, so a control's own hover or selected style always wins.
  Hover effects apply only on mouse devices, press feedback (a small dip) on all, keyboard focus gets
  an accent ring, and reduced motion removes the movement and keeps the colour change.

## Phase 12, part D — Admin: add by name (2026-11-29)

- **Add by name** (admin Catalogue tab, new section): pick a kind (song, album, artist, film, book,
  director, author), type or paste up to 20 names, one per line. Each is searched in every source
  (music: Apple's India catalogue, then MusicBrainz for what Apple lacks; films: TMDb; books: Open
  Library); results already in the catalogue are marked with their Shades pick count. You review
  each name (best match pre-selected, or "Skip this one"), then "Add n selected".
- **What comes with an item:** an Apple artist joins the core list and brings their songs and
  albums at a depth you choose (Standard 60/10 by default, Deep 120/20, Light 20/5; adding again at
  a deeper level brings more); an Apple album brings its songs; a song is added alone; a film brings
  its director and a book its author as items of their own. Something already in the catalogue is
  only lifted.
- **Priority:** everything added is lifted slightly in search (boost 1, ×10 in ranking; never
  lowered if already higher; typed items never).
- A search that fails shows why with "Try again"; a source that did not answer is noted; failed adds
  can be retried without redoing the rest. Apple is searched from the server for this screen only,
  one call at a time.
- **Faster covers:** Apple's covers load in about 60 ms, Cover Art Archive's (MusicBrainz) in about
  3 s. An album or song picked from MusicBrainz kept its slow cover even when Apple has the same
  one (the core import skipped it because someone had picked it). It now takes Apple's cover: by a
  one-off pass that asks Apple by name (`npm run catalog:covers plan | apply --dir <folder> |
  restore --file <file>`; local database only, old covers saved and restorable), and automatically
  when a MusicBrainz item is picked, when an import skips a picked item, and when an admin adds one
  that already exists. Only the cover changes.
- Backend: `GET /admin/catalog/lookup`, `POST /admin/catalog/add-by-name` (admin only, audited);
  `core.addAppleItem` (depth choice), Apple admin search with a mock. The old link box moved to
  "Paste a link & boost". No new dependencies, no migrations. Tests: 15 backend integration, 12
  frontend; the auth smoke script covers it.

## Phase 12, part C — Button polish (2026-11-29)

- **Shade panel:** the bottom bar is now compact icon buttons: ✓ Save, Share (or "Later →"
  while onboarding) and a red trash "Remove" (icon only on phones, with its label for screen
  readers). The "Add at least one item" hint sits under the bar instead of squeezing it.
- **All buttons:** the main action has a soft top-lit gradient and glow in the theme's accent, the
  quiet one a hairline border that warms on hover, and both lift slightly on hover and press in.
  New `DangerButton` (tinted red, or `solid` for a final confirm); the delete-confirm dialog and
  "Delete my account" use it instead of the pink accent. `.btn-sm` is the compact size. Colours come
  from the theme tokens; reduced motion turns the lift and press off.
- **Popups:** the title sits beside the ✕ (no empty row above it), with even spacing: 28 px
  around, 20 px between title, text and buttons.
- **Covers, consistently:** every album, song, film and book in profile lists, the shade editor,
  the picker and the person preview now has a tile. No cover (or a broken one) shows a stand-in in
  the shade's colour with a glyph for the kind. Artists, directors and authors have no images (no
  source gives us photos of people, and you chose name-only), so their rows are the name with its
  subtitle underneath (genre, "known for", best-known work). Fixed slots and 48 px rows keep titles
  aligned across squares, posters and name-only lists. Profile rows show the subtitle (artist,
  year) under the title. In the map preview, item names are smaller (13 px) and the shade
  labels are vertically centred; the cover strip shows **real covers only**, and only when at
  least two picks have one (up to five, then "+n"), so a person whose picks mostly lack covers gets
  no strip of made-up tiles.
- **Detail card:** on profile lists (yours and other people's) every row is tappable and opens a
  small card beside it: full title, subtitle, a bigger cover (albums, songs, films, books),
  "Listen on Apple Music" for Apple items, and a note for items typed in their own words. It
  closes on Escape (without closing the panel), a press outside, scrolling, resizing or its cross,
  and focus returns to the row. The old small Apple link on each row moved into the card.
- Frontend only; no new dependencies, no migrations.

## Phase 12, part B — Music UI, cards and the admin Catalogue tab (2026-11-29)

- **Share cards:** no location any more (no locality text, no lit area; the plain NCR outline
  stays). Each row of albums, songs, films and books carries a small cover; artists, directors and
  authors stay name-only. The line at the foot is now "Rarer than 84% of Delhi" (from 70%), else
  "Only 4 people in Delhi have “Masaan” in their list" (your rarest pick, if 2 to 10 people have
  it), else "Founding dot #23".
- **Covers elsewhere:** profile lists show covers next to titles, and the person preview on the map
  shows a strip of their covers. A cover that won't load leaves a tidy gap.
- **A better "add" box:** it's a text box first. Click it and "Popular on Shades" appears; type and
  matches appear almost at once, the best one highlighted. **Enter takes the highlighted one**, with
  a small press animation. Matches from MusicBrainz join below only when we find fewer than three,
  and if that fails you won't see an error. The last row always lets you add exactly what you typed.
  The box scrolls itself into place so the whole list is visible, including with the phone keyboard
  up. It stays a plain text box until you start typing, and results are ordered by how well they
  match what you typed, so a song like "Not You Too" no longer hides under loose matches; typing the
  artist as well ("not you too drake") now finds it.
- **Music search, ranked for India:** typing now also searches Apple's catalogue for India from
  your browser, so the songs people here actually play come first ("drake" → Hotline Bling, One
  Dance, God's Plan; new releases like ICEMAN show up the day they're out). What people on Shades
  picked and India's most-played chart rank highest. If Apple is busy, MusicBrainz quietly
  stands in. Songs picked from Apple link to Apple Music.
- **A hand-picked core catalogue:** about 460 artists (Indian first, then pop, hip-hop, R&B, rock
  and more) with their best songs and albums are kept in our own database, in the order India
  actually plays them, including this year's releases (all of Drake's ICEMAN, for one). The big
  ListenBrainz index was retired and archived; new releases by these artists are added weekly.
- **Admin → Catalogue:** the index at a glance (counts, storage, each job and "Run now"), the typed
  items waiting for a match (merge, "none of these", undo), adding an artist, album or song by
  MusicBrainz link, and boosting items.
- **Index cleanup tooling:** the obscure-artist cleanup now also trims the long tail of albums for
  mid-level and small global artists, resumes after a stop, and gives up on stuck requests.

## Phase 12, part A — The music index and the nightly reconcile (2026-11-28)

Backend only; the visible parts (picker, covers in lists, admin Catalogue tab) come in part B.

- **A music index of its own:** popular artists, albums and songs from ListenBrainz, imported in the
  background with listener counts, genres and album covers. Run `npm run catalog:import` locally
  (it carries on where it stopped). It needs a free ListenBrainz token in `LISTENBRAINZ_TOKEN`. A
  starter list of about 66 mostly Indian artists goes first, because the open data has few of them.
- **Faster, better music search:** results come from the index in a couple of milliseconds, most
  picked on Shades first, then the most listened, with exact titles lifted. MusicBrainz is asked
  only when the index finds fewer than 3, and if it's slow or down nothing breaks. There's a new
  "Popular on Shades" list for before you type.
- **A real share of Indian music:** ListenBrainz's charts hold almost no Indian artists, so the
  import reserves about 40% of the index for them (setting `CATALOG_INDIAN_SHARE`). The starter
  list goes first, then artists they've recorded with, and Indian artists get longer lists (20 albums
  and 50 songs against 12 and 20). There is no listener floor, so quieter songs stay in.
  First full run: 50,000 items (36,582 songs, 10,455 albums, 2,963 artists), 39% from Indian artists.
  Second run, for the rest of the global queue: 150,000 items (101,404 songs, 41,758 albums,
  6,867 artists); Indian artists are 14% now, as only so many of them could be found.
- **Obscure artists cleared out:** artists nobody has heard of (weak on ListenBrainz, YouTube and
  Wikipedia alike, nothing anyone has picked) are removed, and "Traditional"/dummy entries with
  them. Indian and South Asian artists, and anyone credited with them, are never touched. First
  run: 22 artists, 470 items. Every removal can be undone from a backup file.
- **Album covers:** albums (and songs, through their album) now carry a cover, so the picker and the
  shade editor show music art too. Artists stay name-only.
- **Typed items tidy themselves up:**
  - "Kasoor - Prateek Kuhad", "kasoor by Prateek Kuhad (Live)" and "KASOOR — prateek kuhad" are now
    one item.
  - Every night, typed music items are matched with the real catalogue item when there's exactly
    one clear answer. Lists keep their order, duplicates fold into one, and counts stay exact.
  - Anything uncertain, and typed items that look like typos of each other, wait in an admin review
    list. Every merge can be undone.
- **Stays fresh:** new picks are searchable at once, "trending" counts the last 7 days, listener
  counts refresh weekly, and new albums by known artists are picked up weekly.
- **Admin API:** index status, the review list (merge / dismiss / undo), add an item by MusicBrainz
  link, boost an item, run any catalogue job now.
- **Migration 007:** new fields on existing items; typed items re-keyed with the stronger cleaning
  (two that now mean the same thing are merged); list entries get the date they were added.

## Phase 11 — Events overhaul (2026-11-26)

- **Events on profiles:** a **Shades | Events** toggle on a profile (it remembers which half you had
  open; the pill slides and the panel fades in, both off with reduced motion). Events shows what
  they're **going** to, what they're **interested** in (their saved events) and where they've **been**
  (last 60 days), each section hidden when empty, with a loading shimmer and a clear message when
  signed out, private or empty. Tapping a dot on the globe adds one line — "2 going · 5 been to" —
  that opens the profile on Events. "Show my events on my profile" in Settings now covers all
  three lists (it used to cover only the events you're in).
- **Bright-mode toast:** every time you switch the lighting to Day, a small card slides in at the top
  with the `brightmode.jpg` image and the words "Bright mode", then fades after ~2 s. Switching back and
  forth replaces it rather than stacking; re-tapping Day while already in Day does nothing; reduced motion
  turns the slide off. The image is a cartoon still, which spec §15 ("original art only") rules out —
  flagged to the owner in DECISIONS.
- **Theme, simplified:** no more time-of-day auto-follow. Just two lightings now, Day and Night
  (the default), picked from the same toggle as before — dawn and dusk are gone, along with the
  "Auto" option that used to cycle through all four by the clock.
- **Your account page, tidied up:** Settings is now a bigger icon-only button (no label) beside the
  location line, vertically centred on it rather than stretching that row to its own height, with
  the username/pronouns/location/email sitting slightly lower against the avatar and a touch more
  room between pronouns and location; "Take the Interlinked test with me" is "Interlinked test" so
  it sits on one line with "Share my card" (both `/me` and your own public profile), each now with
  an icon (share / link); each shade's card and row — filled or still locked — picks up its own
  accent colour (Music cyan, Film pink, Books amber), the same ones used on the share cards and the
  intro; "N of 3 filled" is a clearer, full-contrast pill instead of a small blurry one.
- **Person preview, richer:** each shade's row now shows every pick, not just the #1 item
  ("In Rainbows, Kandisa, OK Computer"), truncated to one line. A "Trust, trust who ??" stranger-safety
  note fills the space below (hidden on your own preview).
- **"Quiet here":** pan or zoom into an empty part of the map and a pill names the nearest people
  ("14 dots in Saket ↗ 4 km") or plans ("3 in Hauz Khas ↗ 6 km"), with an arrow pointing at
  them; one tap flies there. It only shows when the view is truly empty, waits half a second
  after the map stops, and never moves the camera on its own.
- **Calm bottom bar:** the dice, "18 plans today in Delhi NCR" and a **Plans** button (with a badge
  when filters are on). No shade chips in Events.
- **Plans panel:** All plans | Near me beside the title, search, a **When** pill with counts ("Today (18)"),
  one **Filters** button for kinds that actually have plans coming up, price and a time, Groups that keep
  hosting, and a list sorted by Popular (Sort in the list header). Filters apply to the globe.
- **Fixes:** a group's upcoming count is the same on its card and on its page; scrollbars are thin, rounded and themed.
- **Near me works:** it frames you and the nearest plans and lists them by distance. It no longer
  switches itself on or moves the map when the browser already had your location.
- **Same place:** two plans at one venue show as one sign ("· 2 plans") that opens a short list.
- **Event page** (`/e/…`): live status, I'm in, Take me there, Share, Save, Add to calendar, the
  organising group, who's going. Shared links open it straight on the events globe; the intro waits
  until the visitor switches to People.
- **Organising groups** (`/g/…`): what they do, Instagram / WhatsApp / website, upcoming and past
  plans. Admins manage them (new Groups tab, picker in the editor); submitters can pick one or
  suggest a new one with their event.
- **Plans on profiles:** the events someone is in, for signed-in viewers; hide them in Settings.
- Dev: demo groups seeded and attached to demo events; two of today's demo plans share a venue.

## Phase 10 — UX pass after review (2026-11-24)

- **Intro, simpler and quicker:** the first line is just "you look lost CUH", then "Shades can fix
  that." "CUH" is the punchline: capitals, the display font, bigger, neon pink with a flicker. The
  intro reaches the picker in about 4 seconds (it was about 10). In "Pick your shade" the word
  "shade" glows, and every pick shows a quick "Music, interlinked!" toast.
- **Socials, compact:** Instagram, a music link and Letterboxd up front; Goodreads, Discord, X and
  an other link behind icons; placeholders instead of hint text; usernames, not URLs. The one
  music field takes Spotify or Apple Music links (profiles show "Apple Music" for those). The
  settings card went from about 800 px to about 390 px and the fist-bump sheet from about 840 px
  to about 420 px; both fit a 360 × 640 phone without scrolling.
- **Fixed:** modals opened from a map panel were clipped to the panel (the fist-bump sheet lost
  its title and close button); they now centre on the screen.
- **Demo events always there:** `npm run dev:local` re-dates the local demo events around now on
  every start (16 today, 8 on now; more tomorrow and at the weekend; 11 weekly series). Local
  database only.
- **Globe:** clear icons on taste labels (music note, clapperboard, open book); dots are much easier
  to hover and tap (invisible hit area about 3× the dot), and usernames are tappable; other cities
  show a faded name, with "Mumbai · coming soon" on hover or tap. Place names are amber and bold
  so they never look like usernames.
- **People lists:** a "☰ N here" pill lists everyone in view, or everyone near your dot ("~3 km").
  With a shade chip on, every people list (area, In view, Near me) shows just that shade, one line
  per person that rotates through their top albums, artists and songs ("ALBUMS Blonde, AM, In
  Rainbows"), titles only. New public `GET /people/picks`.
- **Clusters merge when you zoom out:** crowded local clusters become regions ("South Delhi · 655") and finally one "Delhi NCR · 2030"; tapping zooms in.
- **Place names stay visible:** the names of the busiest places (Connaught Place, Saket…) now show with the dots from zoom 10.5, larger and brighter, and can no longer be pushed out by usernames. Cluster labels fade in.
- **Dev data:** `npm run seed:load` now makes 1,200 people (was 2,000) with real-looking usernames instead of load_0001…. Re-run it to refresh the local globe.
- **Search in people lists** (area, In view, Near me): type part of a username; In view looks at everyone on the map.
- **Event card** redesigned: save, share and close are small round icons top right; a LIVE NOW pill; the venue on one clean line; a soft "who's going" row; two buttons (I'm in, Take me there). On phones the card hugs its content instead of stretching.
- **People HUD** is one short line: "2027 anons putting Delhi on the map" (no milestone text; the dev demo note is a tooltip).
- **/b/ chat** (was Base): new header and rules link; the admin ⋯ menu is a popover; closing a profile opened from the chat returns to the same message; count and a send icon sit inside the message box.
- **Coming soon** is a faded item with a hint on hover or tap, instead of the word "soon".
- **Events:** pick several event types at once ("🎸 Music + 2", kept in the link).
- **Panels:** slide in and out; on desktop the map behind page panels dims and blurs slightly, and a
  click there closes the panel.
- **Motion:** sliding People | Events highlight, soft presses, shimmer skeletons, a thin first-load
  progress bar, content fades inside panels. All off with reduced motion.
- **Toasts** speak "interlinked" when something works ("Your dot is interlinked ✨", "Bump sent. Interlink pending", "Link copied. Go interlink"); errors stay plain.
- **Placeholders** look like hints (lighter, italic). **Mapbox attribution** is the compact ⓘ beside
  the logo (both stay, per Mapbox terms).
- Measured: no frame-rate loss against Phase 9 in an alternating A/B (390 × 844, 4× CPU: dot cloud
  60 fps median vs Phase 9's 30 in the same session).

## Phase 10 — UX pass: avatars (2026-11-24)

- **Avatars are real images now.** The 24 generated geometric SVGs are replaced by the owner's
  images, cropped to squares (custom crops for 11 of them) and served as 96 px / 256 px WebP
  (≈ 1.9 kB / 7.3 kB each, cached forever by content hash). Same ids, so everyone keeps their pick.
  Share cards and link previews use matching 256 px JPEGs.
- **`npm run avatars`** (frontend) rebuilds everything from `frontend/avatars-src/`; the old
  `generate-avatars.mjs` and both copies of `avatars.svg` are gone (N52).

## Phase 9 — Intro, admin board, analytics, polish (2026-11-24)

- **First-visit intro** over the globe: "you look lonely." glitches into the Shades line, then
  "Pick your shade" (Music, Film, Books; Other "soon"; Skip). One pick preselects that chip. The map
  chunk loads while it plays. All copy, art and timings are placeholders in one config file.
  Settings → **Replay intro**. Shared links skip it.
- **Admin console:** a **Launch board** (dots, founding, accounts, shades, Interlinked funnel, fist
  bumps, submissions; totals and last 7 days); **Moderation** (reports with what they point at;
  people search with ban / unban, force-rename and mute; Base slow mode and reported messages);
  **Charts** (Delhi's shade PNGs, ≥ 3 people per item); **Audit log** of every admin change.
- **Banned accounts** are signed out with "This account is suspended" and hidden everywhere until
  unbanned. **Renamed** people get a notification.
- **Analytics:** a Umami adapter behind `VITE_ANALYTICS_*` (off until configured) with the 16
  launch events, allow-listed and free of personal data.
- **Polish:** panel skeletons, error states with retry, an offline banner, smarter retries and a
  20 s timeout; landmarks, labels and contrast fixed so axe reports no violations on any screen at
  390 × 844 and 1440 × 900.
- **Budgets (spec §17), measured:** initial JS 156.4 kB gzipped (≤ 200); everything before the
  intro's first paint ≈ 259 kB (≤ 300); people payload at 2,010 dots 44.0 kB gzipped (≤ 150); map
  chunk requested at 74 ms (desktop) / 726 ms (390 × 844, 4× CPU, Fast 4G) while the intro is open;
  ≤ 12 DOM markers seen. Frame rates are from software WebGL (pessimistic): phones 30–60 fps, desktop
  7–9 fps; check on a real device.
- **Under the hood:** `AdminAction` model; `User.ban`, `InterlinkedTest.opens`; `/api/v1/admin/*`
  routes; smoke test covers the admin console; v1 Postman collection archived.

## Phase 8 — Events v3 (2026-11-24)

- **When:** Events mode has **Today · Tomorrow · This weekend** chips (kept in the link); the time
  scrubber works within the chosen day, with a Sat | Sun switch at the weekend. Everything is in
  India time.
- **Shades:** event types now belong to a shade (Music, Film, Books, Other), and the shade chips
  filter events by it. Admins can change a type's shade.
- **Weekly events:** an event can repeat on chosen weekdays with an optional end date; admins can
  cancel or restore single dates.
- **Event card:** how many are going for everyone, faces for signed-in people (never anyone
  blocked), "Every Tue · Sat" for weekly events, and a **Share** button. `/e/<id>` links open the
  card even outside the chosen window.
- **Submit an event** (Google users): title, type, date and time, venue search or a pin on the map,
  price, source link and a note. Up to 5 a day. Submitters see their submissions and are told the
  decision in the app and by email.
- **Admin console** in tabs: events list and filters; an editor with venue search, a draggable pin
  and saved venues (no coordinates), weekly repeat and single-date cancels; the submissions queue
  with duplicate warnings, approve / edit / reject with a reason; event types with shade; the
  saved venues library.
- **Under the hood:** migration `006-v3-events` (shades on types, origin on events, going rows,
  venue library); geocoding mock for development and tests; flag `FEATURE_EVENT_SUBMISSIONS` on.

## Phase 7 — Base chat (2026-11-23)

- **Base:** one public room over the map (bottom sheet on phones, side panel on desktop), opened from
  the top bar with an unread dot. Messages are live for signed-in people; visitors read (refreshed
  every 15 s) and are invited to join as a guest or sign in.
- **Posting rules (server-enforced):** ≤ 500 characters of plain text, profanity filter, 1 message
  every 3 s and 30 per 10 minutes (the composer counts down), muted people can't post, slow mode
  (1 per 30 s).
- **Moderation:** report a message; admins delete, mute (24 h / permanent) and toggle slow mode, all
  live. Blocked people never see each other's messages.
- **History:** 30 days, 50 per page, virtualised list with older messages loading as you scroll up.
- **Under the hood:** one shared socket for notifications and Base; `BaseMessage` model with a TTL
  index; `settings` collection; flag on.

## Phase 6 — Share loop (2026-11-23)

- **Shade cards:** story-sized PNGs (each shade, and all shades) with ranked lists, archetype, rarity
  or founding line, and a glowing NCR outline with your area lit. Rendered on the server (satori +
  resvg), fonts embedded incl. Devanagari, cached. "Share my card" on your profile, account panel and
  shade editor: Web Share with the image on phones, download + copy link elsewhere.
- **Archetypes:** ~30 DRAFT archetypes (owner rewrites); Gemini picks for music and books, rules for
  film and as fallback.
- **Rarity:** "Rarer than N% of Delhi" once a shade has 30 people; hourly job.
- **Interlinked test** (`/i/:code`, flag on): "How interlinked are you with @x?" → sign in → fill a
  shade (theirs suggested) → percent, verdict, shared items, top reason, result card, share, fist
  bump. The owner is notified and emailed. "Take the Interlinked test with me" on your profile.
- **Link previews:** `/u/:username`, `/i/:code`, `/e/:id` serve escaped OG/Twitter tags and a
  1200×630 image; Express serves the built frontend in production.
- **Dev:** `npm run dev:memory` (in-memory MongoDB); analytics no-op hooks.

## Phase 5 — Matching, profiles, fist bump, notifications (2026-11-22)

- **Matching:** same item (rarity- and rank-weighted), same creator, same corner. Reasons like "You
  both put *Paris, Texas* in your top 5. Only 3 people in Delhi did." Formula in spec §6.2, enforced by
  calibration tests. `GET /match/:userId`, `POST /match/priorities`.
- **Profiles** (`/u/:username`, now public): preview for everyone; full lists and the match block once
  you have a filled shade; socials only between connections. Enforced on the server.
- **Fist bumps** replace connection requests: optional note (≤ 140, filtered), 20 a day, 50 waiting,
  silent ignore, 30-day expiry, withdraw, mutual bumps connect, one bump per pair every 30 days, the
  first bump asks for a social. Guests can't send or receive; attempts on a guest are counted and the
  guest is nudged to save their dot with Google. "Fist my bump" moment on accept.
- **Notifications:** bell with unread count and a panel, live over socket.io; types per spec §10.
- **Email:** console transport in development, Resend in production; templates for bumps (and
  Interlinked and submissions, used later); one-click unsubscribe per type; Settings switches; 5 a day.
- **Map:** labels, pills and the area sheet ordered by match; previews show "{n}% match · reason".
- **Other:** Connections panel (incoming, sent, connected); 1:1 chat stays behind its flag (the API
  answers 404; pages redirect); migration 005.

## Phase 4 — People globe (2026-11-22)

- **People mode** on the shared map, in three zoom tiers: taste labels per area (cycling items
  distinctive to that area), the dot cloud with usernames, and close-up pills
  "{username} · {#1 item}". Your own dot is pink; founding dots have an amber ring.
- **Taps:** a taste label flies in and opens the area sheet (virtualised list); a dot or pill opens
  the preview (pronouns, locality, #1 per shade) with "View profile" or the "Fill any shade" gate.
  `?person=` and `?area=` are in the URL.
- **HUD:** "{n} dots lit in Delhi", next milestone, and Claim your dot (sign in → fill a shade → add
  an area). Empty state per shade.
- **Backend:** `GET /people/dots`, `/people/areas`, `/people/stats` (public, block-aware, cached,
  gzipped); dot position = fixed point inside the ~1 km cell from a hash of the user id; guests
  inactive > 14 days hidden; founding numbers 1–100 (migration 004). `/globe` unmounted.
- **Dev:** `npm run seed:load` creates 2,000 throwaway demo users (`-- --remove` deletes them); the
  demo seed gives 12 people founding badges.

## Phase 3 — Delhi noir and the map shell (2026-11-22)

- **Theme:** one dark palette family with four lightings by Delhi time (dawn, day, dusk, night);
  Auto / Day / Night override; cyan people, amber events, pink live; static grain (off with reduced
  motion and on low-end devices). Contrast tested to WCAG AA for every lighting.
- **Fonts:** Rajdhani, Inter, JetBrains Mono, self-hosted. Manrope and Google Fonts removed.
- **Shell:** one map instance for the whole app. Top bar with People | Events, shade chips
  (All · Music · Film · Books, Other "soon"), bell placeholder, account. Mode, shade and open event
  are in the URL.
- **Panels:** sign-in, onboarding, account, settings, saved, shade editor, profiles, connections and
  conversations open over the map (side panel on desktop, bottom sheet with snap points on phones).
  `/admin` stays a separate page.
- **People mode** shows a "coming soon" placeholder until Phase 4.
- **Map:** paints the lighting in place; places, city pins and single events drawn as map layers;
  at most 22 DOM event signs; markers update when the camera settles; animations pause while moving;
  no backdrop blur over the map.
- **Removed:** the v2 home and `/people` pages, the old top bar, main layout and shade switcher.

## Phase 2 — Shades v3 and catalogue (2026-11-22)

- **Shades:** Music (artists, albums, songs), Film (films, directors), Books (books, authors), Other
  "coming soon". Up to 5 ranked per list, at least 1 item per shade.
- **Catalogue:** MusicBrainz, TMDb and Open Library behind adapters; shared CatalogItems (songs merged
  across recordings); exact userCount; enrichment job; "Add as text" items.
- **Spotify dropped** (policy forbids profiling and AI ingestion); **embeddings off** by default.
- **Editor:** autocomplete with keyboard support, posters/covers where allowed, drag (mouse, touch,
  keyboard) and up/down reordering, "Interlinked." toast, data credits incl. the TMDB notice.
- **Onboarding:** new accounts continue to "Fill one shade" (skippable).
- **Backend:** migration 003 (drops v1 shade data), `canViewFullProfile`, /matching and /feed unmounted.
- **Dev data:** 146 real catalogue fixtures; seed of 60 demo people with 122 shades.

## Phase 1 — Accounts and profile (2026-11-22)

- **Sign-in:** Google (button + One Tap on the sign-in sheet) or guest. Email/password, register,
  login and change-password are gone. Development: "log in as demo user" picker and a Google mock.
- **Profile sheet:** username (live availability) → pronouns → avatar (24 placeholder SVGs) →
  location → 18+. The account is created only at the end. Skipping location warns that the dot
  won't be placed.
- **Location:** snapped to a ~1 km H3 cell on the device; only the cell id reaches the server.
  Locality named from the cell centre. Outside NCR is refused with "Shades is Delhi NCR only for now".
- **Guest → Google upgrade** keeps everything; if the Google account already has a dot, a confirm
  dialog offers to switch (the guest is deleted).
- **Settings:** username (once per 30 days), pronouns, avatar, location (change/remove), socials
  (Instagram, Letterboxd, Spotify, Goodreads, Discord, X, other; validated), delete account.
- **Backend:** new User model, migration 002 (`npm run migrate:local`), `lastActiveAt` tracking,
  daily guest cleanup (90 days), guest creation limit (10/IP/hour), `ApiError` codes.
- **Removed:** MapLibre and the location picker (-220 kB gzipped), S3 avatar upload, bcrypt, multer.
- The old v2 `/people` page now shows no people (by decision; replaced in Phases 3–4).

## Phase 0 — Hygiene and reset (2026-11-22)

- v2 work from October committed and tagged `v2-final` in all three repos; `v3` branches created.
- Old v1/v2 docs, roadmap, briefing files and phase prompts moved to `docs/archive/`.
- ESLint 9 + Prettier 3 and Vitest 3 added to backend and frontend (`npm run lint`, `npm test`,
  `npm run format`).
- Removed the unused `d3` package and globe-era scratch files.
- Parked features made unreachable from the UI (see `DECISIONS.md`).
- Feature flags (`GET /api/v1/config`, frontend `useFeatureFlags()`), all off.
- Root `CLAUDE.md` loads `docs/v3/AGENT_RULES.md` automatically.
