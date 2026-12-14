"""Shared helpers for the 2025 notebooks: paths, style, train-level table with delays, choropleth."""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
PROC, EXT = ROOT / "datasets/processed", ROOT / "datasets/external"
FIG_ROOT = ROOT / "figures"
# current figure folder, set per notebook with set_fig_dir()
FIG = FIG_ROOT

BLUE, ORANGE, AQUA, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#8d8c86"
GROUP_COLORS = {"Regional": BLUE, "InterCity": ORANGE,
                "Frecce": AQUA, "Unclassified": GREY}
INK, INK2 = "#0b0b0b", "#52514e"
GROUPS = ["Regional", "InterCity", "Frecce"]
GROUP = {"REG": "Regional", "MET": "Regional", "IR": "Regional", "DIR": "Regional",
         "IC": "InterCity", "ICN": "InterCity", "EC": "InterCity", "EN": "InterCity", "EXP": "InterCity", "fr": "Frecce"}
EN = {"Piemonte": "Piedmont", "Valle d'Aosta/Vallée d'Aoste": "Aosta Valley", "Lombardia": "Lombardy", "Trentino-Alto Adige/Südtirol": "Trentino-Alto Adige",
      "Toscana": "Tuscany", "Puglia": "Apulia", "Sicilia": "Sicily", "Sardegna": "Sardinia"}
thousands = FuncFormatter(lambda v, _: f"{v:,.0f}")


def setup_style():
    plt.rcParams.update({"figure.dpi": 130, "savefig.dpi": 200, "font.size": 10, "axes.edgecolor": "#b9b8b2", "axes.labelcolor": INK2,
                         "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "axes.axisbelow": True, "grid.color": "#e6e5e0", "grid.linewidth": .8, "axes.titleweight": "bold",
                         "axes.titlesize": 12, "axes.titlelocation": "left", "legend.frameon": False})


def set_fig_dir(name):
    """Figures of a notebook go to figures/<name>/ ."""
    global FIG
    FIG = FIG_ROOT / name
    FIG.mkdir(parents=True, exist_ok=True)


def save(fig, name):
    fig.savefig(FIG / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.show()


def delay_table():
    """Per train: delay (min) at the first recorded stop (departure) and at the last recorded stop (arrival). Cached as parquet."""
    cache = PROC / "train_delays_2025.parquet"
    if cache.exists():
        return pd.read_parquet(cache)
    parts = []
    for ch in pd.read_csv(PROC / "train_stops.csv", usecols=["train_id", "stop_sequence", "departure_delay_min", "arrival_delay_min"], chunksize=3_000_000, dtype=str):
        g = ch.groupby("train_id", sort=False)
        parts.append(pd.DataFrame({"first_dep": g.departure_delay_min.first(
        ), "last_arr": g.arrival_delay_min.last(), "n_stops": g.stop_sequence.size()}))
    x = pd.concat(parts)
    g = x.groupby(level=0, sort=False)
    tab = pd.DataFrame({"first_dep": g.first_dep.first(
    ), "last_arr": g.last_arr.last(), "n_stops": g.n_stops.sum()})
    tab.index = tab.index.astype(int)
    tab.index.name = "train_id"
    for c in ("first_dep", "last_arr"):       # 'N', 'S', 'null' -> NaN
        tab[c] = pd.to_numeric(tab[c], errors="coerce")
    tab.to_parquet(cache)
    return tab


def load_trains():
    """One row per train run with group, regions, schedule, delays (implausible values < -30 or > 720 min set to NaN)."""
    t = pd.read_csv(PROC / "trains.csv", encoding="utf-8-sig",
                    usecols=["train_id", "train_number", "service_date", "service_category", "is_cancelled", "origin_stop_id", "destination_stop_id",
                             "departure_timestamp_s", "arrival_timestamp_s", "foreign_departure_stop_id", "foreign_arrival_stop_id"])
    t["service_date"] = pd.to_datetime(t.service_date)
    t["group"] = t.service_category.map(GROUP).fillna("Unclassified")
    sr = pd.read_csv(EXT / "station_regions_2025.csv")
    reg_of, name_of = sr.set_index(
        "stop_id").region, sr.set_index("stop_id").station_name
    t["origin_region"], t["dest_region"] = t.origin_stop_id.map(
        reg_of), t.destination_stop_id.map(reg_of)
    t["origin_name"], t["dest_name"] = t.origin_stop_id.map(
        name_of), t.destination_stop_id.map(name_of)
    tab = delay_table().reset_index()
    t = t.merge(tab, on="train_id", how="left")
    for c in ("first_dep", "last_arr"):
        t[c] = t[c].where(t[c].between(-30, 720))
    dep = pd.to_datetime(t.departure_timestamp_s, unit="s",
                         utc=True).dt.tz_convert("Europe/Rome")
    t["hour"], t["weekday"], t["month"] = dep.dt.hour, dep.dt.dayofweek, t.service_date.dt.month
    t["duration_min"] = (t.arrival_timestamp_s - t.departure_timestamp_s) / 60
    return t


def load_geo():
    geo = gpd.read_file(EXT / "regions.geojson")
    geo["region"] = geo.reg_name.map(lambda n: EN.get(n, n))
    return geo.to_crs(32632)


_GEO = None


def choropleth(ax, *args, vmin=None, vmax=None, label=None):
    """choropleth(ax, geo, series, cmap, title, fmt) or, with the default region boundaries, choropleth(ax, series, cmap, title, fmt)."""
    global _GEO
    if isinstance(args[0], gpd.GeoDataFrame):
        geo, series, cmap, title, fmt = args
    else:
        if _GEO is None:
            _GEO = load_geo()
        geo = _GEO
        series, cmap, title, fmt = args
    g = geo.merge(series.rename("v"), left_on="region",
                  right_index=True, how="left")
    g.plot(column="v", cmap=cmap, ax=ax, edgecolor="white", linewidth=.8,
           vmin=vmin, vmax=vmax, missing_kwds={"color": "#e6e5e0"})
    lo, hi = (vmin if vmin is not None else g.v.min()
              ), (vmax if vmax is not None else g.v.max())
    OUTSIDE = {"Liguria": (-10, -60)}
    for _, r in g.iterrows():
        c = r.geometry.representative_point()
        v = r.v
        if pd.isna(v):
            continue
        if r.region in OUTSIDE:
            ax.annotate(fmt(v), (c.x, c.y), xytext=OUTSIDE[r.region], textcoords="offset points", ha="center", va="center", fontsize=9, fontweight="bold",
                        color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=.8))
        else:
            ax.annotate(fmt(v), (c.x, c.y), ha="center", va="center",
                        fontsize=7.5, color="white" if (v - lo) / (hi - lo) > .55 else INK)
    for _, r in g[g.v.isna()].iterrows():
        c = r.geometry.representative_point()
        ax.annotate("0 trains", (c.x, c.y), xytext=(-60, 25), textcoords="offset points",
                    fontsize=8, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=.6))
    sm = mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(lo, hi), cmap=cmap)
    cb = plt.colorbar(sm, ax=ax, shrink=.6, pad=.01)
    cb.outline.set_visible(False)
    if label:
        cb.set_label(label)
    ax.set_axis_off()
    ax.set_title(title)
