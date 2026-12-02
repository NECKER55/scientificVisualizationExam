"""Build datasets/external/station_regions_2025.csv: one row per station in datasets/processed/stops.csv with its region.

Method, in order of priority for each station name:
  1. manual override (verified by hand, see OVERRIDES / FOREIGN)
  2. Figshare station table (Italian Railway Network Dataset, CC BY 4.0, doi 10.6084/m9.figshare.28891607):
     exact or normalised name match -> coordinates -> point-in-polygon on the openpolis regions.
  3. Nominatim (OSM) geocoding (cache in datasets/external/station_mapping_inputs/nominatim_geocode_cache.json) cross-checked
     against the regions of the neighbouring stops in the train routes.
Coordinates outside Italy (>3 km from any region) -> region 'Foreign'.
"""
import json, re, unicodedata
from pathlib import Path
import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "datasets/external"; PROC = ROOT / "datasets/processed"; INP = EXT / "station_mapping_inputs"

EN = {"Piemonte": "Piedmont", "Valle d'Aosta/Vallée d'Aoste": "Aosta Valley", "Lombardia": "Lombardy",
      "Trentino-Alto Adige/Südtirol": "Trentino-Alto Adige", "Veneto": "Veneto", "Friuli-Venezia Giulia": "Friuli-Venezia Giulia",
      "Liguria": "Liguria", "Emilia-Romagna": "Emilia-Romagna", "Toscana": "Tuscany", "Umbria": "Umbria", "Marche": "Marche",
      "Lazio": "Lazio", "Abruzzo": "Abruzzo", "Molise": "Molise", "Campania": "Campania", "Puglia": "Apulia",
      "Basilicata": "Basilicata", "Calabria": "Calabria", "Sicilia": "Sicily", "Sardegna": "Sardinia"}
ID_REGION = {1: "Piedmont", 2: "Aosta Valley", 3: "Lombardy", 4: "Trentino-Alto Adige", 5: "Veneto", 6: "Friuli-Venezia Giulia",
             7: "Liguria", 8: "Emilia-Romagna", 9: "Tuscany", 10: "Umbria", 11: "Marche", 12: "Lazio", 13: "Abruzzo", 14: "Molise",
             15: "Campania", 16: "Apulia", 17: "Basilicata", 18: "Calabria", 19: "Sicily", 20: "Sardinia"}
FOREIGN = {"AARSELE", "BASEL SBB", "BRIG", "Cakovec DG", "FRANKFURT(MAIN)HBF", "GENEVE", "LAUSANNE", "LJUBLJANA", "LUGANO", "LUZERN",
           "LYON PART DIEU", "MARSEILLE-SAINT-CHARLES", "MUENCHEN HBF", "PARIS-GARE-DE-LYON", "SCHAERBEEK-GROUPE R",
           "ST-CYR-GRANDE-CEINTURE", "Satigny", "VILLACH HBF", "Wien HBF", "ZUERICH HB", "OLTEN", "MODANE", "LA BRIGUE",
           "FONTAN SAORGE", "ST.DALMAS DE TENDE", "TENDE", "NOVA GORICA", "VIEVOLA"}
OVERRIDES = {  # name -> region (checked by hand; geocoder or neighbour vote were ambiguous)
 "ATTIGLIANO-BOMARZO": "Umbria", "CHIUSI-CHIANCIANO TERME": "Tuscany", "BORGHETTO S.SPIRITO": "Liguria",
 "BALVANO RICIGLIANO": "Basilicata", "AGNONE DI S.": "Sicily", "BORGO S. GIOVANNI": "Lombardy", "CONA": "Emilia-Romagna",
 "CONA VENETA": "Veneto", "EUROPA PES": "Sicily", "FELONICA": "Lombardy", "FORNACI": "Emilia-Romagna", "FOSSA": "Emilia-Romagna",
 "GENOVA SAMPIERDARENA SM.": "Liguria", "GUARDIA MANGANO S.VENERINA": "Sicily", "MARRADI-PALAZZUOLO SUL SENIO": "Tuscany",
 "POPOLANO DI MARRADI": "Tuscany", "MASSA ZONA INDUSTRIALE": "Tuscany", "MESTRE RACCORDO A/P": "Veneto",
 "P.M. GALLERIA FOSSATO": "Umbria", "PC Melegnano": "Lombardy", "PC VESUVIO": "Campania", "POLICLINICO": "Emilia-Romagna",
 "PONTE S.STEFANO": "Sicily", "PORTA OVEST": "Veneto", "REGGIO S.LAZZARO": "Emilia-Romagna", "REGGIO STADIO": "Emilia-Romagna",
 "S.GIACOMO (FER)": "Emilia-Romagna", "S.GIACOMO (FSC)": "Emilia-Romagna", "S.GIOVANNI (FER)": "Emilia-Romagna",
 "S.LAZZARO": "Emilia-Romagna", "S.MARINELLA": "Lazio", "S.SEVERA": "Lazio", "S.MARTINO BUONALBERGO": "Veneto",
 "S.TOMASO": "Emilia-Romagna", "SAVIGNANO CENTRO": "Emilia-Romagna", "TORRIONE": "Campania", "LIVORNO CALAMBRONE": "Tuscany",
 "BIVIO SESIA": "Piedmont", "BIVIO/PC ARCOLA": "Liguria", "DESENZANO DEL GARDA-SIRMIONE": "Lombardy",
 "LATISANA LIGNANO-BIBIONE": "Friuli-Venezia Giulia", "CASELLO 11": "Veneto", "CASELLO 8": "Veneto",
 "BIVIO MARITTIMA": "Campania", "MADONNA DELLA GROTTA SUD PES": "Apulia",
 # found by the neighbour-consistency audit: same name as a station in another region in the Figshare table
 "PONTE DI NONA": "Lazio", "BARCO": "Emilia-Romagna", "BONDENO": "Emilia-Romagna", "ARBOSTELLA": "Campania",
 "BAZZANO": "Emilia-Romagna", "POVO": "Trentino-Alto Adige", "ROVERETO - S.V. - MEDELANA": "Emilia-Romagna",
 "ROVERETO-S.VITO-MEDELANA": "Emilia-Romagna", "PM TAVERNELLE EMILIA": "Emilia-Romagna", "S.VIOLA": "Veneto",
}
# the same station name is used for two different stations in two regions (name collision in the source data)
ALT_REGION = {"BAZZANO": "Abruzzo"}

def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    s = re.sub(r"[`'’]", "", s); s = re.sub(r"\bS\.\s*", " SAN ", s); s = re.sub(r"[^A-Z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

regions = gpd.read_file(EXT / "regions.geojson")
regions["region"] = regions.reg_name.map(EN); regions = regions.to_crs(3035)

def locate(lat, lon):
    """(region or 'Foreign', km to nearest region polygon)"""
    p = gpd.GeoSeries(gpd.points_from_xy([lon], [lat]), crs=4326).to_crs(3035).iloc[0]
    d = regions.geometry.distance(p); i = d.idxmin()
    return (regions.region[i] if d[i] <= 3000 else "Foreign"), d[i] / 1000

stops = pd.read_csv(PROC / "stops.csv", encoding="utf-8-sig")
loc = pd.read_csv(INP / "figshare_train_station_locations.csv", encoding="cp1252")
loc["k"], loc["k2"] = loc.name.map(norm), loc.name_short.map(norm)
by_name = loc.drop_duplicates("name").set_index("name"); by_k = loc.drop_duplicates("k").set_index("k"); by_k2 = loc.drop_duplicates("k2").set_index("k2")
geo = json.loads((INP / "nominatim_geocode_cache.json").read_text())

rec = {}
for r in stops.itertuples():
    name = r.station_name; k = norm(name); row = None
    for tbl, key in ((by_name, name), (by_k, k), (by_k2, k)):
        if key in tbl.index: row = tbl.loc[key]; break
    out = dict(stop_id=r.stop_id, station_name=name, region=None, method=None, latitude=None, longitude=None)
    if row is not None:
        out.update(latitude=row.lat, longitude=row.lon, method="figshare")
        out["region"], _ = locate(row.lat, row.lon)
    else:
        hits = [h for v in geo.get(str(r.stop_id), {}).get("res", {}).values() if isinstance(v, list) for h in v]
        if hits:
            h = hits[0]; out.update(latitude=float(h["lat"]), longitude=float(h["lon"]), method="nominatim")
            out["region"], _ = locate(out["latitude"], out["longitude"])
    rec[r.stop_id] = out

def neighbour_votes(region_of):
    ts = pd.read_csv(PROC / "train_stops.csv", usecols=["train_id", "stop_id", "stop_sequence"], dtype="int32").sort_values(["train_id", "stop_sequence"])
    ts["r"] = ts.stop_id.map(region_of)
    prev = ts.groupby("train_id").r.shift(1); nxt = ts.groupby("train_id").r.shift(-1)
    v = pd.concat([pd.DataFrame({"stop_id": ts.stop_id, "v": prev}), pd.DataFrame({"stop_id": ts.stop_id, "v": nxt})])
    v = v[v.v.notna() & (v.v != "Foreign")]
    c = v.groupby(["stop_id", "v"]).size().unstack(fill_value=0)
    return c, ts.stop_id.value_counts()

def best(c):
    s = c[c > 0].sort_values(ascending=False); return (s.index[0], s.iloc[0] / s.sum(), int(s.sum())) if len(s) else (None, 0, 0)

# pass 1: neighbour votes using only Figshare-located stations
known = {sid: o["region"] for sid, o in rec.items() if o["method"] == "figshare"}
votes, counts = neighbour_votes(pd.Series(known))
for sid, o in rec.items():
    name = o["station_name"]
    if name in FOREIGN: o["region"], o["method"] = "Foreign", "manual"; continue
    if name in OVERRIDES: o["region"], o["method"] = OVERRIDES[name], "manual"; continue
    if o["method"] == "figshare": continue
    nb = best(votes.loc[sid]) if sid in votes.index else (None, 0, 0)
    g = o["region"]
    if g and nb[0] and nb[0] == g: o["method"] = "nominatim+neighbours"
    elif nb[0] and nb[1] >= 0.9 and nb[2] >= 6: o["region"], o["method"] = nb[0], "neighbours"
    elif g: o["method"] = "nominatim_only"
    elif nb[0]: o["region"], o["method"] = nb[0], "neighbours_weak"
# pass 2: re-vote with every assigned station to settle the leftovers (PES / PM / casello clusters)
assigned = pd.Series({sid: o["region"] for sid, o in rec.items() if o["region"]})
votes, counts = neighbour_votes(assigned)
for sid, o in rec.items():
    if o["method"] in ("nominatim_only", "neighbours_weak") or o["region"] is None:
        nb = best(votes.loc[sid]) if sid in votes.index else (None, 0, 0)
        if nb[0] and (o["region"] is None or nb[1] >= 0.9 and nb[2] >= 2): o["region"], o["method"] = nb[0], "neighbours"
df = pd.DataFrame(rec.values()).merge(counts.rename("n_stop_events"), left_on="stop_id", right_index=True, how="left")
df["n_stop_events"] = df.n_stop_events.fillna(0).astype(int)
df["region"] = df.region.fillna("UNRESOLVED")
df["alt_region_same_name"] = df.station_name.map(ALT_REGION)
df.to_csv(EXT / "station_regions_2025.csv", index=False)
print(df.method.value_counts(dropna=False)); print(df.region.value_counts())
