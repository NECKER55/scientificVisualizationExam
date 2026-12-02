"""Region and municipality boundaries from openpolis (https://github.com/openpolis/geojson-italy).
Outputs: datasets/external/regions.geojson, datasets/external/municipalities.geojson"""
import urllib.request
from pathlib import Path
EXT = Path(__file__).resolve().parents[1] / "datasets/external"
BASE = "https://raw.githubusercontent.com/openpolis/geojson-italy/master/geojson/"
for src, dst in (("limits_IT_regions.geojson", "regions.geojson"), ("limits_IT_municipalities.geojson", "municipalities.geojson")):
    urllib.request.urlretrieve(BASE + src, EXT / dst); print("saved", dst)
