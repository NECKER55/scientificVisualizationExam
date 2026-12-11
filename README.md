# Italian passenger rail system, 2025

Analysis of the 2025 Italian passenger rail service: quality of service,
analysis of disruption, region comparisons and demand analysis. 

## Data

The main dataset is [TrainStats](https://trainstats.altervista.org/readme.php)
(`datasets/raw/trainstats_2025.tar.zst`) which is an unofficial archive of the
official Trenitalia's endpoint ViaggioTreno which provides data about each
scheduled train ran by Trenitalia, Trenord and Tper.  The most important
operators missing are Ferrovie del sud est, Ferrovie Emilia Romagna, EAV and
Italo.

>*NOTE*: Aosta Valley data are missing as the rail service is suspended since
>2024.

## Structure

```
notebooks/   the 5 notebooks + rail2025.py (shared helpers: paths, style, loaders, choropleth)
datasets/    raw/ (TrainStats archive), processed/ (tables built by notebook 01), external/ (open data); see datasets/README.md
scripts/     download and build scripts for the external data (each dataset in datasets/external says which one)
figures/     charts, one folder per notebook
```

>*NOTE*: Some charts were edited by hand after being generated (06 map, 09
>boxplot, flow-map colours, international chart): edit the notebook cells in
>place instead of regenerating them from scripts.

## Usage

Run the following to download the dependencies

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
or with conda: `conda env create -f environment.yml && conda activate rail2025`
(also installs `zstd`). With pip, install the `zstd` command separately (e.g.
`sudo apt install zstd`) to extract the archive. Python 3.10+.

Run the scripts in `scripts/` that download the external data (if the files in
`datasets/external/` are missing), then run the notebooks in order. Notebook 01
extracts the archive when needed.

>*NOTE*: The TrainStats archive is already included at
>`datasets/raw/trainstats_2025.tar.zst` and is extracted by the data processing
>notebook `notebooks/01_data_processing.ipynb`.

Finally run each notebook in `notebooks/` in order.

## Definitions

- *Train* = one scheduled run on one date; *operated* = not cancelled (63,090 cancelled, 2.13%).
- Service groups: Regional = `REG, MET, IR, DIR`; InterCity = `IC, ICN, EC, EN,
  EXP`; Frecce = `fr`. `NCL` and blank/null categories are Unclassified.
- Day type: working day is Mon-Fri when not an holiday; Saturday; Sunday/holiday
  including 12 national holidays of 2025.
- Delay: minutes at the first (departure) or last (arrival) recorded stop; early trains count as 0; values below -30 or above 720 minutes dropped. *Late* = 5+ minutes (a departure delay of exactly 1 minute is the normal case in this data).
- Region of a train = region of its scheduled origin station, from `datasets/external/station_regions_2025.csv` (Figshare coordinates + point in polygon, Nominatim geocoding checked against neighbouring stops, about ten manual fixes; `Vievola` is treated as foreign). `BAZZANO` is the name of two stations (Emilia-Romagna, Abruzzo): only the more frequent is used.

## Main results

- 94.8% of the operated trains are regional, 3.1% Frecce, 2.1% InterCity. Regional trains fall 14% on Saturdays and 39% on Sundays/holidays; Frecce -10% / -8%; InterCity +3%.
- About 12 trains out of 100 leave 5+ minutes late; the most frequent departure delay is 1 minute. 20% of the train runs and 16% of the routes produce 80% of the delay minutes; by day the delay is spread out.
- Regional trains that leave late recover time (e.g. 11 -> 5 minutes on trips over 4 hours); Frecce lose time (13 -> 17).
- Heavy rain (20+ mm/day) adds about 2.4 trains out of 100 leaving late and 2.3 cancelled; wind and heat have almost no effect. The 10 worst national days for late departures are all national strike days (15.2% of trains late on strike days vs 11.5% otherwise).
- Where there are more trains per resident, more people commute by train (rank correlation 0.69); the regions with most car commuters and least train service are Molise, Calabria, Basilicata, Puglia, Veneto and Sicily.
