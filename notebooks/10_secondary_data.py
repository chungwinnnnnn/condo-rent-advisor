"""Secondary data for the arbitrage screen: Airbnb demand by market (AirROI) and the area-to-market map.

Decided at checkpoint 1 (docs/ideation/arbitrage/checkpoint_1.md, Option D plus improvements).
  S1  Build the market table from the AirROI pages read by hand (data/external/airroi_batch*.jsonl, never committed).
  S2  Checks on the copied figures: page status, percentile order, implied booked nights and open days,
      monthly table vs annual figure, blind re-copy of 5 markets (if the re-copy file exists), KL vs city band.
  S3  Map each of our areas to a market: exact name -> nearest town market <= 8 km (same state) -> nearest council
      market <= 8 km -> "estimated" (Stage C). KL areas use the KL city market, except Cheras and Ampang, which
      have their own Kuala Lumpur pages.
  S4  Counts by mapping rule, Cheras and Kajang separately (CLAUDE.md rule 9); the 30 busiest areas for a hand check.

Terms (Sean, 9 Dec): private, non-profit educational use. The copied figures stay in data/external/ and are never
committed; the report and tool show derived figures, cited "source: AirROI, accessed Dec 2026".

Run from repo root:  python notebooks/10_secondary_data.py
  -> data/external/airbnb_markets.csv, data/external/area_to_market.csv (private), reports/secondary_data.md
Seed 42 for the blind re-copy sample.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.clean import clean, load_raw  # noqa: E402

EXT = ROOT / "data" / "external"
SEED = 42
MAX_KM = 8.0
KLCC = (3.1579, 101.7116)
out = []


def say(*a):
    s = "\n".join(str(x) for x in a); print(s, flush=True); out.append(s)


def km(lat1, lon1, lat2, lon2):
    """Great-circle distance in km."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dl, dp = np.radians(lon2 - lon1), p2 - p1
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


# ---------------------------------------------------------------- S1 market table
rows = [json.loads(l) for f in sorted(EXT.glob("airroi_batch*.jsonl")) for l in f.read_text().splitlines() if l.strip()]
raw = pd.DataFrame(rows)
raw["state"] = np.where(raw["url"].str.contains("wilayah-persekutuan|/malaysia/kuala-lumpur"), "Kuala Lumpur", "Selangor")
raw["page_status"] = np.select(
    [raw["http_status"] != 200, raw["avg_annual_revenue_rm"].isna()], ["no page (404)", "no figures"], "ok")
raw["kind"] = np.where(raw["market"].str.contains("Council|Municipal"), "council",
                       np.where(raw["market"].eq("Kuala Lumpur"), "city", "town"))

say("# Secondary data: Airbnb demand by market (AirROI) and area-to-market map", "",
    "Source: AirROI market pages, read one at a time on 9 Dec 2026 (private educational use; copies not committed).",
    "Figures shown here are derived or headline figures, cited \"source: AirROI, accessed Dec 2026\".", "",
    "## S1 Pages read", "",
    f"- Pages read: {len(raw)}; usable: {(raw.page_status == 'ok').sum()}; "
    f"no page: {', '.join(raw.loc[raw.page_status != 'ok', 'market'])}",
    f"- Pages read in full (not cut off): {int(raw.loc[raw.page_status == 'ok', 'verbatim'].sum())} of "
    f"{(raw.page_status == 'ok').sum()}; the rest were cut off and only figures from the page text were kept.",
    f"- Data windows: {raw.loc[raw.page_status == 'ok', 'updated_date'].value_counts().to_dict()}")

m = raw[raw.page_status == "ok"].copy()
# Monthly table: 12 values per market; index each by calendar month for seasonality.
mon = pd.DataFrame([{pd.to_datetime(k).month: v for k, v in d.items()} for d in m["monthly_revenue_rm"]], index=m.index)
mon = mon.reindex(columns=range(1, 13))
m["month_mean_rm"] = mon.mean(axis=1)
m["slow_month_share"] = mon.min(axis=1) / m["month_mean_rm"]
for c in range(1, 13):
    m[f"season_{c:02d}"] = mon[c] / m["month_mean_rm"]
m["annual_per_month_rm"] = m["avg_annual_revenue_rm"] / 12
m["booked_nights"] = m["avg_annual_revenue_rm"] / m["adr_rm"]
m["open_days"] = m["booked_nights"] / (m["occupancy_pct"] / 100)
m["bedroom_json"] = m["bedrooms"].apply(lambda b: json.dumps(b) if isinstance(b, dict) else "")
m["month_json"] = m["monthly_revenue_rm"].apply(json.dumps)

# Market centre points: our area centre where the name matches; otherwise a hand-set town centre (approximate).
coords = pd.read_csv(ROOT / "tool" / "area_coords.csv")
HAND = {  # (lat, lon), approximate town centres, set by hand from OpenStreetMap
    ("Kuala Lumpur", "Kuala Lumpur"): KLCC,
    ("Kuala Lumpur", "Cheras"): tuple(coords.query("area=='Cheras' & region=='Kuala Lumpur'")[["lat", "lon"]].iloc[0]),
    ("Kuala Lumpur", "Ampang"): tuple(coords.query("area=='Ampang' & region=='Kuala Lumpur'")[["lat", "lon"]].iloc[0]),
    ("Selangor", "Kajang Municipal Council"): tuple(coords.query("area=='Kajang' & region=='Selangor'")[["lat", "lon"]].iloc[0]),
    ("Selangor", "Subang Jaya City Council"): tuple(coords.query("area=='Subang Jaya' & region=='Selangor'")[["lat", "lon"]].iloc[0]),
    ("Selangor", "Selayang Municipal Council"): (3.2550, 101.6500),
    ("Selangor", "Ampang Jaya"): tuple(coords.query("area=='Ampang' & region=='Selangor'")[["lat", "lon"]].iloc[0]),
    ("Selangor", "Bandar Baru Bangi"): (2.9617, 101.7740),
    ("Selangor", "Kuala Kubu Bharu"): (3.5653, 101.6575),
    ("Selangor", "Sungai Besar"): (3.6747, 100.9866),
}
ll, src = [], []
for _, r in m.iterrows():
    hit = coords[(coords.region == r.state) & (coords.area.str.lower() == r.market.lower())]
    if (r.state, r.market) in HAND:
        ll.append(HAND[(r.state, r.market)]); src.append("hand-set")
    elif len(hit):
        ll.append(tuple(hit[["lat", "lon"]].iloc[0])); src.append("our area centre")
    else:
        ll.append((np.nan, np.nan)); src.append("missing")
m["lat"], m["lon"] = zip(*ll)
m["centre_source"] = src
m["km_to_klcc"] = km(m.lat, m.lon, *KLCC)
assert (m.centre_source != "missing").all(), m.loc[m.centre_source == "missing", "market"].tolist()

keep = ["market", "state", "kind", "url", "updated_date", "data_window", "verbatim", "active_listings", "adr_rm",
        "occupancy_pct", "avg_annual_revenue_rm", "annual_per_month_rm", "p25_month_rm", "p50_month_rm",
        "p75_month_rm", "p90_month_rm", "month_mean_rm", "slow_month_share", "entire_home_share_pct",
        "yoy_revenue_change_pct", "permit_share_pct", "booked_nights", "open_days", "lat", "lon", "centre_source",
        "km_to_klcc", "bedroom_json", "month_json"] + [f"season_{c:02d}" for c in range(1, 13)]
m = m[keep].reset_index(drop=True)
m.to_csv(EXT / "airbnb_markets.csv", index=False)
say(f"- Markets in the table: {len(m)} ({(m.kind == 'town').sum()} towns, {(m.kind == 'council').sum()} councils, "
    f"{(m.kind == 'city').sum()} city); Selangor {(m.state == 'Selangor').sum()}, Kuala Lumpur {(m.state == 'Kuala Lumpur').sum()}")

# ---------------------------------------------------------------- S2 checks
say("", "## S2 Checks on the copied figures", "")
order_ok = (m.p25_month_rm < m.p50_month_rm) & (m.p50_month_rm < m.p75_month_rm) & (m.p75_month_rm < m.p90_month_rm)
say(f"- Percentiles in order (25th < median < 75th < 90th): {order_ok.sum()} of {len(m)}"
    + ("" if order_ok.all() else f"; out of order: {', '.join(m.loc[~order_ok, 'market'])}"))
bad_days = m[(m.open_days > 366) | (m.open_days < 60)]
say(f"- Booked nights a year (annual revenue / nightly rate): {m.booked_nights.min():.0f} to {m.booked_nights.max():.0f}, "
    f"median {m.booked_nights.median():.0f}.",
    f"- Open days a year implied by occupancy (booked nights / occupancy): {m.open_days.min():.0f} to "
    f"{m.open_days.max():.0f}, median {m.open_days.median():.0f}. Outside 60-366 days: "
    + (", ".join(f"{r.market} ({r.open_days:.0f})" for r in bad_days.itertuples()) or "none") + ".",
    "  Reading: the annual figure is per listing over the days it was active, not 365 nights x occupancy. "
    "This is why the plan uses the reported revenue, not nightly rate x occupancy x 365.")
ratio = m.month_mean_rm / m.annual_per_month_rm
say(f"- Average month in the 12-month table / (annual revenue / 12): {ratio.min():.2f} to {ratio.max():.2f}, "
    f"median {ratio.median():.2f}.",
    "  The monthly table averages only listings active in that month, so it runs above annual / 12. "
    "Base case therefore uses the monthly percentiles (same basis as the monthly table), not annual / 12.",
    f"- Slow month as a share of the average month: {m.slow_month_share.min():.0%} to {m.slow_month_share.max():.0%}, "
    f"median {m.slow_month_share.median():.0%}.",
    f"- Listings showing a permit: {m.permit_share_pct.fillna(0).max():.0f}% on every page (no permit data in this market yet).",
    f"- Entire-home share: {m.entire_home_share_pct.min():.0f}% to {m.entire_home_share_pct.max():.0f}% "
    f"(lowest: {m.loc[m.entire_home_share_pct.idxmin(), 'market']}; private rooms pull its averages down).")

recheck = EXT / "airroi_recheck.jsonl"
if recheck.exists():
    rc = pd.DataFrame([json.loads(l) for l in recheck.read_text().splitlines() if l.strip()])
    rc["url"] = rc["url"].str.replace("://www.", "://", regex=False)
    rc = rc.set_index("url")  # match on the page, not the name: "Cheras" exists in both states
    cols = ["active_listings", "adr_rm", "occupancy_pct", "avg_annual_revenue_rm", "p25_month_rm", "p50_month_rm",
            "p75_month_rm", "p90_month_rm"]
    a = m.assign(url=m.url.str.replace("://www.", "://", regex=False)).set_index("url").loc[rc.index, cols].astype(float)
    b = rc[cols].astype(float)
    diff = ((a - b).abs() / a).max(axis=1)
    diff.index = rc["market"]
    say(f"- Blind re-copy of {len(rc)} markets (chosen with seed {SEED}): largest difference per market "
        + ", ".join(f"{k} {v:.1%}" for k, v in diff.items()) + f". Matching within 1%: {(diff <= 0.01).sum()} of {len(rc)}.")
else:
    pick = m.sample(5, random_state=SEED).market.tolist()
    say(f"- Blind re-copy: not yet done. Markets drawn with seed {SEED}: {', '.join(pick)}")

band = EXT / "city_band.csv"
kl = m[m.market == "Kuala Lumpur"].iloc[0]
if band.exists():
    cb = pd.read_csv(band)
    say("- KL city market vs other published KL figures (occupancy %, nightly rate RM):",
        f"  AirROI: {kl.occupancy_pct:.0f}%, RM {kl.adr_rm:.0f}; "
        + "; ".join(f"{r.source}: {r.occupancy_pct if pd.notna(r.occupancy_pct) else 'n/a'}%, "
                    f"RM {r.adr_rm if pd.notna(r.adr_rm) else 'n/a'}" for r in cb.itertuples()))
else:
    say("- KL vs city band: city_band.csv not yet written.")

# ---------------------------------------------------------------- S3 area-to-market map
d, _ = clean(load_raw())
areas = d.groupby(["region", "area"]).size().rename("n").reset_index()
areas = areas.merge(coords[["area", "region", "lat", "lon"]], on=["area", "region"], how="left")
# A few listings carry the other state's label (e.g. 17 "Kajang" listings tagged Kuala Lumpur). A place keeps one
# state: where the (region, area) pair has no centre point, use the area's only centre point and its state.
one = coords[~coords.area.duplicated(keep=False)].set_index("area")
fix = areas.lat.isna() & areas.area.isin(one.index)
say(f"- Listings whose state label differs from their area's place: {areas.loc[fix, 'n'].sum()} "
    f"({fix.sum()} area labels); moved to the area's own state.")
areas.loc[fix, ["region", "lat", "lon"]] = one.loc[areas.loc[fix, "area"], ["region", "lat", "lon"]].values
areas = areas.groupby(["region", "area", "lat", "lon"], as_index=False)["n"].sum()
assert areas.lat.notna().all(), areas.loc[areas.lat.isna(), "area"].tolist()
areas["km_to_klcc"] = km(areas.lat, areas.lon, *KLCC)

# Hand check of the busiest areas (checkpoint 1): suburbs inside a city council that has its own market page take
# that market (Petaling Jaya City Council, MBPJ; Shah Alam City Council, MBSA). Only clear cases are listed.
SAME_CITY = {a: "Petaling Jaya" for a in ["Damansara Perdana", "Damansara Damai", "Kota Damansara", "Ara Damansara",
                                          "Bandar Utama", "Mutiara Damansara", "Kelana Jaya", "Damansara Jaya",
                                          "Bandar Sri Damansara"]}
SAME_CITY.update({a: "Shah Alam" for a in ["Setia Alam", "Alam Impian", "I-City", "Bukit Jelutong", "Kota Kemuning",
                                           "Glenmarie", "Subang Bestari", "Bukit Subang"]})
maps = []
for r in areas.itertuples():
    same = m[m.state == r.region]
    dist = km(r.lat, r.lon, same.lat.values, same.lon.values)
    exact = same[same.market.str.lower() == r.area.lower()]
    if r.region == "Kuala Lumpur":
        if len(exact):
            mk, rule = exact.market.iloc[0], "1 exact name"
        else:
            mk, rule = "Kuala Lumpur", "KL city average"
        dkm = float(dist[same.market.values == mk][0])
    else:
        towns = same.kind.values == "town"
        councils = same.kind.values == "council"
        if len(exact):
            mk, rule = exact.market.iloc[0], "1 exact name"
            dkm = float(dist[same.market.values == mk][0])
        elif r.area in SAME_CITY:
            mk, rule = SAME_CITY[r.area], "1b same city council (hand-checked)"
            dkm = float(dist[same.market.values == mk][0])
        elif (towns & (dist <= MAX_KM)).any():
            i = np.where(towns, dist, np.inf).argmin(); mk, rule, dkm = same.market.iloc[i], "2 nearest town <= 8 km", dist[i]
        elif (councils & (dist <= MAX_KM)).any():
            i = np.where(councils, dist, np.inf).argmin(); mk, rule, dkm = same.market.iloc[i], "3 council <= 8 km", dist[i]
        else:
            i = dist.argmin(); mk, rule, dkm = "", "4 estimated (Stage C)", dist[i]
    maps.append({"region": r.region, "area": r.area, "n": r.n, "market": mk, "rule": rule, "km_to_market": round(float(dkm), 1),
                 "km_to_klcc": round(float(r.km_to_klcc), 1), "lat": r.lat, "lon": r.lon})
amap = pd.DataFrame(maps).sort_values("n", ascending=False)
amap.to_csv(EXT / "area_to_market.csv", index=False)

say("", "## S3 Area-to-market map", "",
    "Rules, in order: (1) the area has its own market page; (1b) the area is a suburb inside a city council that "
    "has its own page (Petaling Jaya, Shah Alam; hand-checked list); (2) nearest town market within 8 km in the same state; "
    "(3) nearest council market within 8 km; (4) otherwise estimated by Stage C. "
    "KL areas without their own page use the KL city market, labelled \"city average\".", "",
    "| Rule | Areas | Listings | Share of listings |", "|---|---|---|---|")
tot = amap.n.sum()
for rule, g in amap.groupby("rule"):
    say(f"| {rule} | {len(g)} | {g.n.sum():,} | {g.n.sum() / tot:.0%} |")
say(f"| **All** | {len(amap)} | {tot:,} | 100% |")

# ---------------------------------------------------------------- S4 Cheras, Kajang, top 30
say("", "## S4 Cheras and Kajang (rule 9), and the 30 busiest areas for a hand check", "")
for name in ["Cheras", "Kajang"]:
    g = amap[amap.area.str.contains(name)]
    say(f"- {name}: " + "; ".join(f"{r.area} ({r.region}, {r.n:,} listings) -> {r.market or 'estimated'} [{r.rule}, {r.km_to_market} km]"
                                  for r in g.itertuples()))
say("", "| Area | Region | Listings | Market | Rule | km to market | km to KLCC |", "|---|---|---|---|---|---|---|")
for r in amap.head(30).itertuples():
    say(f"| {r.area} | {r.region} | {r.n:,} | {r.market or 'estimated'} | {r.rule} | {r.km_to_market} | {r.km_to_klcc} |")
top30 = amap.head(30).n.sum()
say("", f"The 30 busiest areas hold {top30:,} of {tot:,} listings ({top30 / tot:.0%}).")

say("", "## Headline figures quoted (source: AirROI, accessed Dec 2026)", "",
    "| Market | Median month (RM) | 25th-75th (RM) | Occupancy | Nightly rate (RM) |", "|---|---|---|---|---|")
for name in ["Cheras", "Kajang", "Kuala Lumpur"]:
    for r in m[m.market == name].itertuples():
        say(f"| {r.market} ({r.state}) | {r.p50_month_rm:,.0f} | {r.p25_month_rm:,.0f}-{r.p75_month_rm:,.0f} | "
            f"{r.occupancy_pct:.0f}% | {r.adr_rm:,.0f} |")

(ROOT / "reports" / "secondary_data.md").write_text("\n".join(out) + "\n")
print("\nWrote data/external/airbnb_markets.csv, data/external/area_to_market.csv, reports/secondary_data.md")
