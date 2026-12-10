"""Checks that need only the Kaggle listings (no AirROI data): brief sanity medians, F2 unit types, F3 place names and
building keys, Cheras/Kajang counts. Run: python notebooks/15_listing_checks.py (10 Dec 2026)."""
from pathlib import Path
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd
from condo_rent.models import d
from condo_rent.clean import strata_type_ok, building_key, area_only_name
print("clean rows", len(d), "| buildings", d.prop_name.nunique())
print("median rent by furnishing:\n", d.groupby("fur").rent.median().to_string())
ok = strata_type_ok(d.property_type)
print("\nF2 property types (kept=True):"); print(d.assign(ok=ok).groupby(["ok","property_type"],dropna=False).size().to_string())
ao = area_only_name(d.prop_name, d.area.unique())
print("\nF3 place-name listings:", ao.sum()); print(d[ao].prop_name.value_counts().head(15).to_string())
d["bkey"]=d.prop_name.map(building_key)
print("\nF3 building names", d.prop_name.nunique(), "-> keys", d.bkey.nunique())
m=d.groupby("bkey").prop_name.nunique(); print("keys merging >1 name:", (m>1).sum())
print(d[d.bkey.isin(m[m>1].index)].groupby("bkey").prop_name.unique().head(12).to_string())
ow=d.owner_area
print("\nCheras/Kajang listings", ow.sum(), "| after F2", (ow&ok).sum(), "| buildings", d[ow].bkey.nunique())
print(d[ow].area.value_counts().to_string())
print("\nall areas, listings after F2 and place-name filter:", (ok&~ao).sum())

# for the deck (reports/slides/build_deck_v3.py)
import json
out = {"clean": int(len(d)), "ck_listings": int(ow.sum()), "ck_strata": int((ow & ok).sum()),
       "ck_buildings": int(d[ow & ok].bkey.nunique()), "f2_dropped": int((~ok).sum()), "place_names": int(ao.sum())}
(Path(__file__).resolve().parents[1] / "reports" / "listing_checks.json").write_text(json.dumps(out, indent=1))
print(out)
