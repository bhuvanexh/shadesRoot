import json, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
places = json.load(open(f'{HERE}/out/places.json', encoding='utf-8'))
areas = {a['id']: a for a in json.load(open(f'{HERE}/out/areas.json', encoding='utf-8'))['areas']}


def where(p):
    a = areas.get(p['areaId'])
    if not a:
        return p['city']
    top = areas[a['parentId']]['name'] + ' > ' if a['parentId'] else ''
    return f"{p['city']} > {top}{a['name']}"


probes = ['PVR Priya', 'Select Citywalk', 'DLF Mall of India', 'Ambience', 'Piano Man', 'Depot48', 'Habitat Centre', 'Kamani',
          'Siri Fort', 'Hauz Khas Village', 'Kingdom of Dreams', 'Rajiv Chowk', 'Hauz Khas metro', 'Cyber Hub', 'Pacific Mall',
          'Promenade', 'Khan Market', 'Dilli Haat', 'Nehru Stadium', 'Bharat Mandapam', 'Five Senses', 'Lodhi Garden',
          'Akshara', 'Shri Ram Centre', 'Kiran Nadar', 'Summer House', 'Hard Rock', 'Directors Cut', 'Great India Place',
          'Gardens Galleria', 'Worlds of Wonder', 'Vegas', 'Talkatora', 'Indira Gandhi Arena', 'Qutub', 'India Gate',
          "Humayun", 'Red Fort', 'Lotus Temple', 'Akshardham', 'Kitty Su', 'Auro', 'Unity One', 'Sector 18', 'Connaught',
          'Majnu', 'Epicentre', 'Botanical Garden metro', 'Noida Sector 51', 'Sikanderpur', 'IFFCO Chowk', 'Pari Chowk',
          'Anand Vihar', 'New Delhi railway', 'Nizamuddin', 'Sunder Nursery', 'NGMA', 'National Museum', 'Rail Museum',
          'Garden of Five', 'DLF CyberHub', 'Airia', 'Elante', 'Logix', 'Jawaharlal Nehru University', 'Triveni']
missing = []
for pr in probes:
    hits = [p for p in places if pr.lower() in p['name'].lower()]
    if hits:
        h = hits[0]
        print(f"OK  {pr:24} -> {h['name']} [{h['kind']}] {where(h)}")
    else:
        missing.append(pr)
print('MISSING:', missing)
random.seed(7)
for kind in sorted({p['kind'] for p in places}):
    sample = random.sample([p for p in places if p['kind'] == kind], min(7, sum(1 for p in places if p['kind'] == kind)))
    print(f"\n== {kind}")
    for p in sample:
        print(f"   {p['name'][:55]:55} | {where(p)[:60]}")
