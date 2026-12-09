"""Stage C: Airbnb demand by market. Small data (26 markets), so the method ladder stops at multiple regression.

Decided at checkpoint 2 (D2 + improvements):
  C1  Target: log of the market's median monthly revenue (AirROI, 12 months to Oct 2026). p25 and p75 are taken
      as pooled ratios to the median, not separate models.
  C2  Rules an operator can use today: (R0) average of the other markets; (R1) the nearest other market's figure.
  C3  Models: (M1) simple regression on km to KLCC; (M2) multiple regression on km to KLCC + the long-term median
      rent per sq ft of our listings in that market. Leave-one-out error in RM a month, with and without the KL city row.
      No random forest, boosting or network: with 26 rows they would overfit (Lecture 4). Stated, not skipped silently.
  C4  Use: areas on the "KL city average" get base demand = min(Stage C estimate, KL city median), labelled
      "estimated from distance"; areas with no market within reach get the Stage C estimate. A model is used only if it
      beats the better rule by 5%+ (otherwise the rule is used and the finding is stated).

Run from repo root:  python notebooks/13_airbnb_demand.py
  -> reports/airbnb_demand.md, data/external/area_demand.csv (private: derived from AirROI)
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.models import d  # noqa: E402  (cleaned listings, duplicates removed)

EXT = ROOT / "data" / "external"
out = []


def say(*a):
    s = "\n".join(str(x) for x in a); print(s, flush=True); out.append(s)


mk = pd.read_csv(EXT / "airbnb_markets.csv")
amap = pd.read_csv(EXT / "area_to_market.csv")
mk["key"] = mk.market + " (" + mk.state + ")"
amap["key"] = np.where(amap.market.notna(), amap.market + " (" + amap.region + ")", np.nan)

# Long-term rent per sq ft of our listings in each market (only areas matched by name, city council or nearest town).
lst = d.merge(amap[["area", "region", "key", "rule"]], on=["area", "region"], how="left")
# Listings whose state label differs from their area's place (notebook 10) fall back to the area alone.
miss = lst.key.isna() & ~lst.rule.notna()
alone = amap.drop_duplicates("area", keep=False).set_index("area")
lst.loc[miss, "key"] = lst.loc[miss, "area"].map(alone.key)
lst.loc[miss, "rule"] = lst.loc[miss, "area"].map(alone.rule)
own = lst[lst.rule.str.match(r"^(1|1b|2) ", na=False)]
psf = own.groupby("key").rent_psf.median()
mk["rent_psf"] = mk.key.map(psf)
mk["log_p50"] = np.log(mk.p50_month_rm)

say("# Stage C: Airbnb demand by market", "",
    "Data: 27 AirROI markets (source: AirROI, accessed Dec 2026). Target: the median monthly revenue of an active listing. "
    "The KL city market (18,000+ listings, the whole city) is kept out of training and used as a check.", "")

# ------------------------------------------------------------------ C1 pooled ratios and seasonality
r25 = (mk.p25_month_rm / mk.p50_month_rm).median()
r75 = (mk.p75_month_rm / mk.p50_month_rm).median()
r90 = (mk.p90_month_rm / mk.p50_month_rm).median()
season = mk[[f"season_{c:02d}" for c in range(1, 13)]].median()
say("## C1 Spread within a market (pooled over markets)", "",
    f"- 25th percentile = {r25:.2f} × median; 75th = {r75:.2f} × median; 90th = {r90:.2f} × median.",
    f"- Slowest calendar month (pooled): {season.idxmin()[-2:]} at {season.min():.2f} × the average month; "
    f"busiest: {season.idxmax()[-2:]} at {season.max():.2f} ×.")

# ------------------------------------------------------------------ C2-C3 leave-one-out
def nearest_other(i, df):
    o = df.drop(index=i)
    dd = np.hypot(o.lat - df.lat[i], (o.lon - df.lon[i]) * np.cos(np.radians(df.lat[i])))
    return o.p50_month_rm[dd.idxmin()]


def loo(df, formula=None, rule=None):
    pred = []
    for i in df.index:
        tr = df.drop(index=i)
        if rule == "mean":
            pred.append(tr.p50_month_rm.mean())
        elif rule == "nearest":
            pred.append(nearest_other(i, df))
        else:
            m = smf.ols(formula, data=tr).fit()
            pred.append(float(np.exp(m.predict(df.loc[[i]]).iloc[0] + m.mse_resid / 2)))
    e = np.abs(df.p50_month_rm.values - np.array(pred))
    return e.mean(), np.median(e), np.array(pred)


train = mk[mk.kind != "city"].reset_index(drop=True)
with_kl = mk.reset_index(drop=True)
both = train.dropna(subset=["rent_psf"]).reset_index(drop=True)
say("", "## C2-C3 Leave-one-out test (each market predicted from all the others)", "",
    f"Markets: {len(train)} without the KL city row; {len(with_kl)} with it. M2 needs our own rent data for the market, "
    f"so it is tested on the {len(both)} markets that have listings in our data (rules and M1 are shown on the same "
    "subset for a fair comparison).", "",
    "| Method | All markets, no KL city: MAE / median error (RM a month) | With KL city | Subset with rent data |",
    "|---|---|---|---|")
methods = [("R0 average of the other markets (rule)", dict(rule="mean")),
           ("R1 nearest other market (rule)", dict(rule="nearest")),
           ("M1 simple regression: km to KLCC", dict(formula="log_p50 ~ km_to_klcc")),
           ("M1b simple regression: log km to KLCC", dict(formula="log_p50 ~ np.log(km_to_klcc + 1)")),
           ("M2 multiple: km to KLCC + rent per sq ft", dict(formula="log_p50 ~ km_to_klcc + rent_psf"))]
res = {}
for name, kw in methods:
    cells = []
    for df in [train, with_kl, both]:
        if "rent_psf" in kw.get("formula", "") and df.rent_psf.isna().any():
            cells.append("n/a"); continue
        mae, med, _ = loo(df, **kw)
        cells.append(f"{mae:,.0f} / {med:,.0f}")
        res[(name, id(df))] = mae
    say(f"| {name} | " + " | ".join(cells) + " |")

full = smf.ols("log_p50 ~ np.log(km_to_klcc + 1)", data=train).fit()
fm2 = smf.ols("log_p50 ~ km_to_klcc + rent_psf", data=both).fit()
say("", f"M1b fitted on all {len(train)} markets: median revenue falls {1 - np.exp(full.params.iloc[1] * np.log(2)):.0%} "
    f"each time the distance to KLCC doubles (R² {full.rsquared:.2f}, p = {full.pvalues.iloc[1]:.3f}).",
    f"M2 on {len(both)} markets: rent per sq ft coefficient {fm2.params['rent_psf']:+.2f} (p = {fm2.pvalues['rent_psf']:.2f}); "
    f"km coefficient {fm2.params['km_to_klcc']:+.4f} (p = {fm2.pvalues['km_to_klcc']:.2f}); R² {fm2.rsquared:.2f}.")

# Choose: a model is used only if it beats the better rule by at least 5% on leave-one-out MAE (no-KL set);
# a smaller gain is within the noise of 26 markets. Otherwise the better rule is used.
cand = {n: res[(n, id(train))] for n, _ in methods if (n, id(train)) in res}
rules = {n: v for n, v in cand.items() if n.startswith("R")}
rule_name = min(rules, key=rules.get)
models = {n: v for n, v in cand.items() if n.startswith("M") and v < 0.95 * rules[rule_name]}
chosen = min(models, key=models.get) if models else rule_name
say("", f"**Chosen for the screen:** {chosen} (leave-one-out MAE RM {cand[chosen]:,.0f} a month). "
    + (f"It beats the better rule (RM {rules[rule_name]:,.0f}) by at least 5%." if models else
       f"No model beats the better rule by 5% or more (best model RM {min(v for n, v in cand.items() if n.startswith('M')):,.0f}). "
       "Finding: across these markets, distance from the city centre and long-term rents do not predict Airbnb income "
       "well; the simple rule is used, and that is stated as a limit."))

kl = mk[mk.kind == "city"].iloc[0]
_, _, p_all = loo(with_kl, formula="log_p50 ~ np.log(km_to_klcc + 1)")
kl_pred = p_all[with_kl.index[with_kl.kind == "city"][0]]
say("", f"Check on the KL city row (left out): M1b predicts RM {kl_pred:,.0f} a month at {kl.km_to_klcc:.1f} km; "
    f"the city-wide median is RM {kl.p50_month_rm:,.0f}. Read: the city figure averages 18,000 listings across all of KL, "
    "so it is not a point at the centre; it is used only as a ceiling for KL areas.")

# ------------------------------------------------------------------ C4 apply to our areas
lo_km, hi_km = train.km_to_klcc.min(), train.km_to_klcc.max()
if chosen.startswith("R0"):
    est = float(train.p50_month_rm.mean())
    amap["stagec_p50"] = est
    est_label = "estimated: average of the other markets"
else:
    raise SystemExit("Update C4: the chosen method is not R0 (" + chosen + ")")
mkt = mk.set_index("key")
rows = []
for r in amap.itertuples():
    if r.rule == "KL city average":
        base = min(r.stagec_p50, kl.p50_month_rm)
        src, adr = est_label + " (KL city median as a ceiling)", kl.adr_rm
    elif r.rule.startswith("4"):
        base, src, adr = r.stagec_p50, est_label, mk.adr_rm.median()
    else:
        base, src, adr = mkt.p50_month_rm[r.key], "market page", mkt.adr_rm[r.key]
    own_page = src == "market page"
    rows.append(dict(region=r.region, area=r.area, n=r.n, market=r.market, rule=r.rule, km_to_klcc=r.km_to_klcc,
                     p50=base, p25=mkt.p25_month_rm[r.key] if own_page else base * r25,
                     p75=mkt.p75_month_rm[r.key] if own_page else base * r75,
                     adr=adr, demand_source=src, stagec_p50=r.stagec_p50,
                     kl_city_p50=kl.p50_month_rm if r.rule == "KL city average" else np.nan))
ad = pd.DataFrame(rows)
ad.to_csv(EXT / "area_demand.csv", index=False)
season.to_csv(EXT / "season_pooled.csv")

say("", "## C4 Demand used for each of our areas", "",
    "| Demand source | Areas | Listings | Median base demand (RM a month) |", "|---|---|---|---|")
for s, g2 in ad.groupby("demand_source"):
    say(f"| {s} | {len(g2)} | {g2.n.sum():,} | {np.average(g2.p50, weights=g2.n):,.0f} |")
say("", f"Estimated areas use RM {est:,.0f} a month (average of the {len(train)} non-city markets); KL areas keep the "
    f"KL city median (RM {kl.p50_month_rm:,.0f}) as a sensitivity in Stage D.")
for nm in ["Cheras", "Kajang"]:
    for r in ad[ad.area == nm].itertuples():
        say(f"- {r.area} ({r.region}, {r.n:,} listings): base RM {r.p50:,.0f} a month [{r.demand_source}]")

(ROOT / "reports" / "airbnb_demand.md").write_text("\n".join(out) + "\n")
print("\nWrote reports/airbnb_demand.md, data/external/area_demand.csv")
