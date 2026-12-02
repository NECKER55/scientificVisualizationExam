"""Geocode station names missing from the Figshare table with Nominatim (OSM). Output: JSON cache next to this script."""
import json, pickle, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
S = Path(sys.argv[1]); OUT = Path(sys.argv[2])
rows = pickle.load(open(S / "unm.pkl", "rb"))
cache = json.loads(OUT.read_text()) if OUT.exists() else {}
def clean(n):
    n = re.sub(r"\((FER|FSC|FSE|MI|NO)\)", "", n)
    n = re.sub(r"\bS\.\s*", "San ", n).replace("`", "'")
    return re.sub(r"\s+", " ", n).strip()
for sid, name, cnt, L, rs in rows:
    if str(sid) in cache: continue
    res = {}
    for q in (f"stazione {clean(name)}", clean(name)):
        url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
            {"q": q, "format": "jsonv2", "limit": 3, "addressdetails": 1, "countrycodes": "it,ch,fr,at,si,sm,va"})
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "student-rail-analysis/1.0"})
            res[q] = json.load(urllib.request.urlopen(req, timeout=30))
        except Exception as ex:
            res[q] = f"ERR {ex}"
        time.sleep(1.1)
        if isinstance(res[q], list) and res[q]: break
    cache[str(sid)] = {"name": name, "res": res}
    OUT.write_text(json.dumps(cache, ensure_ascii=False))
print("done")
