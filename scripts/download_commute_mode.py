"""Means of transport used by employed people to go to work, per region (ISTAT 'Aspetti della vita quotidiana', 2025).
ISTAT SDMX dataflow 83_63_DF_DCCV_AVQ_PERSONE_170, measure HSC = per 100 employed people (a person can use several means).
Output: datasets/external/istat_avq2025_commute_mode_by_region.csv  (region x means of transport)"""
import io, urllib.request
from pathlib import Path
import pandas as pd
OUT = Path(__file__).resolve().parents[1] / "datasets/external/istat_avq2025_commute_mode_by_region.csv"
URL = "https://esploradati.istat.it/SDMXWS/rest/data/83_63_DF_DCCV_AVQ_PERSONE_170?lastNObservations=1"
NUTS = {"ITC1": "Piedmont", "ITC2": "Aosta Valley", "ITC3": "Liguria", "ITC4": "Lombardy", "ITDA": "Trentino-Alto Adige", "ITD3": "Veneto", "ITD4": "Friuli-Venezia Giulia",
        "ITD5": "Emilia-Romagna", "ITE1": "Tuscany", "ITE2": "Umbria", "ITE3": "Marche", "ITE4": "Lazio", "ITF1": "Abruzzo", "ITF2": "Molise", "ITF3": "Campania",
        "ITF4": "Apulia", "ITF5": "Basilicata", "ITF6": "Calabria", "ITG1": "Sicily", "ITG2": "Sardinia"}
MODE = {"15_EMPMOV_PCAR": "car_driver", "15_EMPMOV_PPASS": "car_passenger", "15_EMPMOV_TRAIN": "train", "15_EMPMOV_METRO": "metro", "15_EMPMOV_BUS": "tram_bus",
        "15_EMPMOV_BUSC": "company_bus", "15_EMPMOV_COACH": "coach", "15_EMPMOV_MOTOR": "motorcycle", "15_EMPMOV_BICYC": "bicycle", "15_EMPMOV_FOOT": "on_foot"}
req = urllib.request.Request(URL, headers={"Accept": "application/vnd.sdmx.data+csv;version=1.0.0", "User-Agent": "student-rail-analysis/1.0"})
d = pd.read_csv(io.StringIO(urllib.request.urlopen(req, timeout=120).read().decode()), dtype={"REF_AREA": str}); d = d[d.MEASURE == "HSC"]
x = d[d.REF_AREA.isin(NUTS) & d.DATA_TYPE.isin(MODE)].assign(region=lambda t: t.REF_AREA.map(NUTS), mode=lambda t: t.DATA_TYPE.map(MODE)).pivot(index="region", columns="mode", values="OBS_VALUE")
x.insert(0, "population_note", "ISTAT AVQ 2025: employed aged 15+ who go to work using each means, per 100 employed (a person can use several means)")
x.to_csv(OUT); print(x.shape)
