# Meteo giornaliero per capoluogo di regione

File: `meteo_capoluoghi_giornaliero_2024-2026.csv`
Generato da: `scripts/build_meteo_capoluoghi_csv.py`

- **Copertura**: 20 capoluoghi di regione, 8 giugno 2024 – 4 novembre 2026, tutti i giorni (880 giorni, 17.600 righe).
- **Chiave**: `capoluogo` + `data`. `giorno_settimana` è il nome del giorno in inglese.
- **Fonte**: Open-Meteo Historical Weather API (ERA5 / ERA5-Land / IFS), CC BY 4.0. Il dato è un modello ricostruito, non una misura da stazione.
- **Unità**: temperature in °C, precipitazioni in mm, vento in km/h, `sunshine_duration` in secondi, `wind_direction_10m_dominant` in gradi.
- **Fuso orario**: Europe/Rome, aggregazione giornaliera.

Il punto è il centro del capoluogo. Non rappresenta l'intera regione: per le regioni grandi (es. Lombardia, Sicilia, Sardegna) il dato va letto come indicativo.
