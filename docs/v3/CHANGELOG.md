# Shades — Changelog

Newest first. One section per phase.

## Phase 0 — Hygiene and reset (2026-11-22)

- v2 work from October committed and tagged `v2-final` in all three repos; `v3` branches created.
- Old v1/v2 docs, roadmap, briefing files and phase prompts moved to `docs/archive/`.
- ESLint 9 + Prettier 3 and Vitest 3 added to backend and frontend (`npm run lint`, `npm test`,
  `npm run format`).
- Removed the unused `d3` package and globe-era scratch files.
- Parked features made unreachable from the UI (see `DECISIONS.md`).
- Feature flags (`GET /api/v1/config`, frontend `useFeatureFlags()`), all off.
- Root `CLAUDE.md` loads `docs/v3/AGENT_RULES.md` automatically.
