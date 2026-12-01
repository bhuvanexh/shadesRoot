// Phase 16: tidy the shipped areas file after build.py/export.cjs (idempotent; run from the repo root):
//   node tools/places/apply-fixes.cjs
// 1. adds the well-known localities in extra-areas.json that the Overture slice lacks;
// 2. gives areas that share a label a distinct one ("Dwarka, near Sector 21") so the dropdown never
//    shows the same name twice. Keys never change, so saved events and users keep their area.
const fs = require('fs');
const path = require('path');
const file = path.join(__dirname, '../../backend/src/seed/data/ncr-areas.json');
const raw = fs.readFileSync(file, 'utf8');
const data = JSON.parse(raw);
const norm = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
const slug = (s) => norm(s).replace(/ /g, '-');
const cityName = Object.fromEntries(data.cities.map((c) => [c.key, c.name]));
const km = (a, b) => Math.hypot((a.lat - b.lat) * 111, (a.lng - b.lng) * 98);

// 1. extra areas
const have = new Set(data.areas.map((a) => norm(a.name)));
for (const [name, city, lat, lng] of require('./extra-areas.json')) {
  if (have.has(norm(name))) continue;
  data.areas.push({ key: `${city}--${slug(name)}`, name, label: name, parentKey: null, city, lng, lat });
  have.add(norm(name));
}

// 2. distinct labels. Start from the plain name; where several share it, qualify with the city when
// they sit in different cities, else with the nearest area that has a one-of-a-kind name.
for (const a of data.areas) a.label = a.label.replace(/, near .+$/, '');
const byLabel = new Map();
for (const a of data.areas) byLabel.set(a.label, [...(byLabel.get(a.label) || []), a]);
const unique = data.areas.filter((a) => byLabel.get(a.label).length === 1);
for (const group of byLabel.values()) {
  if (group.length < 2) continue;
  for (const a of group) {
    const sameCity = group.filter((b) => b.city === a.city).length > 1;
    if (!sameCity) {
      a.label = `${a.name}, ${cityName[a.city]}`;
      continue;
    }
    const near = unique
      .filter((u) => u.city === a.city && !/^sector\b/i.test(u.name))
      .map((u) => ({ u, d: km(a, u) }))
      .sort((p, q) => p.d - q.d)[0];
    a.label = `${a.name}, near ${near ? near.u.name : cityName[a.city]}`;
  }
}
// Anything still colliding gets a number.
const seen = new Map();
for (const a of data.areas) {
  const n = (seen.get(a.label) || 0) + 1;
  seen.set(a.label, n);
  if (n > 1) a.label = `${a.label} (${n})`;
}
fs.writeFileSync(file, JSON.stringify(data) + (raw.endsWith('\n') ? '\n' : ''));
const labels = data.areas.map((a) => a.label);
console.log('areas', data.areas.length, 'distinct labels', new Set(labels).size);
