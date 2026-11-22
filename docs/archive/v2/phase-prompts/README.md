# Shades v2 pivot bundle

Run these in order. Give your local AI **one phase at a time**, and review its report before moving on.

1. **Phase 0.** Paste `prompts/phase-0-hygiene.md` into Claude Code. When it's done you'll be on the
   branch `pivot/ncr-events`.
2. **Place the new files** in the repo yourself:
   - `PRODUCT.md` → `docs/PRODUCT.md` (overwrite the old one)
   - `docs/prototype/ncr-map-prototype.html` → `docs/prototype/ncr-map-prototype.html`
   - Put your Mapbox token in `frontend/.env` as `VITE_MAPBOX_TOKEN=pk....` (never commit it)
3. **Phase 1.** Paste `prompts/phase-1-docs.md`. Docs only, no code.
4. **Phase 2.** Paste `prompts/phase-2-map.md`. This is the big one: new map, themes, public home page.

To view the prototype locally after this, open it once with `?token=pk....` at the end of the URL.

Phases 3–6 (events backend, admin panel and import, people layer, Instagram bot) will get their own
prompts once Phase 2 is merged.
