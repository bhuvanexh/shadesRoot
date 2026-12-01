// Trim the built dataset (out/areas.json, out/places.json) into the files the backend seeds from:
// backend/src/seed/data/ncr-areas.json and ncr-places.json. Run after build.py:
//   node tools/places/export.cjs
// Labels are what people see: "Saket", "Sector 14, Dwarka", "Sector 18, Noida".
const fs = require('fs');
const path = require('path');

const here = __dirname;
const outDir = path.join(here, '..', '..', 'backend', 'src', 'seed', 'data');
const { cities, areas } = JSON.parse(fs.readFileSync(path.join(here, 'out', 'areas.json'), 'utf8'));
const places = JSON.parse(fs.readFileSync(path.join(here, 'out', 'places.json'), 'utf8'));

const cityName = Object.fromEntries(cities.map((c) => [c.id, c.name]));
const byId = new Map(areas.map((a) => [a.id, a]));
const r5 = (n) => Math.round(n * 1e5) / 1e5;
// Bare sector/phase/block names repeat across cities, so they carry their city (or parent).
const GENERIC = /^(sector|phase|block|pocket|khand)\b|^[a-z]{1,2}[- ]?\d/i;

const labelOf = (a) => {
  if (a.parentId) return `${a.name}, ${byId.get(a.parentId).name}`;
  return GENERIC.test(a.name) ? `${a.name}, ${cityName[a.city]}` : a.name;
};

const outAreas = areas.map((a) => ({
  key: a.id,
  name: a.name,
  label: labelOf(a),
  parentKey: a.parentId || null,
  city: a.city,
  lng: r5(a.lng),
  lat: r5(a.lat),
}));
// "PVR Priya , Vasant Vihar , Delhi" → "PVR Priya, Vasant Vihar"
const CITY_TAIL = /\s*[,\-|–]\s*(new delhi|delhi ncr|delhi|gurugram|gurgaon|noida|greater noida|ghaziabad|faridabad|india|ncr)\s*$/i;
const tidy = (name) => {
  let n = name.replace(/\s+,/g, ',').replace(/\s{2,}/g, ' ').trim();
  for (let i = 0; i < 3 && CITY_TAIL.test(n); i += 1) n = n.replace(CITY_TAIL, '').trim();
  return n.replace(/[,\-|–]\s*$/, '').trim() || name.trim();
};

const outPlaces = places.map((p) => ({
  datasetId: p.id,
  name: tidy(p.name).slice(0, 150),
  kind: p.kind,
  city: p.city,
  areaKey: p.areaId || null,
  area: (p.areaId ? labelOf(byId.get(p.areaId)) : cityName[p.city]).slice(0, 100),
  address: (p.address || '').slice(0, 300),
  lng: r5(p.lng),
  lat: r5(p.lat),
}));

fs.mkdirSync(outDir, { recursive: true });
const meta = {
  source: 'Overture Maps (places, divisions; 2026-11-18 release), Wikipedia station articles',
  attribution: '© OpenStreetMap contributors, Overture Maps Foundation',
  cities: cities.map((c) => ({ key: c.id, name: c.name })),
};
fs.writeFileSync(path.join(outDir, 'ncr-areas.json'), JSON.stringify({ ...meta, areas: outAreas }));
fs.writeFileSync(path.join(outDir, 'ncr-places.json'), JSON.stringify({ ...meta, places: outPlaces }));
console.log(`areas ${outAreas.length}, places ${outPlaces.length} → ${outDir}`);
