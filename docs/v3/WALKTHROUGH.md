# Shades v3 — End-to-end walkthrough

The Phase 9 acceptance journey: **first visit → intro → globe → claim a dot → open a profile → match →
fist bump → accepted → share card → Interlinked test → event card.** Run it at both viewports:

- **Mobile:** Chrome DevTools device mode, 390 × 844, CPU 4× slowdown, network "Fast 4G".
- **Desktop:** a 1440 × 900 window, no throttling.

## Setup (local)

1. Local database and API with the development mocks (no external calls):
   `MONGO_URI=mongodb://localhost:27017/shades GOOGLE_AUTH_MOCK=true GEOCODING_PROVIDER=mock CATALOG_PROVIDER_MOCK=true npm start`
   in `backend/`, after `npm run seed:demo`. Never point `MONGO_URI` at Atlas for this.
2. Frontend: `VITE_GOOGLE_AUTH_MOCK=true npm run dev` in `frontend/`.
3. A second person to match with (stands in for a real second user), from `backend/`:
   - sign up `walk_b` through the app in a second browser profile with mock Google,
     area Saket, and put **Prateek Kuhad** in their Music shade;
   - add an Instagram handle in their Settings.
4. Use a fresh browser profile (or clear site data) for the walkthrough itself, and allow location
   (Saket, Delhi in DevTools → Sensors).

## Steps

1. **First visit.** Open `http://localhost:5173/`. The intro covers the globe: rain over the neon still,
   "you look lost CUH" (CUH in neon capitals), then a glitch into
   **SHADES can fix that.** and the tagline (about 4 seconds in all); "Skip intro" sits bottom right.
2. **Intro.** "Pick your shade" appears. "Show me Delhi" stays disabled until you pick; Other is
   greyed out ("soon"). Pick **Music** ("Music, interlinked!" toast), then **Show me Delhi**.
3. **Globe.** The overlay fades, the camera flies from the globe into Delhi, and the **Music** chip
   is selected. The people HUD at the bottom says how many dots are lit.
4. **Claim a dot.** Tap **Claim your dot** → mock Google (any email) → choose a username → pronouns →
   an avatar → **Use my location** ("within about 1 km") → confirm 18+ → **Create my dot**. Then
   choose **Music**, add **Prateek Kuhad**, **Save shade**. Back on the map, the HUD no longer asks
   you to claim your dot.
5. **Open a profile.** Tap `walk_b`'s dot (or open `/?person=<their id>`). The preview shows their
   top item and the match line; tap **View profile**.
6. **Match.** The profile shows **100% match** and "You both put Prateek Kuhad in your top 5."
7. **Fist bump.** Tap **✊ Fist bump**. If you have no socials yet, add an Instagram handle first;
   then **Send fist bump**. The button changes to "Bump sent · waiting".
8. **Accepted.** As `walk_b` (second browser), open Connections and tap **🤛 Fist my bump**. In the
   first browser a toast appears at once ("… fisted your bump. You're connected."), the button
   becomes **✊ Connected**, and `walk_b`'s Instagram is now visible.
9. **Share card.** Open your account (**/me**) → **Share my card** → pick a card → **Share** (phones:
   the share sheet) or **Download card** (desktop). A 1080 × 1920 PNG is shared or saved.
10. **Interlinked test.** On /me tap **Take the Interlinked test with me**; the link is shared or
    copied. Open it as `walk_b` → **See how interlinked we are** → the result card shows a
    percentage and a verdict. You get a "took your Interlinked test" notification.
11. **Event card.** Switch to **Events**, tap an event sign on the map. The event card opens with
    when and where, the type and price, I'm in / Save / Share / Take me there.

## What to watch on both viewports

- No layout overflow; panels are bottom sheets on mobile and a side panel on desktop.
- The camera stays smooth while flying and panning; toasts and panels never block the intro.
- With "Emulate prefers-reduced-motion: reduce", step 1 is a plain fade and step 3 jumps instead
  of flying.
- DevTools console: no errors. With no analytics configured, development logs each analytics event
  as `[analytics] …` (intro_completed, shade_picked, account_created, shade_filled, dot_claimed,
  profile_opened, fist_bump_sent, card_shared, test_created, event_opened).

## Automated run (Phase 9)

The same journey was driven through the UI by a Playwright script at 390 × 844 with 4× CPU
throttling and at 1440 × 900: **13 of 13 checks passed on each viewport** (2026-11-24). Step 8's
acceptance by the second person was done through the API, and headless Chrome used the download
and copy fallbacks because it has no share sheet.
