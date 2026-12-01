"""Build the Delhi NCR areas + places dataset (draft, for review).

Inputs (same folder): ncr.parquet (Overture places, NCR box), divisions.parquet (Overture division
points with parents), division_areas.parquet (Overture boundary polygons), wp_stations.json
(Wikipedia station articles with coordinates).
Outputs: out/areas.json, out/places.json, out/areas.csv, out/places.csv, and a printed summary.
"""
import csv, json, math, os, re, sys, unicodedata
from collections import Counter, defaultdict

import duckdb
from shapely import wkt as shp_wkt
from shapely.geometry import Point, Polygon
from shapely.prepared import prep

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
con = duckdb.connect()

# ── Geometry helpers ─────────────────────────────────────────────────────────────────────────────
NCR_RING = [(76.84, 28.88), (77.05, 28.93), (77.22, 28.89), (77.4, 28.82), (77.52, 28.72), (77.56, 28.58),
            (77.49, 28.42), (77.36, 28.33), (77.2, 28.3), (77.02, 28.33), (76.9, 28.4), (76.82, 28.52),
            (76.8, 28.7), (76.84, 28.88)]
NCR = prep(Polygon(NCR_RING))


def km(a_lat, a_lng, b_lat, b_lng):
    r = 6371.0
    p1, p2 = math.radians(a_lat), math.radians(b_lat)
    dp, dl = p2 - p1, math.radians(b_lng - a_lng)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def poly(subtype, name):
    row = con.execute(f"select wkt from '{HERE}/division_areas.parquet' where subtype=? and name=? "
                      "order by length(wkt) desc limit 1", [subtype, name]).fetchone()
    if not row:
        sys.exit(f'missing boundary: {subtype} {name}')
    return prep(shp_wkt.loads(row[0]))


CITY_SHAPES = [  # checked in order
    ('delhi', 'Delhi', poly('region', 'Delhi')),
    ('noida', 'Noida', poly('locality', 'Noida')),
    ('greater-noida', 'Greater Noida', poly('county', 'Gautam Buddha Nagar')),
    ('gurugram', 'Gurugram', poly('county', 'Gurugram')),
    ('faridabad', 'Faridabad', poly('county', 'Faridabad')),
    ('ghaziabad', 'Ghaziabad', poly('county', 'Ghaziabad')),
]
CITY_NAME = {cid: name for cid, name, _ in CITY_SHAPES}


def city_of(lat, lng):
    pt = Point(lng, lat)
    if not NCR.contains(pt):
        return None
    for cid, _, shape in CITY_SHAPES:
        if shape.contains(pt):
            return cid
    return None


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'[^a-z0-9 ]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def slug(s):
    return norm(s).replace(' ', '-')[:60] or 'x'


# ── Areas ────────────────────────────────────────────────────────────────────────────────────────
JUNK_AREA = re.compile(r'^(?:[a-z]{1,2}[- ]?\d*\s+block|block\s+\S+|phase\s+[ivx\d]+|[a-z]\d*|pocket\s+\S+|'
                       r'institutional area|industrial area|extension|extn|camp|jj camp)$')
P = f"'{HERE}/ncr.parquet'"
con.execute(f"""create temp table nm as select lat, lng, confidence,
    trim(regexp_replace(regexp_replace(lower(coalesce(names.primary,'')), '[^a-z0-9 ]', ' ', 'g'), ' +', ' ', 'g')) n,
    trim(regexp_replace(regexp_replace(lower(coalesce(addresses[1].freeform,'')), '[^a-z0-9 ]', ' ', 'g'), ' +', ' ', 'g')) a
  from {P}""")


def q(sql, params=()):
    return con.execute(sql, params).fetchall()


divs = con.execute(f"""select d.id, d.subtype, d.class, d.name, d.lat, d.lng, d.parent_division_id,
                         p.subtype, p.class, p.name
                    from '{HERE}/divisions.parquet' d left join '{HERE}/divisions.parquet' p on d.parent_division_id = p.id
                    where d.subtype in ('macrohood','neighborhood','locality')""").fetchall()
by_id, areas = {}, []
RANK = {'macrohood': 0, 'locality': 1, 'neighborhood': 2}
for (did, sub, cls, name, lat, lng, pid, psub, pcls, pname) in divs:
    if not name or cls in ('city', 'hamlet') or lat is None:
        continue
    if sub == 'locality' and cls == 'town':
        continue  # Loni, Dadri, Ballabgarh…: city-level, too coarse for an area
    if JUNK_AREA.match(norm(name)):
        continue
    city = city_of(lat, lng)
    if not city:
        continue
    parent_is_area = psub in ('macrohood', 'locality') and pcls not in ('city', 'town') and sub == 'neighborhood'
    areas.append(dict(src=did, name=name.strip(), kind=sub, lat=lat, lng=lng, city=city,
                      parent_src=pid if parent_is_area else None, parent_name=pname if parent_is_area else None))

EXTRA_AREAS = ['Indirapuram', 'Vaishali', 'Vasundhara', 'Kaushambi', 'Raj Nagar Extension', 'Crossings Republik',
               'Raj Nagar', 'Kavi Nagar', 'Mohan Nagar', 'Sahibabad', 'Govindpuram', 'Shipra Suncity', 'Nyay Khand',
               'Shakti Khand', 'Ahinsa Khand', 'Niti Khand', 'Gyan Khand', 'Abhay Khand', 'Vijay Nagar',
               'Alpha 1', 'Alpha 2', 'Beta 1', 'Beta 2', 'Gamma 1', 'Gamma 2', 'Delta 1', 'Delta 2', 'Omicron',
               'Knowledge Park 1', 'Knowledge Park 2', 'Knowledge Park 3', 'Knowledge Park 5', 'Pari Chowk', 'Techzone',
               'Gaur City', 'Greater Noida West', 'Noida Extension', 'Film City', 'NIT Faridabad', 'Old Faridabad',
               'Greenfield Colony', 'Surajkund', 'Neharpar', 'Sainik Colony', 'DLF Phase 1', 'DLF Phase 2', 'DLF Phase 3',
               'DLF Phase 4', 'DLF Phase 5', 'Sushant Lok', 'South City 1', 'South City 2', 'Nirvana Country',
               'Golf Course Extension Road', 'Sohna Road', 'Udyog Vihar', 'Cyber City', 'Palam Vihar', 'New Palam Vihar',
               'IMT Manesar', 'Aerocity']
SECTOR = re.compile(r'\bsector (\d{1,3}[a-z]?)\b')


def centroid(pts, need=6):
    lats, lngs = sorted(x[0] for x in pts), sorted(x[1] for x in pts)
    mlat, mlng = lats[len(lats) // 2], lngs[len(lngs) // 2]
    near = [x for x in pts if km(x[0], x[1], mlat, mlng) < 2.0]
    if len(near) < need:
        return None
    return sorted(x[0] for x in near)[len(near) // 2], sorted(x[1] for x in near)[len(near) // 2], len(near)


buckets = defaultdict(list)
for (n, a, lat, lng) in q("select n, a, lat, lng from nm where confidence >= 0.7"):
    text = f'{n} {a}'
    if 'sector' not in text and not any(w in text for w in ('khand', 'alpha', 'beta', 'gamma', 'delta', 'knowledge', 'dlf',
                                                            'indirapuram', 'vaishali', 'vasundhara', 'kaushambi', 'raj nagar',
                                                            'crossings', 'nagar', 'city', 'colony', 'park', 'phase', 'road',
                                                            'vihar', 'faridabad', 'manesar', 'omicron', 'chowk', 'techzone',
                                                            'aerocity', 'surajkund', 'neharpar', 'sushant', 'nirvana',
                                                            'extension', 'suncity', 'govindpuram', 'sahibabad', 'udyog')):
        continue
    city = city_of(lat, lng)
    if not city:
        continue
    for m in SECTOR.finditer(text):
        sec = m.group(1).upper()
        if city in ('noida', 'greater-noida', 'gurugram', 'faridabad'):
            buckets[(city, f'Sector {sec}', None)].append((lat, lng))
        elif city == 'delhi' and ('dwarka' in text or 'rohini' in text):
            buckets[(city, f'Sector {sec}', 'Dwarka' if 'dwarka' in text else 'Rohini')].append((lat, lng))
    for name in EXTRA_AREAS:
        if norm(name) in text:
            buckets[(city, name, None)].append((lat, lng))
added = 0
for (city, name, parent_name), pts in buckets.items():
    c = centroid(pts)
    if not c or city_of(c[0], c[1]) != city:
        continue
    added += 1
    areas.append(dict(src=f'mentions:{city}:{name}:{parent_name}', name=name, kind='neighborhood' if parent_name else 'locality',
                      lat=c[0], lng=c[1], city=city, parent_src=None, parent_name=parent_name, mentions=c[2]))
print('areas from mentions', added)

# Merge duplicates: same normalised name in the same city within 2 km (keep the coarser level).
areas.sort(key=lambda a: RANK[a['kind']])
kept, alias_of = [], {}
grid = defaultdict(list)
for a in areas:
    key = (a['city'], norm(a['name']))
    dup = next((k for k in grid[key] if km(k['lat'], k['lng'], a['lat'], a['lng']) < 2.0), None)
    if dup:
        alias_of[a['src']] = dup['src']
        continue
    grid[key].append(a)
    kept.append(a)
src_of = {a['src']: a for a in kept}
for a in kept:
    p = a['parent_src'] and src_of.get(alias_of.get(a['parent_src'], a['parent_src']))
    if not p and a.get('parent_name') and str(a['src']).startswith('mentions:'):
        p = next((b for b in kept if b['city'] == a['city'] and norm(b['name']) == norm(a['parent_name']) and b is not a), None)
    if p and p is not a and p['city'] == a['city'] and not p.get('parent') and km(p['lat'], p['lng'], a['lat'], a['lng']) < 8:
        a['parent'] = p
    else:
        a['parent'] = None
# A parent must itself be top level (city > area > sub-area); flatten deeper chains.
for a in kept:
    if a['parent'] and a['parent']['parent']:
        a['parent'] = a['parent']['parent']

# Fame: how many listings within ~4 km name the area in their name or address. People use these names;
# areas almost nobody names ("H-4 Jhuggi", "1000 Trees") are dropped unless they hold sub-areas.
for a in kept:
    nm_ = norm(a['name'])
    if len(nm_) < 3:
        a['fame'] = 0
        continue
    d = 0.036
    a['fame'] = q("""select count(*) from nm where lat between ? and ? and lng between ? and ?
                     and (' ' || n || ' ' like ? or ' ' || a || ' ' like ?)""",
                  (a['lat'] - d, a['lat'] + d, a['lng'] - d, a['lng'] + d, f'% {nm_} %', f'% {nm_} %'))[0][0]
has_child = {id(a['parent']) for a in kept if a['parent']}
before = len(kept)
kept = [a for a in kept if a['fame'] >= 4 or id(a) in has_child]
alive = {id(a) for a in kept}
for a in kept:
    if a['parent'] and id(a['parent']) not in alive:
        a['parent'] = None
# A sub-area named like its parent (Subash Nagar > Subhash Nagar) is the same place: fold it in.
def close(x, y):
    x, y = norm(x).replace('h', ''), norm(y).replace('h', '')
    return x == y or x in y or y in x


folded = {id(a) for a in kept if a['parent'] and close(a['name'], a['parent']['name'])}
kept = [a for a in kept if id(a) not in folded]
print('areas kept by fame', len(kept), 'of', before, 'folded', len(folded))
used = Counter()
for a in kept:
    base = f"{a['city']}--{slug((a['name'] + ' ' + a['parent']['name']) if a['parent'] else a['name'])}"
    used[base] += 1
    a['id'] = base if used[base] == 1 else f'{base}-{used[base]}'

# ── Places ───────────────────────────────────────────────────────────────────────────────────────
STORE_IN_MALL = re.compile(r'\s[|@]\s|\s-\s|,|\bstore\b|\bshowroom\b|\boutlet\b|\bsalon\b|\bpvt\b|\bltd\b|\bopticals?\b')


def rows(cats, min_conf, extra=''):
    marks = ','.join('?' * len(cats))
    return q(f"""select id, names.primary, coalesce(basic_category, taxonomy.primary), confidence, lat, lng,
                    len(coalesce(socials, [])) + len(coalesce(websites, [])),
                    addresses[1].freeform
                 from {P}
                 where (basic_category in ({marks}) or taxonomy.primary in ({marks}))
                   and confidence >= ? and names.primary is not null {extra}""", (*cats, *cats, min_conf))


def mention_count(name):
    """How many other listings name this place ("Domino's | Pacific Mall"): a fame signal."""
    core = re.sub(r'\b(mall|the|new delhi|delhi|gurugram|gurgaon|noida)\b', ' ', norm(name)).strip()
    if len(core) < 5:
        return 0
    return q("select count(*) from nm where n like ?", (f'%{core}%',))[0][0]


places = []


def add(kind, name, lat, lng, conf=1.0, score=0.0, address=None, source='overture', ref=None):
    city = city_of(lat, lng)
    if not city:
        return
    places.append(dict(kind=kind, name=re.sub(r'\s+', ' ', name).strip(), lat=lat, lng=lng, city=city,
                       conf=round(conf, 2), score=score, address=address, source=source, ref=ref))


# Stations: Wikipedia articles (authoritative list), names tidied.
for s in json.load(open(os.path.join(HERE, 'wp_stations.json'), encoding='utf-8')):
    t = re.sub(r'\s*\(.*?\)\s*', ' ', s['title']).strip()
    is_metro = 'metro station' in t.lower() or 'Metro' in s['cat'] or 'Rapid' in s['cat']
    base = re.sub(r'\s+(metro station|railway station|station|junction railway station|junction)$', '', t, flags=re.I)
    add('metro' if is_metro else 'railway', f"{base} {'metro' if is_metro else 'railway station'}".strip(),
        s['lat'], s['lng'], 1.0, 10.0, source='wikipedia', ref=s['title'])
have = {norm(re.sub(r' (metro|railway station)$', '', p['name'])) for p in places}
for (pid, name, cat, conf, lat, lng, sig, addr) in rows(['train_station', 'metro_station'], 0.8,
                                                         "and names.primary ilike '%metro station%' and names.primary not ilike '%gate%' and names.primary not ilike '%depot%'"):
    base = re.sub(r'\s*metro station.*$', '', name, flags=re.I).strip(' ,-')
    if base and norm(base) not in have:
        have.add(norm(base))
        add('metro', f'{base} metro', lat, lng, conf, 5.0, addr, ref=pid)

# Category-driven kinds: (kind, overture categories, min confidence, name filter, cap per city or total)
SPEC = [
    ('mall', ['shopping_mall'], 0.7),
    ('cinema', ['movie_theater'], 0.75),
    ('theatre', ['theatre_venue', 'performing_arts_venue', 'auditorium', 'cultural_center', 'event_venue'], 0.8),
    ('music', ['music_venue', 'comedy_club', 'dance_club', 'jazz_and_blues'], 0.8),
    ('bar', ['bar', 'pub', 'lounge', 'brewery', 'cocktail_bar'], 0.9),
    ('museum', ['museum'], 0.75),
    ('gallery', ['art_gallery'], 0.85),
    ('stadium', ['stadium_arena'], 0.85),
    ('fun', ['amusement_park', 'water_park', 'zoo', 'bowling_alley', 'arcade', 'escape_room'], 0.8),
    ('park', ['park', 'garden', 'botanical_garden'], 0.8),
    ('landmark', ['monument', 'historic_site', 'landmark_and_historical_building'], 0.85),
]
# Name rules per kind: must match KEEP (when given) and must not match DROP.
KEEP = {
    'cinema': r'pvr|inox|cinepolis|cin[eé]ma|multiplex|miraj|wave|carnival|delite|liberty|movie|m2k|satyam|regal|sheila|'
              r'moviemax|big cinemas|filmcity|imax|4dx|theatre',
    'theatre': r'auditorium|theat|rangmanch|kala|natak|centre|center|bhavan|bhawan|amphitheat|stage|playhouse|arts?\b|'
               r'akademi|academy of|habitat|kingdom|epicentre|hall\b|sabhagar|mandapam',
    'music': r'jazz|club|live|music|social|comedy|laugh|lounge|bar\b|pub\b|brew|house|room|depot|piano|kitty|cafe|'
             r'kitchen|terrace|soho|summer|hard rock|blues|lodge',
    'landmark': r'tomb|fort|gate\b|minar|masjid|mosque|temple|mandir|gurudwara|gurdwara|church|cathedral|baoli|dargah|'
                r'memorial|ghat|palace|haveli|mahal|qila|darwaza|mantar|maqbara|stupa|monument|pillar|bagh\b|sarai',
    'park': r'park|garden|bagh|nursery|forest|biodiversity|lake|ridge|\bvan\b|valley|sanctuary',
    'stadium': r'stadium|arena|sports complex|sports centre|velodrome',
}
DROP = {
    'cinema': r'photo|studio|maternity|wedding|production|films? pvt',
    'theatre': r'photo|studio|oyo|collection o|gardens?\b|banquet|lawn|farm|motel|resort|mahavidyalay|school|classes|'
               r'tuition|dj\b|tent|caterer|decor|event management|events\b',
    'music': r'banquet|lawn|farm|kendra|mahavidyalay|school|classes|academy|party hall|wedding|studio|dj\b|marriage|'
             r'motel|resort|tent|caterer|sangeet|dance class|gurukul|institute',
    'landmark': r'gate ?(no|\d)|apartment|society|county|heights|residency|enclave|homes|towers?|villas?|floors|estate|greens|'
                r'royal park|pristine|blossom|atrium|cghs|appartment|builders?|developer|plot',
    'park': r'national park|nainital|corbett|tour|banquet|corporate|tech ?park|it park|business|industrial|apartment|society|residency|homes|tower|logistics|'
            r'warehouse|amusement|water park|trampoline|parking|floors|villas?',
    'stadium': r'nets|academy|coaching|box cricket|turf|futsal|club\b|school|college|gym',
    'fun': r'farm|camp\b|wildlife|resort|motel|party',
    'bar': r'banquet|wine shop|liquor|theka|beer shop|lawn',
}
CAP_MIN_MENTIONS = {'stadium': 2, 'park': 1}
BAD_NAME = re.compile(r'\b(oyo|hotel|tour|travels?|agency|pvt|ltd|services?|solutions?|consultants?|academy|'
                      r'classes|institute|school|realty|property|properties|dealer|repair|ticket|booking)\b', re.I)
for kind, cats, min_conf in SPEC:
    for (pid, name, cat, conf, lat, lng, sig, addr) in rows(cats, min_conf):
        if BAD_NAME.search(name):
            continue
        if kind in ('mall', 'cinema', 'theatre', 'music', 'park', 'landmark', 'stadium') and STORE_IN_MALL.search(name) \
                and kind != 'cinema':
            continue
        if kind == 'gallery' and not re.search(r'galler|art|museum|studio', name, re.I):
            continue
        if kind == 'mall' and not re.search(r'mall|plaza|walk|galleria|square|promenade|hub|centre|center|arcade|complex|market|place|one\b', name, re.I):
            continue
        if kind in KEEP and not re.search(KEEP[kind], name, re.I):
            continue
        if kind in DROP and re.search(DROP[kind], name, re.I):
            continue
        if len(norm(name)) < 4:
            continue
        add(kind, name, lat, lng, conf, conf + 0.15 * min(sig, 4), addr, ref=pid)

# Must-haves: famous places Overture files under odd categories or low confidence. Matched by name anywhere in
# NCR; the best listing is the closest-to-exact name with the highest confidence. Owner-editable list.
FAMOUS = [
    ('venue', 'Bharat Mandapam'), ('venue', 'India Habitat Centre'), ('venue', 'India International Centre'),
    ('venue', 'Pragati Maidan'), ('venue', 'NSIC Exhibition Ground'), ('venue', 'Jawaharlal Nehru Stadium'),
    ('venue', 'Epicentre'), ('venue', 'Kingdom of Dreams'), ('venue', 'Airia Mall'),
    ('theatre', 'Akshara Theatre'), ('theatre', 'Triveni Kala Sangam'), ('theatre', 'Mavalankar Auditorium'),
    ('theatre', 'FICCI Auditorium'), ('theatre', 'Stein Auditorium'), ('theatre', 'LTG Auditorium'),
    ('theatre', 'Sri Sathya Sai International Centre'), ('theatre', 'Siri Fort Auditorium'), ('theatre', 'Kamani Auditorium'),
    ('theatre', 'Shri Ram Centre'), ('theatre', 'Little Theatre Group'), ('theatre', 'Alliance Francaise'),
    ('theatre', 'Max Mueller Bhavan'), ('theatre', 'Instituto Cervantes'), ('theatre', 'Oddbird Theatre'),
    ('theatre', 'Nehru Planetarium'), ('gallery', 'Lalit Kala Akademi'), ('gallery', 'National Gallery of Modern Art'),
    ('gallery', 'Bikaner House'), ('gallery', 'Museo Camera'),
    ('music', 'Summer House Cafe'), ('music', 'Hard Rock Cafe'), ('music', 'Piano Man'), ('music', 'Depot48'),
    ('music', 'Kitty Su'), ('music', 'Auro Kitchen'), ('music', 'Social Hauz Khas'), ('music', 'Social Cyber Hub'),
    ('music', 'Imperfecto'), ('music', 'Raasta'), ('music', 'Hauz Khas Social'), ('music', 'Canvas Laugh Club'),
    ('music', 'The Laugh Store'), ('music', 'Habitat Comedy'), ('music', 'Antisocial'), ('music', 'PCO'),
    ('music', 'Toy Room'), ('music', 'Lord of the Drinks'),
    ('stadium', 'Talkatora Stadium'), ('stadium', 'Indira Gandhi Arena'), ('stadium', 'Arun Jaitley Stadium'),
    ('stadium', 'Major Dhyan Chand National Stadium'), ('stadium', 'Thyagaraj Stadium'), ('stadium', 'Siri Fort Sports Complex'),
    ('stadium', 'Shaheed Vijay Singh Pathik'), ('stadium', 'Tau Devi Lal Stadium'), ('stadium', 'Chhatrasal Stadium'),
    ('stadium', 'Karni Singh Shooting Range'), ('stadium', 'Yamuna Sports Complex'),
    ('park', 'Lodhi Garden'), ('park', 'Garden of Five Senses'), ('park', 'Sunder Nursery'), ('park', 'Nehru Park'),
    ('park', 'Deer Park'), ('park', 'Sanjay Van'), ('park', 'Mehrauli Archaeological Park'), ('park', 'Aravalli Biodiversity Park'),
    ('park', 'Leisure Valley Park'), ('park', 'Okhla Bird Sanctuary'), ('park', 'Buddha Jayanti Park'), ('park', 'Central Park'),
    ('park', 'Millennium Park'), ('park', 'Baansera'), ('park', 'Waste to Wonder Park'), ('park', 'Bharat Darshan Park'),
    ('park', 'Japanese Park'), ('park', 'Swarn Jayanti Park'), ('park', 'Noida Stadium'),
    ('landmark', "Humayun's Tomb"), ('landmark', 'Red Fort'), ('landmark', 'Purana Qila'), ('landmark', 'Safdarjung Tomb'),
    ('landmark', 'Jantar Mantar'), ('landmark', 'Agrasen ki Baoli'), ('landmark', 'Hauz Khas Fort'), ('landmark', 'Raj Ghat'),
    ('landmark', 'Gurudwara Bangla Sahib'), ('landmark', 'ISKCON Temple'), ('landmark', 'Akshardham Temple'),
    ('landmark', 'Lotus Temple'), ('landmark', 'Jama Masjid'), ('landmark', 'Qutub Minar'), ('landmark', 'India Gate'),
    ('landmark', 'Rashtrapati Bhavan'), ('landmark', 'Nizamuddin Dargah'), ('landmark', 'Tughlaqabad Fort'),
    ('landmark', 'Feroz Shah Kotla'), ('landmark', 'Chandni Chowk'), ('landmark', 'National War Memorial'),
    ('museum', 'National Museum'), ('museum', 'National Rail Museum'), ('museum', 'Kiran Nadar Museum'),
    ('museum', 'Pradhanmantri Sangrahalaya'), ('museum', 'National Science Centre'), ('museum', 'Sanskriti Museum'),
    ('museum', 'Museum of Illusions'), ('museum', 'Heritage Transport Museum'),
    ('campus', 'Jawaharlal Nehru University'), ('campus', 'IIT Delhi'), ('campus', 'Jamia Millia Islamia'),
    ('campus', 'Delhi University North Campus'), ('campus', 'Ashoka University'), ('campus', 'Shiv Nadar University'),
    ('campus', 'Ambedkar University'), ('campus', 'Indraprastha Institute of Information Technology'),
    ('hub', 'Majnu ka Tilla'), ('hub', 'Dilli Haat'), ('hub', 'Hauz Khas Village'), ('hub', 'Khan Market'),
    ('mall', 'DLF Avenue'), ('mall', 'Ambience Mall Vasant Kunj'), ('mall', 'DLF Emporio'), ('mall', 'Pacific Mall Tagore Garden'),
    ('mall', 'MGF Metropolitan'), ('mall', 'Sahara Mall'), ('mall', 'Elan Epic'), ('mall', 'M3M IFC'),
    ('mall', 'Gaur Central Mall'), ('mall', 'Shipra Mall'), ('mall', 'Crown Interiorz Mall'), ('mall', 'Logix City Centre'),
    ('mall', 'Spectrum Metro'), ('mall', 'Unity One'), ('mall', 'Vegas Mall'), ('mall', 'Pacific Mall Jasola'),
]
famous_missing = []
for kind, wanted in FAMOUS:
    core = norm(wanted)
    hits = q("""select n, lat, lng, confidence from nm
                where (n = ? or n like ? or n like ?) and confidence >= 0.4""", (core, f'{core} %', f'%{core}%'))
    hits = [h for h in hits if not re.search(r'\b(oyo|hotel|near|opp|opposite|behind|metro station|parking|gate no)\b', h[0])]
    if not hits:
        famous_missing.append(wanted)
        continue
    # Trust where most same-name listings agree (one mislocated copy must not win), then the closest name.
    mlat = sorted(h[1] for h in hits)[len(hits) // 2]
    mlng = sorted(h[2] for h in hits)[len(hits) // 2]
    agree = [h for h in hits if km(h[1], h[2], mlat, mlng) < 1.5]
    hits = agree if len(agree) >= max(2, len(hits) // 3) else hits
    hits.sort(key=lambda h: (h[0] != core, not h[0].startswith(core), -h[3]))
    n, lat, lng, conf = hits[0]
    add(kind, wanted, lat, lng, max(conf, 0.9), 20.0, source='overture-famous', ref=n)
print('famous not found:', famous_missing)

# Hubs and markets people name places by: coordinates = median of the listings that mention them.
HUBS = ['Khan Market', 'Connaught Place', 'Hauz Khas Village', 'Cyber Hub', 'Select Citywalk', 'Dilli Haat INA',
        'Sarojini Nagar Market', 'Chandni Chowk', 'Majnu Ka Tilla', 'Shahpur Jat', 'Mehrauli', 'Paharganj', 'Karol Bagh',
        'Nehru Place', 'Galleria Market', 'Golf Course Road', 'Champa Gali', 'Meharchand Market', 'Lodhi Colony',
        'Aerocity', 'Worldmark', 'Bharat Mandapam', 'Pragati Maidan', 'Mandi House', 'India Gate', 'Jama Masjid',
        'Red Fort', 'Humayun Tomb', 'Qutub Minar', 'Lotus Temple', 'Akshardham', 'Sunder Nursery', 'Jantar Mantar',
        'Lajpat Nagar', 'Janpath', 'Defence Colony', 'Rajouri Garden', 'Sadar Bazaar', 'Gaffar Market', 'Palika Bazaar',
        'Shankar Market', 'Amar Colony', 'Kotla Mubarakpur', 'Udyog Vihar', 'Sohna Road', 'Ambience Mall', 'Gaur City',
        'Gaur Central Mall', 'Brahmaputra Market', 'Atta Market', 'Surajkund']
for hub in HUBS:
    core = norm(hub).replace('humayun tomb', 'humayun s tomb')
    pts = q("select lat, lng from nm where n like ? and confidence >= 0.6", (f'%{core}%',))
    if len(pts) < 3:
        print('hub not found:', hub)
        continue
    lats, lngs = sorted(p[0] for p in pts), sorted(p[1] for p in pts)
    mlat, mlng = lats[len(lats) // 2], lngs[len(lngs) // 2]
    near = [p for p in pts if km(p[0], p[1], mlat, mlng) < 1.5]
    if len(near) < 3:
        print('hub too scattered:', hub, len(pts))
        continue
    mlat = sorted(p[0] for p in near)[len(near) // 2]
    mlng = sorted(p[1] for p in near)[len(near) // 2]
    add('hub', hub, mlat, mlng, 1.0, 9.0 + min(len(near), 400) / 100, source='mentions', ref=f'{len(near)} listings')

# De-duplicate: same normalised name (ignoring city words) within 500 m, or same kind within 80 m and similar name.
def dkey(n):
    n = norm(n)
    n = re.sub(r'\b(the|new delhi|delhi|gurugram|gurgaon|noida|ghaziabad|faridabad|india|ncr|mall|metro|station)\b', ' ', n)
    return re.sub(r'\s+', ' ', n).strip()


places.sort(key=lambda p: -p['score'])
final = []
for p in places:
    k = dkey(p['name'])
    if not k:
        continue
    clash = next((f for f in final if km(f['lat'], f['lng'], p['lat'], p['lng']) < 0.5 and
                  (dkey(f['name']) == k or (f['kind'] == p['kind'] and (k in dkey(f['name']) or dkey(f['name']) in k)))), None)
    if clash:
        continue
    final.append(p)

# Malls: keep only ones other listings mention (real malls host shops), unless high confidence.
for p in final:
    if p['kind'] in ('mall', 'market'):
        p['mentions'] = mention_count(p['name'])
final = [p for p in final if p['kind'] not in ('mall', 'market') or p['mentions'] >= 3 or p['conf'] >= 0.95]

# Caps so the list stays curated (owner review decides the rest).
CAPS = {'bar': 250, 'park': 150, 'landmark': 120, 'gallery': 80, 'stadium': 60, 'theatre': 200, 'music': 200}
counts = Counter()
capped = []
for p in sorted(final, key=lambda p: -(p['score'] + 0.02 * p.get('mentions', 0))):
    counts[p['kind']] += 1
    if p['kind'] in CAPS and counts[p['kind']] > CAPS[p['kind']]:
        continue
    capped.append(p)
final = capped

# ── Parents: nearest area (sub-area preferred within 1.2 km, else any area within 3 km) ──────────
by_city = defaultdict(list)
for a in kept:
    by_city[a['city']].append(a)
for p in final:
    # Among areas close enough, prefer the one people name most (Vasant Vihar over "Government Quarters").
    best, best_s = None, -1
    for a in by_city[p['city']]:
        d = km(a['lat'], a['lng'], p['lat'], p['lng'])
        if d > (1.0 if a['parent'] else 2.0):
            continue
        s = math.log1p(a['fame']) - 1.5 * d
        if s > best_s:
            best, best_s = a, s
    if not best:  # fall back to the nearest within 3 km
        near = [(km(a['lat'], a['lng'], p['lat'], p['lng']), a) for a in by_city[p['city']]]
        near = [x for x in near if x[0] < 3.0]
        best = min(near, key=lambda x: x[0])[1] if near else None
    p['area'] = best

used = Counter()
for p in final:
    base = f"{p['city']}--{p['kind']}--{slug(p['name'])}"
    used[base] += 1
    p['id'] = base if used[base] == 1 else f'{base}-{used[base]}'

# ── Write ────────────────────────────────────────────────────────────────────────────────────────
area_rows = [dict(id=a['id'], name=a['name'], parentId=a['parent']['id'] if a['parent'] else None, city=a['city'],
                  lat=round(a['lat'], 5), lng=round(a['lng'], 5), level='sub-area' if a['parent'] else 'area',
                  source='overture-divisions') for a in kept]
place_rows = [dict(id=p['id'], name=p['name'], kind=p['kind'], city=p['city'],
                   areaId=p['area']['id'] if p['area'] else None, lat=round(p['lat'], 5), lng=round(p['lng'], 5),
                   address=p['address'], confidence=p['conf'], source=p['source'], ref=p['ref']) for p in final]
json.dump({'cities': [{'id': c, 'name': CITY_NAME[c]} for c in CITY_NAME], 'areas': area_rows},
          open(f'{OUT}/areas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(place_rows, open(f'{OUT}/places.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
area_name = {a['id']: a['name'] for a in area_rows}
area_parent = {a['id']: a['parentId'] for a in area_rows}
with open(f'{OUT}/places.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['kind', 'name', 'city', 'area', 'lat', 'lng', 'confidence', 'source', 'check on Google Maps'])
    for p in sorted(place_rows, key=lambda r: (r['kind'], r['city'], r['name'])):
        aid = p['areaId']
        area = area_name.get(aid, '')
        if aid and area_parent.get(aid):
            area = f"{area}, {area_name[area_parent[aid]]}"
        w.writerow([p['kind'], p['name'], CITY_NAME[p['city']], area, p['lat'], p['lng'], p['confidence'], p['source'],
                    f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lng']}"])
with open(f'{OUT}/areas.csv', 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['city', 'area', 'sub-area', 'lat', 'lng'])
    for a in sorted(area_rows, key=lambda r: (r['city'], area_name[r['parentId']] if r['parentId'] else r['name'], r['name'])):
        top = area_name[a['parentId']] if a['parentId'] else a['name']
        w.writerow([CITY_NAME[a['city']], top, a['name'] if a['parentId'] else '', a['lat'], a['lng']])

print('areas', len(area_rows), Counter(a['level'] for a in area_rows), Counter(a['city'] for a in area_rows))
print('places', len(place_rows), sorted(Counter(p['kind'] for p in place_rows).items(), key=lambda x: -x[1]))
print('places by city', Counter(p['city'] for p in place_rows))
print('places without area', sum(1 for p in place_rows if not p['areaId']))
