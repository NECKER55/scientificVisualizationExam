"""Resident population by region at 1 January 2025 from the ISTAT SDMX API (dataflow 22_289, total sex/age/marital status).
Trentino-Alto Adige = Bolzano (ITD1) + Trento (ITD2). Output: datasets/external/population_regions_2025-01-01.csv"""
import csv, io, urllib.request
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "datasets/external/population_regions_2025-01-01.csv"
NAMES = {"ITC1": "Piedmont", "ITC2": "Aosta Valley", "ITC3": "Liguria", "ITC4": "Lombardy", "ITD1": "Bolzano", "ITD2": "Trento", "ITD3": "Veneto",
         "ITD4": "Friuli-Venezia Giulia", "ITD5": "Emilia-Romagna", "ITE1": "Tuscany", "ITE2": "Umbria", "ITE3": "Marche", "ITE4": "Lazio",
         "ITF1": "Abruzzo", "ITF2": "Molise", "ITF3": "Campania", "ITF4": "Apulia", "ITF5": "Basilicata", "ITF6": "Calabria", "ITG1": "Sicily", "ITG2": "Sardinia"}
url = ("https://esploradati.istat.it/SDMXWS/rest/data/22_289/A." + "+".join(NAMES) + ".JAN.9.TOTAL.99?startPeriod=2025&endPeriod=2025")
req = urllib.request.Request(url, headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0", "User-Agent": "student-rail-analysis/1.0"})
pop = {}
for r in csv.DictReader(io.StringIO(urllib.request.urlopen(req, timeout=60).read().decode())):
    if r["TIME_PERIOD"] == "2025": pop[NAMES[r["REF_AREA"]]] = int(r["OBS_VALUE"])
pop["Trentino-Alto Adige"] = pop.pop("Bolzano") + pop.pop("Trento")
with OUT.open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["region", "population_2025_01_01"]); w.writerows(sorted(pop.items()))
print(len(pop), sum(pop.values()))
