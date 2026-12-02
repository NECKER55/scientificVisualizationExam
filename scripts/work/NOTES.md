# Notes on the 2025 analysis (read this first)

## Files
- `project.ipynb`: converts the 365 daily TrainStats JSON files of 2025 into `datasets/processed_2025/{trains,stops,train_stops}.csv` (2,957,998 train runs, 2,926 station names).
- `charts_2025.ipynb`: intro, network, weekly frequency, regional maps, delay distribution (figs 01-10).
- `charts_2025_quality.ipynb`: service quality (figs 11-12, 14-21): cancellations, domestic vs international, causes, line profiles, delay recovery, weather and strikes (fig 13 was removed: it repeated fig 08). Uses `rail2025.py` (shared helpers; caches `datasets/processed_2025/train_delays_2025.parquet`).
- Charts are saved as PNG in `figures_2025/`. Notices extracted by `scripts/extract_notices_2025.py` -> `datasets/processed_2025/service_notices_2025.csv`.
- `datasets/external/`: boundaries, residents, network km, station→region table. Sources and scripts: `datasets/external/README.md`.
- Heavy folders, ignored by git: `extract/` (7 GB of JSON), `data.tar.zst`, `datasets/processed_2025/`.

## Key limits of the data
- **No passengers per day** exist in any open dataset. Weekly charts count trains; the only passenger number is the Eurostat annual total (844 million in 2025).
- **TrainStats covers the network served by Trenitalia** (its own ReadMe). Trains of other operators (e.g. Italo) are not in the data, so "Frecce" are Trenitalia's only and totals understate the real service.
- **No operator field**: only the service category. A company split would be invented, so it is not shown.
- **No station in Aosta Valley** is in the data (shown as "no data" on the maps).
- Network km are RFI values as of **30 June 2026** (closest available), not 2025.

## Definitions
- Train = one scheduled run on one date. Operated = not cancelled (63,090 cancelled, 2.13%).
- Groups: Regional = `REG, MET, IR, DIR`; InterCity = `IC, ICN, EC, EN, NCL, EXP`; Frecce = `fr`. *Assumption*: `MET`, `NCL`, `EXP` are not documented in the TrainStats ReadMe; I grouped them by judgement.
- Day type: Working day = Mon–Fri not a holiday (251 days); Saturday (51); Sunday / holiday (63, with the 12 Italian national holidays of 2025).
- Region of a train = region of its scheduled origin station. Departure delay = delay at the first stop; non-numeric values `N`, `S`, `null` are excluded (0.6%). The delay map shows the average delay among trains at least 5 minutes late and the share of trains at least 5 minutes late (out of all trains with numeric delay).
- **"Late" = 5+ minutes.** In this data a departure delay of exactly 1 minute is the normal case (41% of trains; only 11% show 0), so "1+ minute" would count almost all trains. The delay map also shows the share of trains 5+ min late.
- Weekly chart: one panel per group (Regional, InterCity, Frecce) plus all services, in absolute trains per day.
- Flow map (`07_region_to_region_flows.png`): region of the scheduled origin -> region of the scheduled destination; only the 108 flows with 500+ trains are drawn (98.4% of inter-regional trains), numbers shown for 2,000+; every value is in `figures_2025/region_to_region_trains_2025.csv`.
- Resident map: trains starting in each region per 1,000 ISTAT residents (1 Jan 2025).

## Station→region table (`datasets/external/station_regions_2025.csv`)
- Mostly from the Figshare dataset (coordinates + point-in-polygon), the rest geocoded with Nominatim and checked against neighbouring stops; about ten wrong name matches fixed by hand.
- Every station was cross-checked against the regions of the adjacent stops in all 2025 routes; remaining disagreements are border stations.
- Low confidence only for ~20 tiny technical stops (1–10 events, "PM…", "Bivio…", "Posto movimento…").
- `Vievola` is treated as foreign (France) by position on the Tenda tunnel; not confirmed by a source.
- `BAZZANO` is the name of two stations (Emilia-Romagna, Abruzzo); only the more frequent is used.

## Main results
- 94.8% of operated trains are regional, 3.1% Frecce, 2.1% InterCity.
- Regional trains fall 14% on Saturdays and 39% on Sundays/holidays vs. a working day; Frecce -10% / -8%; InterCity +3%.
- Trains starting per 1,000 residents: highest Liguria (86), Lombardy (75), Piedmont (64); lowest Basilicata (7).
- Highest average departure delay among trains at least 5 minutes late: Basilicata (13.5 min); lowest Umbria (8.8 min).

## Service quality notebook: what is and is not possible
- **No companies**: no operator field (and no Italo), so no company comparison.
- **No cause per delay** in 2025. Proxy: RFI/Trenitalia service notices classified by keywords (events announced, not minutes). The daily boards INFOLAVORI/INFOTRENI are handled separately; the INFOTRENI boards name long-delayed Frecce/IC/EC trains with the reason. Strike-day cancellation comparison includes notices that announce future strikes.
- **International** = trains with a foreign departure/arrival station in the source (mostly EC). Only Italian stops are recorded. The corridor chart's inbound panel measures arrival delay at the first Italian stop (available for 37.3% of inbound trains); its second panel averages departure at the first and arrival at the last recorded Italian stop across inbound and outbound trains. Corridors: Switzerland, France, Germany, Slovenia, Austria; Croatia and Belgium merged in "Other".
- **Line profiles**: 8 lines chosen (Milano-Venezia, Torino-Milano, Genova-Milano, Milano-Bologna, Venezia-Trieste, Firenze-Pisa, Roma-Firenze, Roma-Napoli); Bologna-Firenze dropped (no intermediate stops for high-speed trains). Regional (all stops) and Frecce/IC (main stops) are separate series; stops with fewer than 100 calls are not drawn.
- **Delay recovery**: only trains leaving 5+ min late; trip length = scheduled duration; cells with fewer than 300 trains are blank. Frecce recover little or nothing (median 0-31%), regional trains most (40-97%).
- Delays: values below -30 or above 720 minutes are dropped. The 15 largest arrival delays (up to 639 min) come from a few disruption days (12-17 Jan, 17 Apr, ...).
- Basilicata shows 10% of trains cancelled (very few trains start there); read with care.

## Weather and strikes (figs 17-19)
- Weather = Open-Meteo reanalysis of the capital city of each region (`datasets/meteo`), daily; a region-day is compared with the average of the same region in the same month, in percentage points. Capital cities only roughly describe their region.
- Result: heavy rain (20+ mm/day) adds about +2.4 pp trains leaving 5+ min late and +2.3 pp cancelled; wind and heat have almost no effect; snow has too few days. Correlations are weak (Spearman ~0.06 for rain).
- The 10 worst national days for late departures are all national FS-group strike days (strike dates parsed from the notices): 15.2% of trains late on strike days vs 11.5% on other days.
- Fig 16 now shows average delay at departure vs arrival (minutes) per trip length, with the change above each pair.
- The user edited some cells by hand (06 map, 09 boxplot, 07 base-map colour, 12 international chart): the notebooks must not be regenerated from scripts; edit cells in place.

## Concentration and supply/demand (figs 20, 20b, 21)
- **Fig 20**: Lorenz curves and Gini of arrival delay minutes by single train run, train number (same service every day), route and calendar day; 20% of the train runs and 16% of the routes generate 80% of the delay minutes, by day it is spread out (69% of the days). **Fig 20b**: the 12 routes with the most delay minutes (each under 1% of the total).
- **Fig 21** uses `datasets/external/istat_avq2025_commute_mode_by_region.csv` (ISTAT survey 2025: % of employed commuting by train, car, ... per region), `municipalities.geojson` and `population_comuni_2025-01-01.csv`. A: trains per 1,000 residents vs % commuting by train (rank correlation 0.69). B: % of residents in a town with 30+ train calls/day vs % commuting by car (-0.27). Stations are assigned to municipalities by coordinates. TrainStats does not cover private railways or metros.
- Figs 22 (underserved towns) and 23 (Lombardy lines) were removed on request. The Lombardy open data files downloaded for them (`lombardia_sfr_*.csv`) are kept in `datasets/external/` but are not used.
