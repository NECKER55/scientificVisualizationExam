# External data for the 2025 analysis

| File | What | Source |
|---|---|---|
| `regions.geojson` | Region boundaries | openpolis, https://github.com/openpolis/geojson-italy (`limits_IT_regions.geojson`) |
| `population_regions_2025-01-01.csv` | Residents per region, 1 Jan 2025 (Trentino-Alto Adige = Bolzano + Trento) | ISTAT SDMX API, dataflow `22_289`; script `scripts/download_population_regions.py` |
| `rfi_network_km_by_region.csv` | RFI lines in service (km) per region, data as of 30 Jun 2026 | RFI regional pages "La rete oggi regione per regione"; script `scripts/download_rfi_network_km.py` |
| `figshare_train_station_locations.csv` | Station names, coordinates, ViaggiaTreno region id (cp1252 encoding) | Italian Railway Network Dataset, CC BY 4.0, https://doi.org/10.6084/m9.figshare.28891607 |
| `nominatim_geocode_cache.json` | Geocoding of station names missing from the Figshare table | Nominatim / OpenStreetMap (ODbL); script `scripts/geocode_unmatched_stations.py` |
| `station_regions_2025.csv` | Final station -> region table (one row per `stop_id` of `datasets/processed_2025/stops.csv`) | built by `scripts/build_station_regions.py` |

## station_regions_2025.csv
Columns: `stop_id, station_name, region, method, latitude, longitude, n_stop_events, alt_region_same_name`.
`method`: `figshare` (name match + point-in-polygon), `nominatim+neighbours` (geocoder confirmed by the regions of adjacent stops in the train routes),
`neighbours` / `neighbours_weak` (region voted by adjacent stops), `nominatim_only`, `manual` (checked by hand: foreign stations and name collisions).
`region = Foreign` for stations outside Italy. Every region was cross-checked against the regions of neighbouring stops in all 2025 train routes;
the remaining disagreements are border stations. `BAZZANO` is a name used by two stations (Emilia-Romagna and Abruzzo); the most frequent one is kept, the other in `alt_region_same_name`.
No station of Aosta Valley is present in the TrainStats data.

## Added for service quality (2025)
| File | What | Source |
|---|---|---|
| `municipalities.geojson` | Municipality boundaries | openpolis, https://github.com/openpolis/geojson-italy (`limits_IT_municipalities.geojson`) |
| `population_comuni_2025-01-01.csv` | Residents per municipality, 1 Jan 2025 | ISTAT SDMX API, dataflow `22_289` |
| `istat_avq2025_commute_mode_by_region.csv` | % of employed commuting by each means, per region | ISTAT SDMX, dataflow `83_63_DF_DCCV_AVQ_PERSONE_170` (Aspetti della vita quotidiana, 2025) |
| `lombardia_sfr_line_frequentation.csv` | Average passengers per regional-rail line (weekday, Saturday, holiday), campaigns 2024-2025 | Regione Lombardia open data, https://www.dati.lombardia.it/Mobilit-e-trasporti/Dati-di-frequentazione-delle-linee-del-servizio-fe/dpns-ehdj |
| `lombardia_sfr_station_flows.csv` | Average passengers boarding/alighting per station, 2015-2023 | Regione Lombardia open data, https://www.dati.lombardia.it/Mobilit-e-trasporti/Flussi-Stazioni-Ferroviarie/m2u2-frtq |
