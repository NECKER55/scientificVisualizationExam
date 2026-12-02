#!/usr/bin/env python3
"""Scarica il meteo giornaliero per i capoluoghi di regione (Open-Meteo archive).

Output: datasets/external/meteo_capoluoghi_giornaliero_2024-2026.csv
Una riga per capoluogo e per giorno, da 2024-06-08 a 2026-11-04
(stesso periodo di copertura dei dati TrainStats).

Fonte: Open-Meteo Historical Weather API (ERA5 / ERA5-Land / IFS), CC BY 4.0.
"""

import csv
import json
import pathlib
import urllib.parse
import urllib.request
from datetime import date

START = "2024-06-08"
END = "2026-11-04"
API = "https://archive-api.open-meteo.com/v1/archive"

# Capoluogo di regione, coordinate approssimate del centro città.
CAPOLUOGHI = [
    ("Piemonte", "Torino", 45.0703, 7.6869),
    ("Valle d'Aosta", "Aosta", 45.7372, 7.3202),
    ("Liguria", "Genova", 44.4056, 8.9463),
    ("Lombardia", "Milano", 45.4642, 9.1900),
    ("Trentino-Alto Adige", "Trento", 46.0748, 11.1217),
    ("Veneto", "Venezia", 45.4408, 12.3155),
    ("Friuli-Venezia Giulia", "Trieste", 45.6495, 13.7768),
    ("Emilia-Romagna", "Bologna", 44.4949, 11.3426),
    ("Toscana", "Firenze", 43.7696, 11.2558),
    ("Umbria", "Perugia", 43.1107, 12.3908),
    ("Marche", "Ancona", 43.6158, 13.5189),
    ("Lazio", "Roma", 41.9028, 12.4964),
    ("Abruzzo", "L'Aquila", 42.3498, 13.3995),
    ("Molise", "Campobasso", 41.5603, 14.6683),
    ("Campania", "Napoli", 40.8518, 14.2681),
    ("Puglia", "Bari", 41.1171, 16.8719),
    ("Basilicata", "Potenza", 40.6404, 15.8056),
    ("Calabria", "Catanzaro", 38.9098, 16.5877),
    ("Sicilia", "Palermo", 38.1157, 13.3615),
    ("Sardegna", "Cagliari", 39.2238, 9.1217),
]

DAILY = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
    "rain_sum",
    "snowfall_sum",
    "precipitation_hours",
    "wind_speed_10m_max",
    "wind_gusts_10m_max",
    "wind_direction_10m_dominant",
    "sunshine_duration",
    "weather_code",
]

OUT = pathlib.Path(__file__).resolve().parent.parent / "datasets" / "external" / "meteo_capoluoghi_giornaliero_2024-2026.csv"


def fetch() -> list:
    params = {
        "latitude": ",".join(str(lat) for _, _, lat, _ in CAPOLUOGHI),
        "longitude": ",".join(str(lon) for _, _, _, lon in CAPOLUOGHI),
        "start_date": START,
        "end_date": END,
        "daily": ",".join(DAILY),
        "timezone": "Europe/Rome",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "visScientifica-meteo/1.0"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.load(resp)
    # Con più coordinate la risposta è una lista, nello stesso ordine della richiesta.
    return data if isinstance(data, list) else [data]


def main() -> None:
    results = fetch()
    if len(results) != len(CAPOLUOGHI):
        raise SystemExit(f"Attesi {len(CAPOLUOGHI)} luoghi, ricevuti {len(results)}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    rows = 0
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["regione", "capoluogo", "lat", "lon", "data", "giorno_settimana"] + DAILY)
        for (regione, capoluogo, lat, lon), res in zip(CAPOLUOGHI, results):
            daily = res["daily"]
            for i, day in enumerate(daily["time"]):
                d = date.fromisoformat(day)
                values = [daily[v][i] if daily.get(v) is not None else "" for v in DAILY]
                values = ["" if x is None else x for x in values]
                w.writerow([regione, capoluogo, lat, lon, day, d.strftime("%A")] + values)
                rows += 1
    print(f"Scritte {rows} righe in {OUT}")


if __name__ == "__main__":
    main()
