"""Load and clean the mudah.my rental listings (Kaggle, March 2023).

Every cleaning rule is listed in RULES so the proposal can quote it, and
clean() returns a log of how many rows each step removed.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "mudah-apartment-kl-selangor.csv"

RULES = {
    "rent_range": (300, 15_000),        # RM/month; outside = placeholder or typo
    "size_range": (200, 5_000),         # sq ft
    "rent_psf_range": (0.5, 10.0),      # RM per sq ft per month
    "rooms_max": 8,
}

FURNISH_ORDER = ["Not Furnished", "Partially Furnished", "Fully Furnished"]


def _num(s: pd.Series) -> pd.Series:
    """'RM 1 800 per month' -> 1800.0 ; '850 sq.ft.' -> 850.0

    Spaces are thousands separators, so remove them first, then take the first number.
    (v1 stripped every non-digit except '.', which turned '850 sq.ft.' into '850..' -> NaN
    and dropped every row. See docs/agent_mistakes_log.md #1.)
    """
    txt = s.astype(str).str.replace(" ", "", regex=False)
    return pd.to_numeric(txt.str.extract(r"(\d+(?:\.\d+)?)", expand=False), errors="coerce")


def load_raw(path: Path = RAW) -> pd.DataFrame:
    return pd.read_csv(path)


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, list[tuple[str, int]]]:
    log: list[tuple[str, int]] = [("raw rows", len(df))]
    d = df.copy()

    d["rent"] = _num(d["monthly_rent"])
    d["size_sqft"] = _num(d["size"])
    d["rooms"] = pd.to_numeric(d["rooms"].replace("More than 10", 11), errors="coerce")
    d["area"] = d["location"].str.split(" - ", n=1).str[1].str.strip()
    d["prop_name"] = d["prop_name"].str.strip()
    # One building can be spelled several ways ("BSP 21" / "BSP21", "Canopy Hill" / "Canopy hill"). Treat them as one
    # building, so a building cannot sit in both the learning and test data under two names (mistakes log #28).
    key = d["prop_name"].fillna("").str.lower().str.replace("residensi", "residence").str.replace("@", "at") \
        .str.replace(r"[^a-z0-9]", "", regex=True)
    canon = d.groupby(key)["prop_name"].agg(lambda s: s.value_counts().index[0] if s.notna().any() else None)
    d["prop_name"] = key.map(canon).where(d["prop_name"].notna())
    # Area: 77 listings carry a number instead of an area ("Selangor - 389"), and a building's listings can name
    # different areas. A building stands in one place, so give every listing its building's most common real area
    # (mistakes log #31). Listings whose building has no real area are dropped below as "missing area".
    d.loc[d["area"].str.fullmatch(r"\d+", na=False), "area"] = np.nan
    mode_area = d.dropna(subset=["prop_name", "area"]).groupby("prop_name")["area"].agg(lambda s: s.value_counts().index[0])
    d["area"] = d["prop_name"].map(mode_area).fillna(d["area"])

    def drop(mask: pd.Series, why: str) -> None:
        nonlocal d
        n = int(mask.sum())
        d = d[~mask]
        log.append((why, -n))

    drop(d["rent"].isna() | d["size_sqft"].isna() | d["furnished"].isna()
         | d["prop_name"].isna() | d["area"].isna(), "missing rent/size/furnishing/building/area")
    lo, hi = RULES["rent_range"]
    drop(~d["rent"].between(lo, hi), f"rent outside RM {lo}-{hi}")
    lo, hi = RULES["size_range"]
    drop(~d["size_sqft"].between(lo, hi), f"size outside {lo}-{hi} sq ft")
    d["rent_psf"] = d["rent"] / d["size_sqft"]
    lo, hi = RULES["rent_psf_range"]
    drop(~d["rent_psf"].between(lo, hi), f"rent per sq ft outside RM {lo}-{hi}")
    drop(d["rooms"].isna() | (d["rooms"] > RULES["rooms_max"]), "rooms missing or > 8")

    # Duplicates: same ad id; then same unit re-posted (same building, rent, size, rooms, furnishing).
    drop(d.duplicated("ads_id"), "duplicate ad id")
    unit_key = ["prop_name", "rent", "size_sqft", "rooms", "bathroom", "furnished"]
    drop(d.duplicated(unit_key), "same unit re-posted (identical building/rent/size/rooms/baths/furnishing)")

    # Feature flags from free text
    add = d["additional_facilities"].fillna("")
    d["has_aircon"] = add.str.contains("Air-Cond").astype(int)
    d["has_washer"] = add.str.contains("Washing Machine").astype(int)
    d["near_rail"] = add.str.contains("Near KTM/LRT").astype(int)
    d["cooking_ok"] = add.str.contains("Cooking Allowed").astype(int)
    fac = d["facilities"].fillna("")
    for f in ["Swimming Pool", "Gymnasium", "Security", "Minimart", "Playground"]:
        d["fac_" + f.lower().replace(" ", "_")] = fac.str.contains(f).astype(int)
    d["furnished"] = pd.Categorical(d["furnished"], FURNISH_ORDER, ordered=True)

    log.append(("clean rows", len(d)))
    return d.reset_index(drop=True), log
