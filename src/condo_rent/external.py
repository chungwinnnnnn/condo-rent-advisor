"""Secondary data: DOSM rent price index, used to bring March 2023 listing rents to today's level.

Source: DOSM monthly CPI by subclass (cpi_5d), subclass 04110 "Actual rentals paid by tenants"
(label confirmed in DOSM's MCOICOP dictionary). National series, base 2010 = 100.
Why it fits: it measures how rents changed between the listing date and the decision date.
Limits: national (not Klang Valley), and it tracks rents paid, not asking rents.
"""
from __future__ import annotations

import pandas as pd

CPI_URL = "https://storage.dosm.gov.my/cpi/cpi_5d.parquet"
RENT_SUBCLASS = "04110"
LISTING_MONTH = "2023-03-01"


def rent_index(url: str = CPI_URL) -> pd.Series:
    c = pd.read_parquet(url)
    c["date"] = pd.to_datetime(c["date"])  # stored as date objects; compare as timestamps
    return c[c["subclass"] == RENT_SUBCLASS].set_index("date")["index"].sort_index()


def uplift_since_listing(idx: pd.Series | None = None) -> tuple[float, pd.Timestamp]:
    """Return (factor, latest month): multiply a March 2023 rent by factor to get today's level."""
    idx = rent_index() if idx is None else idx
    return float(idx.iloc[-1] / idx.loc[LISTING_MONTH]), idx.index[-1]


if __name__ == "__main__":
    f, when = uplift_since_listing()
    print(f"Rent index change Mar 2023 -> {when:%b %Y}: {f - 1:+.1%}")
