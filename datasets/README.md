# Datasets

Everything the notebooks read is here. Nothing else is needed. Layout:

```
datasets/
  raw/        original data, never edited; the 2025 archive is included in git
  processed/  tables built from raw/ by notebooks/01_data_processing.ipynb (not in git, 1.6 GB)
  external/   open data from other sources, each one with the script that downloads it
```

## raw/
| File | What | Used by |
|---|---|---|
| `trainstats_2025.tar.zst` | Included in git. Contains 365 daily JSON files of 2025 (TrainStats, which collects ViaggiaTreno data; train list, stops, delays, RFI and Trenitalia notices). Unofficial source, no operator field; `docs/trainstats_readme.html` is the site's ReadMe | notebook 01, `scripts/extract_notices_2025.py` |
| `trainstats/` | the same archive extracted (`dati_2025_MM_GG.json`); generated locally by notebook 01 when the folder is missing | notebook 01 |

## processed/ (not in git)
| File | What | Built by |
|---|---|---|
| `trains.csv` | one row per train run (2,957,998): date, number, category, cancelled flag, origin and destination station id, scheduled times | notebook 01 |
| `stops.csv` | one row per station name (2,926) with its `stop_id` | notebook 01 |
| `train_stops.csv` | one row per stop of each train (34.6 million): sequence, arrival/departure delay and scheduled time | notebook 01 |
| `train_delays_2025.parquet` | cache: delay at the first and last stop of each train | `notebooks/rail2025.py` (`delay_table()`), created on first use |
| `service_notices_2025.csv` | RFI and Trenitalia notices of each day (title, text) | `scripts/extract_notices_2025.py` |

## external/
| File | What | Source (licence) | Script |
|---|---|---|---|
| `station_regions_2025.csv` | region of each of the 2,926 stations (with method and coordinates) | built from the two inputs below + checks | `scripts/build_station_regions.py` |
| `station_mapping_inputs/figshare_train_station_locations.csv` | station names, coordinates and region id | Italian Railway Network Dataset, https://doi.org/10.6084/m9.figshare.28891607 (CC BY 4.0) | `scripts/download_station_locations.py` |
| `station_mapping_inputs/nominatim_geocode_cache.json` | geocoding of the stations missing from the Figshare table | Nominatim / OpenStreetMap (ODbL) | `scripts/geocode_unmatched_stations.py` |
| `regions.geojson`, `municipalities.geojson` | region and municipality boundaries | openpolis geojson-italy, https://github.com/openpolis/geojson-italy | `scripts/download_boundaries.py` |
| `population_regions_2025-01-01.csv`, `population_comuni_2025-01-01.csv` | residents on 1 Jan 2025 per region and per municipality | ISTAT SDMX API, dataflow 22_289 | `scripts/download_population.py` |
| `rfi_network_km_by_region.csv` | RFI lines in service (km) per region, data as of 30 Jun 2026 | RFI pages "La rete oggi regione per regione" | `scripts/download_rfi_network_km.py` |
| `other_network_km.csv` | Ferrovienord: 336 km in Lombardy | Supplied network figure | manual entry |
| `istat_avq2025_commute_mode_by_region.csv` | % of employed people going to work by train, car, ... per region | ISTAT "Aspetti della vita quotidiana" 2025, dataflow 83_63_DF_DCCV_AVQ_PERSONE_170 | `scripts/download_commute_mode.py` |
| `meteo_capoluoghi_giornaliero_2024-2026.csv` | daily weather of the 20 regional capitals (temperature, rain, snow, wind) | Open-Meteo Historical Weather API (ERA5 reanalysis, CC BY 4.0). A model, not station measurements; a capital describes its region only roughly | `scripts/build_meteo_capoluoghi_csv.py` |
| `eurostat_rail_pa_total.csv` | rail passengers and passenger-km by country (the notebook uses Italy 2025) | Eurostat, dataset rail_pa_total | `scripts/download_eurostat_passengers.py` |

Which notebook uses what: 01 -> raw; 02 -> processed, station_regions, regions, population_regions, rfi_network_km, other_network_km, eurostat; 03 -> processed, station_regions, regions; 04 -> processed, station_regions, regions, meteo; 05 -> processed, station_regions, regions, municipalities, population_regions, population_comuni, istat_avq.
