# Italian passenger rail system, 2025

Analysis of the 2025 Italian passenger rail service (2.96 million train runs, 365 days) built on TrainStats / ViaggiaTreno data and open data on population, weather, boundaries and commuting. Five notebooks, from the raw data to the charts.

## Structure
```
notebooks/   the 5 notebooks + rail2025.py (shared helpers: paths, style, loaders, choropleth)
datasets/    raw/ (TrainStats archive), processed/ (tables built by notebook 01), external/ (open data); see datasets/README.md
scripts/     download and build scripts for the external data (each dataset in datasets/external says which one)
figures/     charts, one folder per notebook
docs/        TrainStats ReadMe (source documentation)
```

## Notebooks (run in this order)
| Notebook | Topic | Figures (`figures/<notebook>/`) |
|---|---|---|
| `01_data_processing` | audit of the 365 daily JSON files and conversion into three tables (trains, stops, train stops) | - |
| `02_system_overview` | size and rhythm of the system | 01 trains by service group, 02 network km by region, 03 trains by weekday, 04 trains by day type, 05 trains per resident by region, 06 train flows between regions |
| `03_delays_and_punctuality` | delays, punctuality, cancellations | 01 departure delay by region, 02 delay distribution, 03 extreme delays, 04 delay by hour and month, 05 delay concentration (Lorenz/Gini), 06 top routes by delay, 07 cancellations, 08 international trains, 09 delay along 8 main lines, 10 delay recovery |
| `04_causes_and_external_factors` | what explains the delays: disruption notices, weather, strikes | 01 disruption notices by cause, 02 weather effect, 03 heavy rain by region, 04 national late share with strike days |
| `05_supply_and_demand` | train supply vs train use and car use, by region | 01 supply, use and car use |

To reproduce from scratch, the TrainStats archive is already included at `datasets/raw/trainstats_2025.tar.zst`. Run the scripts in `scripts/` that download the external data (if the files in `datasets/external/` are missing), then run the notebooks in order. Notebook 01 extracts the archive when needed. Python 3.10+; see Setup below.


## Setup
```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
or with conda: `conda env create -f environment.yml && conda activate rail2025` (also installs `zstd`). With pip, install the `zstd` command separately (e.g. `sudo apt install zstd`) to extract the archive. Python 3.10+.

## What the data can and cannot say
- **TrainStats covers the network served by Trenitalia** (its own ReadMe): Italo and other operators are not in the data, nor metros and private railways (EAV, Ferrotramviaria, Appulo Lucane, FSE). There is **no operator field**, so no comparison between companies.
- **No passengers per day** exist in open data: the weekly analysis counts trains. The only passenger figure is the Eurostat annual total (844 million in 2025).
- **No cause per delay** in 2025: causes come from the text of the RFI/Trenitalia notices (counts of announcements, not minutes). Strike days are read from the dates written in the notices.
- No station of Aosta Valley is in the data (shown as "no data"). Delays on Trenord lines outside RFI are incomplete according to TrainStats.
- RFI network km are as of 30 June 2026, the closest available. The network-length chart adds Ferrovienord’s 336 km to Lombardy; other non-RFI networks are not yet inventoried, so it is not a complete national network total.

## Definitions
- *Train* = one scheduled run on one date; *operated* = not cancelled (63,090 cancelled, 2.13%).
- Service groups: Regional = `REG, MET, IR, DIR`; InterCity = `IC, ICN, EC, EN, EXP`; Frecce = `fr`. `MET` is described as “MET MEtropolitan” and grouped as Regional; `EXP` is grouped as InterCity by judgement. `NCL` and blank/null categories are Unclassified.
- Day type: working day (Mon-Fri, not a holiday; 251 days), Saturday (51), Sunday/holiday (63, with the 12 national holidays of 2025).
- Delay: minutes at the first (departure) or last (arrival) recorded stop; early trains count as 0; values below -30 or above 720 minutes dropped. *Late* = 5+ minutes (a departure delay of exactly 1 minute is the normal case in this data).
- Region of a train = region of its scheduled origin station, from `datasets/external/station_regions_2025.csv` (Figshare coordinates + point in polygon, Nominatim geocoding checked against neighbouring stops, about ten manual fixes; `Vievola` is treated as foreign). `BAZZANO` is the name of two stations (Emilia-Romagna, Abruzzo): only the more frequent is used.

## Main results
- 94.8% of the operated trains are regional, 3.1% Frecce, 2.1% InterCity. Regional trains fall 14% on Saturdays and 39% on Sundays/holidays; Frecce -10% / -8%; InterCity +3%.
- About 12 trains out of 100 leave 5+ minutes late; the most frequent departure delay is 1 minute. 20% of the train runs and 16% of the routes produce 80% of the delay minutes; by day the delay is spread out.
- Regional trains that leave late recover time (e.g. 11 -> 5 minutes on trips over 4 hours); Frecce lose time (13 -> 17).
- Heavy rain (20+ mm/day) adds about 2.4 trains out of 100 leaving late and 2.3 cancelled; wind and heat have almost no effect. The 10 worst national days for late departures are all national strike days (15.2% of trains late on strike days vs 11.5% otherwise).
- Where there are more trains per resident, more people commute by train (rank correlation 0.69); the regions with most car commuters and least train service are Molise, Calabria, Basilicata, Puglia, Veneto and Sicily.

## Notes
- Some charts were edited by hand after being generated (06 map, 09 boxplot, flow-map colours, international chart): edit the notebook cells in place instead of regenerating them from scripts.
