import json, sys, urllib.request, urllib.parse, urllib.error, time
UA = {"User-Agent": "places-dataset-builder/0.1 (research script)"}
def api(params):
    params = {**params, "format": "json", "formatversion": "2"}
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    for attempt in range(8):
        try:
            time.sleep(1.5)
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            wait = int(e.headers.get("retry-after") or 30) + 2
            print("429, waiting", wait, flush=True); time.sleep(wait)
    raise RuntimeError("still rate-limited")
def members(cat, depth=0, seen=None):
    seen = seen or set()
    out, cont = [], {}
    while True:
        d = api({"action": "query", "generator": "categorymembers", "gcmtitle": cat, "gcmlimit": "max", "gcmtype": "page|subcat",
                 "prop": "coordinates|categories", "cllimit": "max", "clshow": "!hidden", **cont})
        for p in d.get("query", {}).get("pages", []):
            if p["ns"] == 14:
                if depth > 0 and p["title"] not in seen:
                    seen.add(p["title"]); out += members(p["title"], depth - 1, seen)
            elif p.get("coordinates"):
                c = p["coordinates"][0]
                out.append({"title": p["title"], "lat": c["lat"], "lng": c["lon"], "cat": cat})
        if "continue" not in d: break
        cont = {k: v for k, v in d["continue"].items()}
        time.sleep(0.3)
    return out
cats = ["Category:Delhi Metro stations", "Category:Noida Metro stations", "Category:Rapid Metro Gurgaon stations",
        "Category:Railway stations in Delhi", "Category:Railway stations in Gurgaon district", "Category:Railway stations in Ghaziabad district",
        "Category:Railway stations in Faridabad district", "Category:Railway stations in Gautam Buddh Nagar district", "Category:Delhi–Meerut Regional Rapid Transit System stations"]
rows, seen = [], set()
for c in cats:
    got = members(c, depth=1)
    print(c, len(got))
    for r in got:
        if r["title"] not in seen:
            seen.add(r["title"]); rows.append(r)
json.dump(rows, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("total", len(rows))
print([r["title"] for r in rows[:30]])
