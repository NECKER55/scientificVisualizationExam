"""Extract the RFI / Trenitalia service notices (avvisiRFI, avvisiTI) from the daily TrainStats JSON files of 2025.
Output: datasets/processed_2025/service_notices_2025.csv (one row per notice per day)."""
import csv, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "scripts/work/extract/trainstats"
OUT = ROOT / "datasets/processed_2025/service_notices_2025.csv"
clean = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()
with OUT.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["service_date", "source", "published", "title", "body"])
    for p in sorted(RAW.glob("dati_2025_*.json")):
        d = json.load(p.open(encoding="utf-8"))
        day = p.stem.replace("dati_", "").replace("_", "-")
        for key, src in (("avvisiRFI", "RFI"), ("avvisiTI", "Trenitalia")):
            for a in d.get(key) or []:
                w.writerow([day, src, clean(a.get("data")), clean(a.get("titolo")), clean(a.get("corpo"))])
print("done")
