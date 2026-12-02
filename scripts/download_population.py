"""Resident population at 1 January 2025 from the ISTAT SDMX API (dataflow 22_289, total sex / age / marital status).

Outputs (datasets/external/):
  population_regions_2025-01-01.csv   region, population   (Trentino-Alto Adige = Bolzano ITD1 + Trento ITD2; English region names)
  population_comuni_2025-01-01.csv    istat_code, population_2025_01_01   (7,896 municipalities)
"""
import csv, io, urllib.request
from pathlib import Path
EXT = Path(__file__).resolve().parents[1] / "datasets/external"
BASE = "https://esploradati.istat.it/SDMXWS/rest/data/22_289/A.{}.JAN.9.TOTAL.99?startPeriod=2025&endPeriod=2025"
NAMES = {"ITC1": "Piedmont", "ITC2": "Aosta Valley", "ITC3": "Liguria", "ITC4": "Lombardy", "ITD1": "Bolzano", "ITD2": "Trento", "ITD3": "Veneto",
         "ITD4": "Friuli-Venezia Giulia", "ITD5": "Emilia-Romagna", "ITE1": "Tuscany", "ITE2": "Umbria", "ITE3": "Marche", "ITE4": "Lazio",
         "ITF1": "Abruzzo", "ITF2": "Molise", "ITF3": "Campania", "ITF4": "Apulia", "ITF5": "Basilicata", "ITF6": "Calabria", "ITG1": "Sicily", "ITG2": "Sardinia"}

def fetch(area):
    req = urllib.request.Request(BASE.format(area), headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0", "User-Agent": "student-rail-analysis/1.0"})
    return list(csv.DictReader(io.StringIO(urllib.request.urlopen(req, timeout=600).read().decode())))

pop = {}
for r in fetch("+".join(NAMES)):
    if r["TIME_PERIOD"] == "2025": pop[NAMES[r["REF_AREA"]]] = int(r["OBS_VALUE"])
pop["Trentino-Alto Adige"] = pop.pop("Bolzano") + pop.pop("Trento")
with (EXT / "population_regions_2025-01-01.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["region", "population_2025_01_01"]); w.writerows(sorted(pop.items()))
print("regions:", len(pop), sum(pop.values()))

com = [(r["REF_AREA"], int(r["OBS_VALUE"])) for r in fetch("") if r["TIME_PERIOD"] == "2025" and len(r["REF_AREA"]) == 6 and r["REF_AREA"].isdigit()]
with (EXT / "population_comuni_2025-01-01.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["istat_code", "population_2025_01_01"]); w.writerows(com)
print("municipalities:", len(com), sum(v for _, v in com))
