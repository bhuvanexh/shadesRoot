# Local demo

In `backend`, start MongoDB with `npm run db:up`, then run:

```sh
npm run seed:demo
npm run dev:local
```

In a second terminal, run `npm run dev` from `frontend`.

Sign in at http://localhost:5173/login:

- Email: `admin.demo@shades.dev`
- Password: `ShadesDemo!2026`

The **Admin** link on the globe opens event management and event type master data.
The seed adds 24 fictional events across Delhi, Noida and Gurugram, with 8
ongoing and 16 upcoming plans across 8 event types. It also adds 10 fictional
local profiles with 23 filled interest shades across the five people-shade
categories. Event descriptions, venues and profile location labels identify
them as demo data. Both free and paid events are included.

After signing in, open **People** on the event map. Switch between Music, Cinema,
Books, Hobbies and Current mood, then tap a light to preview a person or open
their filled profile. Nearby people can share a cluster; zoom in to separate them.
For a regular demo account with filled shades, use `demo.person.01@shades.dev`
with password `ShadesPeopleDemo!2026` (Sana).

The time theme and pinned dark mode are shared by the map, login, registration,
profiles, settings, saved events and admin pages. Guest visitors can choose
**Use my location** to see their marker and today's plans within 25 km. Location
stays in the page's memory and is not written to a profile. The locate button
reopens the prompt after dismissal; **Near me** switches back to all Delhi NCR.

Both globes show subtle moving road lights at dusk/night. These stop during
camera movement, while the tab is hidden, and when reduced motion is enabled.
Mapbox's required logo and credits remain visible at the bottom edge.

Run `npm run seed:demo` again whenever you want to refresh them for the current
IST day. It updates the same 24 events, preserves interest lists and saved event
references, and resets this demo account's password. It does not delete other
events or change existing event type settings. It adds or refreshes only its own
10 demo profiles and shade samples; other accounts and profiles are left alone.

The seed refuses production mode and remote MongoDB URLs. It uses
`MONGO_LOCAL_URI` (default `mongodb://127.0.0.1:27017/shades`) and deliberately
ignores `MONGO_URI`. No Redis or background worker is needed for this seed.

To check the running local API after seeding, run `node scripts/smoke-demo.js`
from `backend`. It checks demo visibility, authentication, admin edits, saved
events and interest lists, restoring the demo account's save/interest state.

The floating React Query debugger is opt-in with `VITE_QUERY_DEVTOOLS=true`
in the frontend environment so it does not cover the map controls during demos.
