"""Scrape 'Linee ferroviarie in esercizio' (km) from the RFI regional pages 'La rete oggi regione per regione'."""
import csv, re, time, urllib.request
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "datasets/external/rfi_network_km_by_region.csv"
PAGES = {"Abruzzo": "abruzzo", "Basilicata": "basilicata", "Calabria": "calabria", "Campania": "campania", "Emilia-Romagna": "emilia-romagna",
         "Friuli-Venezia Giulia": "friuli-venezia-giulia", "Lazio": "lazio", "Liguria": "liguria", "Lombardy": "lombardia", "Marche": "marche",
         "Molise": "molise", "Piedmont": "piemonte", "Apulia": "puglia", "Sardinia": "sardegna", "Sicily": "sicilia", "Tuscany": "toscana",
         "Trentino-Alto Adige": "Trentino-Alto-Adige", "Umbria": "umbria", "Aosta Valley": "valle-d-aosta", "Veneto": "veneto"}
BASE = "https://www.rfi.it/it/rete/la-rete-oggi/La_rete_oggi_regione_per_regione/{}.html"
rows = []
for region, slug in PAGES.items():
    html = urllib.request.urlopen(urllib.request.Request(BASE.format(slug), headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf8", "ignore")
    text = re.sub(r"<[^>]*>", "\n", html).replace("&nbsp;", " ")
    km = re.search(r"LINEE FERROVIARIE IN ESERCIZIO\s*(?:\(\d\))?\s*([\d\.]+)", text)
    asof = re.search(r"dati al ([^\n<]+)", text)
    rows.append([region, int(km.group(1).replace(".", "")), asof.group(1).strip(), BASE.format(slug)])
    time.sleep(1)
with OUT.open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["region", "rfi_lines_in_service_km", "rfi_data_as_of", "source_page"]); w.writerows(rows)
print(sum(r[1] for r in rows)); [print(r[:3]) for r in rows]
