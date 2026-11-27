"""Data loading and the calculations behind every number shown in the dashboard."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ---------------------------------------------------------------- loading
@st.cache_data
def load_inpc() -> pd.DataFrame:
    """INPC general, monthly. Keeps 2019 so 2020 has monthly and annual variations."""
    df = pd.read_csv(DATA / "inpc_general_mensual.csv", parse_dates=["fecha"]).sort_values("fecha")
    df = df.rename(columns={"fecha": "date", "indice": "cpi"})
    df["var_m"] = df["cpi"].pct_change() * 100
    df["var_a"] = df["cpi"].pct_change(12) * 100
    df["period"] = df["date"].dt.year.astype(str) + " Q" + df["date"].dt.quarter.astype(str)
    return df.reset_index(drop=True)


@st.cache_data
def load_cpi_quarterly() -> pd.DataFrame:
    m = load_inpc()
    q = m.groupby("period", as_index=False).agg(cpi=("cpi", "mean"), date=("date", "min"))
    q["date"] = q["date"].dt.to_period("Q").dt.start_time
    return q


@st.cache_data
def load_shf_series() -> pd.DataFrame:
    return pd.read_csv(DATA / "shf_series.csv", parse_dates=["date"])


@st.cache_data
def load_shf_states() -> pd.DataFrame:
    return pd.read_csv(DATA / "shf_states.csv", parse_dates=["date"])


@st.cache_data
def load_shf_munis() -> pd.DataFrame:
    return pd.read_csv(DATA / "shf_municipalities.csv", parse_dates=["date"])


@st.cache_data
def load_income_states() -> pd.DataFrame:
    return pd.read_csv(DATA / "income_states.csv")


@st.cache_data
def load_income_segments() -> pd.DataFrame:
    return pd.read_csv(DATA / "income_segments.csv")


@st.cache_data
def load_rent() -> pd.DataFrame:
    return pd.read_csv(DATA / "rent_2018_cities.csv")


@st.cache_data
def load_geojson() -> dict:
    return json.loads((DATA / "mexico_states.geojson").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- calculations
def pct(a: float, b: float) -> float:
    """Percent change from a to b."""
    return (b / a - 1) * 100


def period_start_month(period: str) -> pd.Timestamp:
    year, q = period.split(" Q")
    return pd.Timestamp(year=int(year), month=(int(q) - 1) * 3 + 1, day=1)


def yearly_inflation(inpc: pd.DataFrame) -> pd.DataFrame:
    """December vs previous December; the current year is flagged as partial."""
    rows = []
    last = inpc.iloc[-1]["date"]
    for year in range(2020, last.year + 1):
        prev = inpc.loc[inpc["date"] == pd.Timestamp(year - 1, 12, 1), "cpi"]
        cur = inpc[inpc["date"].dt.year == year].iloc[-1]
        if prev.empty:
            continue
        rows.append({"year": year, "pct": pct(prev.iloc[0], cur["cpi"]),
                     "partial": cur["date"].month != 12, "last_month": MONTHS[cur["date"].month - 1]})
    return pd.DataFrame(rows)


def housing_vs_cpi(shf_nat: pd.DataFrame, cpi_q: pd.DataFrame, start: str) -> pd.DataFrame:
    """Both series rebased to 100 at `start`, one row per quarter."""
    d = shf_nat.merge(cpi_q[["period", "cpi"]], on="period", how="inner").sort_values("date")
    d = d[d["date"] >= period_start_month(start)].reset_index(drop=True)
    d["housing100"] = d["index"] / d["index"].iloc[0] * 100
    d["cpi100"] = d["cpi"] / d["cpi"].iloc[0] * 100
    return d


def growth_table(df: pd.DataFrame, key: str, start: str, end: str) -> pd.DataFrame:
    """Growth (%) of the housing index between two periods for each group in `key`."""
    p = df.pivot_table(index=key, columns="period", values="index")
    out = pd.DataFrame({key: p.index, "start": p[start].values, "end": p[end].values})
    out["growth"] = (out["end"] / out["start"] - 1) * 100
    return out.sort_values("growth", ascending=False).reset_index(drop=True)


def state_yoy_matrix(shf_states: pd.DataFrame, q: int, years: list[int]) -> pd.DataFrame:
    """Year-over-year growth of the same quarter, state x year."""
    p = shf_states[shf_states["quarter"] == q].pivot_table(index="state", columns="year", values="index")
    yoy = (p.pct_change(axis=1) * 100)[years]
    return yoy


def mercator_y(lat):
    """Web-Mercator y in degrees, so lon (deg) and the result share the same scale (equal aspect)."""
    return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(np.asarray(lat, dtype=float)) / 2)))


@st.cache_data
def load_geo_polygons() -> dict:
    """state -> {x, y (None-separated rings, projected), cx, cy (label anchor)} drawn with plain scatter traces,
    so the map needs no internet, no map tiles and no topojson download."""
    gj = load_geojson()
    out = {}
    for f in gj["features"]:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        xs, ys = [], []
        for poly in polys:
            ring = poly[0]
            xs += [c[0] for c in ring] + [None]
            ys += list(mercator_y([c[1] for c in ring])) + [None]
        big = max((p[0] for p in polys), key=len)
        lons, lats = [c[0] for c in big], [c[1] for c in big]
        out[f["properties"]["name"]] = {
            "x": xs, "y": [None if v is None else float(v) for v in ys],
            "cx": (min(lons) + max(lons)) / 2, "cy": float(mercator_y((min(lats) + max(lats)) / 2)),
        }
    return out


def trend_line(x: pd.Series, y: pd.Series):
    """Least-squares line and Pearson r (numpy only)."""
    slope, intercept = np.polyfit(x, y, 1)
    r = float(np.corrcoef(x, y)[0, 1])
    xs = np.array([x.min(), x.max()])
    return xs, slope * xs + intercept, r


def money(v: float, dec: int = 0) -> str:
    return f"${v:,.{dec}f}"
