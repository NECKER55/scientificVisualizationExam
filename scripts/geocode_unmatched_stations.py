"""Geocode with Nominatim (OpenStreetMap) the station names of datasets/processed/stops.csv that are NOT in the Figshare station table.
Results are cached in datasets/external/station_mapping_inputs/nominatim_geocode_cache.json (keyed by stop_id); existing entries are not queried again.
Usage: python3 scripts/geocode_unmatched_stations.py   (about 1 request per second: ~10 minutes for the ~470 stations)"""
import json, re, sys, time, unicodedata, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
INP = ROOT / "datasets/external/station_mapping_inputs"; CACHE = INP / "nominatim_geocode_cache.json"
LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else None          # optional: only the first N stations (testing)

def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper(); s = re.sub(r"[`'’]", "", s); s = re.sub(r"\bS\.\s*", " SAN ", s)
    return re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9 ]", " ", s)).strip()
def clean(n):
    n = re.sub(r"\((FER|FSC|FSE|MI|NO)\)", "", n); n = re.sub(r"\bS\.\s*", "San ", n).replace("`", "'"); return re.sub(r"\s+", " ", n).strip()

stops = pd.read_csv(ROOT / "datasets/processed/stops.csv", encoding="utf-8-sig")
loc = pd.read_csv(INP / "figshare_train_station_locations.csv", encoding="cp1252")
known = set(loc.name.map(norm)) | set(loc.name_short.map(norm))
todo = stops[~stops.station_name.map(norm).isin(known)]
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
n = 0
for r in todo.itertuples():
    if str(r.stop_id) in cache: continue
    if LIMIT is not None and n >= LIMIT: break
    res = {}
    for q in (f"stazione {clean(r.station_name)}", clean(r.station_name)):
        url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": q, "format": "jsonv2", "limit": 3, "addressdetails": 1, "countrycodes": "it,ch,fr,at,si,sm,va"})
        try: res[q] = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "student-rail-analysis/1.0"}), timeout=30))
        except Exception as ex: res[q] = f"ERR {ex}"
        time.sleep(1.1)
        if isinstance(res[q], list) and res[q]: break
    cache[str(r.stop_id)] = {"name": r.station_name, "res": res}; n += 1
    CACHE.write_text(json.dumps(cache, ensure_ascii=False))
print(f"{len(todo)} stations not in the Figshare table; {n} newly geocoded; cache has {len(cache)} entries")
