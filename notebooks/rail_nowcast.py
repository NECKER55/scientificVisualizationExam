"""Shared helpers for notebook 06 (nowcasting): turn one daily TrainStats JSON into 'observation' rows.

An observation is the state of a train right after it left stop k:
    "the train is at stop k with these delays so far -> what delay will it have at its last stop?"
A train with n stops yields n-1 observations (k = 0 .. n-2), so trains of different length simply
contribute a different NUMBER of rows; every row has the same fixed set of columns.
"""
import json
import math
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

FRECCIA_SUBCATEGORIES = {"FR", "FB", "FA"}
DELAY_MIN, DELAY_MAX = -30, 720          # same plausibility window as rail2025.load_trains()
NAN = float("nan")

OBS_COLUMNS = [
    "service_date", "train_number", "category", "origin", "destination", "station",
    "n_stops", "k", "dep_ts_k", "dep_ts_0", "arr_ts_last",
    "delay_k", "delay_k1", "delay_k2", "arr_delay_k", "max_delay_so_far",
    "target",
]


def num(value):
    """Delay token -> float; 'N', 'S', 'n.d.', '' and None are 'not available' -> NaN."""
    try:
        x = float(value)
    except (TypeError, ValueError):
        return NAN
    return x if DELAY_MIN <= x <= DELAY_MAX else NAN


def is_cancelled(train):
    return (str(train.get("pr", "")).strip().casefold() == "soppresso"
            or str(train.get("rp", "")).strip().upper() == "X"
            or str(train.get("ra", "")).strip().upper() == "X")


def parse_day(path):
    """All observations of one daily file as a DataFrame (columns OBS_COLUMNS)."""
    path = Path(path)
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    day = datetime.strptime(data["giorno"], "%d/%m/%Y").date().isoformat()
    rows = []
    for train in data["treni"]:
        stops = train.get("fr") or []
        if len(stops) < 2 or is_cancelled(train):
            continue
        target = num(stops[-1].get("ra"))                 # delay at the last stop = what we want to predict
        if math.isnan(target):
            continue
        sub = train.get("sub")
        category = "fr" if sub in FRECCIA_SUBCATEGORIES else train.get("c", "")
        origin = train.get("oo") or train.get("p") or stops[0].get("n")
        destination = train.get("od") or train.get("a") or stops[-1].get("n")
        n = len(stops)
        dep_ts_0 = stops[0].get("op") or 0
        arr_ts_last = stops[-1].get("oa") or 0
        if not dep_ts_0 or not arr_ts_last:
            continue
        # delay at each stop: the departure delay (rp); at the first stop 'ra' is N and at the last 'rp' is N
        dep_delay = [num(s.get("rp")) for s in stops]
        arr_delay = [num(s.get("ra")) for s in stops]
        run_max = -1e9
        for k in range(n - 1):                            # last stop excluded: nothing left to predict
            d = dep_delay[k]
            if math.isnan(d):
                d = arr_delay[k]                          # fallback: the train was seen arriving but not leaving
            if math.isnan(d):
                continue
            run_max = max(run_max, d)
            dep_ts_k = stops[k].get("op") or stops[k].get("oa") or 0
            if not dep_ts_k:
                continue
            rows.append((
                day, train.get("n"), category, origin, destination, stops[k].get("n"),
                n, k, dep_ts_k, dep_ts_0, arr_ts_last,
                d,
                dep_delay[k - 1] if k >= 1 else NAN,
                dep_delay[k - 2] if k >= 2 else NAN,
                arr_delay[k],
                run_max,
                target,
            ))
    df = pd.DataFrame(rows, columns=OBS_COLUMNS)
    for c in ("n_stops", "k"):
        df[c] = df[c].astype("int16")
    for c in ("delay_k", "delay_k1", "delay_k2", "arr_delay_k", "max_delay_so_far", "target"):
        df[c] = df[c].astype("float32")
    for c in ("dep_ts_k", "dep_ts_0", "arr_ts_last"):
        df[c] = df[c].astype("int64")
    return df


def process_file(args):
    """Worker: parse one JSON file and write data/<out_dir>/<date>.parquet. Returns (name, n_rows)."""
    path, out_dir = args
    out = Path(out_dir) / (Path(path).stem + ".parquet")
    if out.exists():
        return Path(path).name, -1
    df = parse_day(path)
    df.to_parquet(out, index=False)
    return Path(path).name, len(df)
