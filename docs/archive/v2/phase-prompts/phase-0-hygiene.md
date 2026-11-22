# Phase 0 — Git, secrets and repo hygiene

You are working in the Shades repository at `d:\desk\SHADES` on **Windows**. Use PowerShell-compatible
commands. The project has a `backend/` (Express + BullMQ, Node 20+, ESM) and a `frontend/`
(React 19 + Vite). It is **not** a git repository yet.

This phase makes the project safe to refactor. **Do not change any application behaviour** in this
phase, apart from the secret rotation described below.

## Tasks

1. **Initialise git**
   - `git init` at the repo root, default branch `main`.
   - Create a root `.gitignore` that covers at least:
     `node_modules/`, `**/dist/`, `**/.env`, `**/.env.local`, `*.log`, `.DS_Store`, `Thumbs.db`,
     `coverage/`, `.vite/`.
   - Make sure `backend/.env.example` and `frontend/.env.example` are **not** ignored.

2. **Remove committed build output**
   - `frontend/dist/` is stale build output. Delete the folder. It must not be committed.

3. **Rotate the JWT secret**
   - `backend/.env` currently has `JWT_SECRET=your_jwt_secret_here`. Generate a random 64-character
     hex secret (e.g. with Node: `node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"`)
     and set it in `backend/.env`. Do not print the secret in your final report.
   - In `backend/src/config/env.js` (or wherever env is validated), make startup **fail with a clear
     error** if `JWT_SECRET` is missing, shorter than 32 characters, or equals `your_jwt_secret_here`.
   - Keep `backend/.env.example` with a placeholder and a comment explaining how to generate one.

4. **Remove dead configuration**
   - Remove `GEOCODING_PROVIDER` and `GEOCODING_USER_AGENT` from `backend/.env` and
     `backend/.env.example`, and `VITE_NOMINATIM_URL` from the frontend env files, **after** confirming
     with a search that nothing reads them.
   - Delete `backend/src/utils/bbox.js` after confirming nothing imports it.
   - Fix stale paths in `.claude/settings.local.json` that point to
     `C:\Users\Bhuvanesh\OneDrive\Desktop\SHADES` so they point to `d:\desk\SHADES`.

5. **Add the new frontend env placeholder**
   - Add `VITE_MAPBOX_TOKEN=` to `frontend/.env.example` with a comment:
     "Public Mapbox token (pk.…). Restrict it by URL in the Mapbox dashboard."
   - Do **not** add a real token to any committed file.

6. **Fix or remove the broken lint script**
   - `npm run lint` in the frontend calls eslint but eslint isn't installed and has no config.
     Remove the `lint` script for now. (A proper lint setup comes later.)

7. **Verify nothing broke**
   - Backend: run `node scripts/smoke-auth.js`. It must still print ALL CHECKS PASSED.
   - Frontend: run `npm run build`. It must succeed.

8. **Commit**
   - First commit on `main`: `chore: initial commit of Shades v1 codebase` containing the tree after
     steps 1–2 only (so v1 is preserved as-is, minus build output and secrets).
   - Second commit: `chore: rotate JWT secret check, remove dead config, add Mapbox env placeholder`
     for steps 3–6.
   - Then create and switch to a branch: `git switch -c pivot/ncr-events`. All later phases happen here.

## Do not
- Do not modify application features, UI, routes, models or docs in this phase.
- Do not commit any `.env` file or any real key or token.
- Do not run `git push` (no remote is configured yet).

## Done when
- [ ] `git log --oneline` shows the two commits on `main`, and the current branch is `pivot/ncr-events`.
- [ ] `git status` is clean. `git ls-files` contains no `.env`, no `dist/`, no `node_modules/`.
- [ ] Backend refuses to start with the placeholder secret (verify by temporarily setting it, then restore).
- [ ] Smoke script passes and the frontend builds.

## Report back
A short list of what you changed, anything you found that didn't match this prompt, and the output of
`git log --oneline`.
