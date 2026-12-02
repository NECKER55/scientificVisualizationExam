"""Station names, coordinates and ViaggiaTreno region id from the 'Italian Railway Network Dataset'
(Scientific Data 2025, CC BY 4.0, https://doi.org/10.6084/m9.figshare.28891607).
Output: datasets/external/station_mapping_inputs/figshare_train_station_locations.csv (cp1252 encoding)"""
import urllib.request
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "datasets/external/station_mapping_inputs/figshare_train_station_locations.csv"
urllib.request.urlretrieve("https://ndownloader.figshare.com/files/59236802", OUT); print("saved", OUT.name)
