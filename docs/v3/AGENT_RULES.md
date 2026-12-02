# Shades — Standing rules for the coding agent

> Read this file and `docs/v3/SHADES_V3_SPEC.md` at the start of **every** phase.
> If your tool supports a project rules file (for example `AGENTS.md` or `CLAUDE.md` at the repo root),
> copy this file's content there so it loads automatically.

---

## 1. Source of truth

- `docs/v3/SHADES_V3_SPEC.md` is the product truth. `docs/archive/` is history only; never build from it.
- If the spec is unclear, contradicts itself, or conflicts with what the code can reasonably do,
  **stop and ask the owner.** Do not invent product decisions.
- Record every decision the owner makes in `docs/v3/DECISIONS.md` (date, decision, reason) and update
  the affected spec section in the same phase.
- Items marked **[default]** in the spec may be questioned. Raise concerns in your plan, not after
  building.

## 2. How every phase runs

1. **Read** the phase prompt, the spec sections it names, and the relevant code.
2. **Plan, then wait.** Post a plan and wait for the owner's approval before writing code. The plan lists:
   files and modules to touch; data model changes and migrations; new dependencies (gzipped size,
   licence, why); risks; open questions.
3. **Build** in small steps and commit after each logical step.
4. **Verify:** run the tests and smoke scripts, and do the phase's acceptance checks yourself where you
   can.
5. **Update docs:** spec status table (§21), `DECISIONS.md`, any spec sections that changed,
   `CHANGELOG.md`.
6. **Report** in the format in section 8. Do not start the next phase.

## 3. Git

- Three repos: root (docs), `backend/`, `frontend/`.
- Phase 0 creates a `v3` branch in each repo. Each later phase works on `v3-phase-N-<slug>` in every
  repo it touches, branched from `v3`, and is merged back into `v3` only after the owner approves the
  report. (Not `v3/phase-…`: git can't create `v3/…` while a branch named `v3` exists.)
- **Never push.** The owner pushes and manages remotes.
- Commit messages: `phase-N: <what changed>`.
- **Nothing is left uncommitted at the end of a phase.**
- No secrets in git. Every new environment variable goes into `.env.example` with a comment.

## 4. Scope

- Do only what the phase asks. Anything else you notice goes under "Noticed, not done" in the report.
- Follow existing patterns: routes → controller → service, Joi validation, Mongoose models, BullMQ
  jobs, TanStack Query for server data, Redux only for auth and UI preferences, Tailwind with CSS
  custom-property tokens. Do not add new frameworks or state libraries.
- Add a dependency only with a stated reason. Prefer small ones; lazy-load heavy ones.

## 5. Invariants (never break these)

- The privacy and safety rules in spec §18.
- The performance budgets in spec §17 for anything that touches the map.
- **One Mapbox map instance** for the app. Markers and labels are never rendered through React
  re-renders. Theme changes repaint layers in place and never rebuild the map style.
- Browsing the Events globe, event pages and shared profile previews never requires an account. The
  People globe needs an account (a guest account is enough; owner decision, Phase 23), enforced on the
  server as well as in the UI.
- **Nothing fake in production.** Demo data is development-only and guarded in code.
- All dates and times are computed in IST (`Asia/Kolkata`).
- Every free-text field a user can write passes the profanity filter.
- Reduced-motion settings are respected everywhere.
- Server-side checks enforce every permission rule. Hiding a button is never the only protection.

## 6. Testing

- A test runner is set up in Phase 0. Use it.
- **Backend:** unit tests for pure logic (matching, H3 snapping and jitter, permission rules,
  recurrence, duplicate detection, limits) and integration tests for new endpoints, with external
  providers mocked.
- Keep both smoke scripts working and extend them when you add a flow.
- **Frontend:** unit-test pure helpers. For UI, give the owner manual checks.
- Manual checks are exact numbered steps for **two viewports**: mobile 390×844 (Chrome device mode with
  4× CPU throttle) and desktop 1440×900.

## 7. External services

- Wrap each provider (Google auth, Spotify / Deezer / MusicBrainz, TMDb, Open Library, Gemini, email,
  geocoding) in a small adapter with a mock for tests and development.
- Check current API access and terms before relying on an endpoint, and report what you found.
- A missing API key must fail gracefully in development with a clear message, never crash the app.
- Respect each provider's attribution and rate-limit rules.

## 8. End-of-phase report format

1. **Summary** (3–5 lines)
2. **What changed**, by repo, with commit list
3. **Data and model changes**, migrations, and how to run them
4. **How to run locally**: new env vars, scripts, setup steps (for example Google OAuth client setup)
5. **How to verify**: automated (commands and results) and manual (numbered steps, both viewports)
6. **Performance numbers** for map phases: frame-rate observations, bundle sizes, payload sizes
7. **Decisions made and questions for the owner**
8. **Noticed, not done**
9. **Docs updated**
