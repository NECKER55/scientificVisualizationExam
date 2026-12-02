"""Rail passengers (thousand passengers, million passenger-km) by country, Eurostat dataset rail_pa_total.
Output: datasets/external/eurostat_rail_pa_total.csv  (the notebook uses Italy, 2025)"""
import urllib.request
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "datasets/external/eurostat_rail_pa_total.csv"
URL = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/rail_pa_total?format=SDMX-CSV&compressed=false"
OUT.write_bytes(urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()); print("saved", OUT.name)
