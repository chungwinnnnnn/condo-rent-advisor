"""Preliminary analysis: baselines vs models (two test designs), furnishing premium within buildings.

Run from repo root:  python notebooks/01_prelim_analysis.py
All numbers print to stdout and are saved to reports/prelim_results.txt.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import lightgbm as lgb
import statsmodels.formula.api as smf
from sklearn.model_selection import GroupShuffleSplit, train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.clean import clean, load_raw  # noqa: E402

SEED = 42
out_lines = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    out_lines.append(s)


d, log = clean(load_raw())
say("Cleaning log:", log)

NUM = ["size_sqft", "rooms", "bathroom", "parking", "completion_year", "has_aircon", "has_washer",
       "near_rail", "cooking_ok", "fac_swimming_pool", "fac_gymnasium", "fac_security", "fac_minimart",
       "fac_playground"]
CAT = ["furnished", "property_type", "area", "region"]


def errors(y, p):
    e = np.abs(y - p)
    return dict(MAE=round(e.mean()), MedAE=round(np.median(e)),
                within100=f"{(e <= 100).mean():.0%}", within200=f"{(e <= 200).mean():.0%}")


def baselines(tr, te):
    # B1: building median RM/sqft x size; fallback area median RM/sqft (same furnishing), then area overall
    b_psf = tr.groupby("prop_name").rent_psf.median()
    a_psf = tr.groupby(["area", "furnished"], observed=True).rent_psf.median()
    g_psf = tr.groupby("area").rent_psf.median()
    psf = te.prop_name.map(b_psf)
    used_building = psf.notna().mean()
    key = pd.MultiIndex.from_frame(te[["area", "furnished"]].astype(str))
    a_idx = a_psf.copy(); a_idx.index = a_idx.index.map(lambda t: (t[0], str(t[1])))
    psf = psf.fillna(pd.Series(a_idx.reindex(key).values, index=te.index))
    psf = psf.fillna(te.area.map(g_psf)).fillna(tr.rent_psf.median())
    b1 = psf * te.size_sqft
    # B2: area x furnishing median rent
    m = tr.groupby(["area", "furnished"], observed=True).rent.median()
    m.index = m.index.map(lambda t: (t[0], str(t[1])))
    b2 = pd.Series(m.reindex(key).values, index=te.index).fillna(tr.rent.median())
    return b1, b2, used_building


def fit_models(tr, te):
    X = lambda df: df[NUM + CAT].assign(**{c: df[c].astype("category") for c in CAT})
    cats = {c: pd.CategoricalDtype(sorted(d[c].astype(str).unique())) for c in CAT}
    Xtr = tr[NUM + CAT].copy(); Xte = te[NUM + CAT].copy()
    for c in CAT:
        Xtr[c] = Xtr[c].astype(str).astype(cats[c]); Xte[c] = Xte[c].astype(str).astype(cats[c])
    # Linear model on log rent (interpretable)
    f = ("np.log(rent) ~ np.log(size_sqft) + rooms + bathroom + C(furnished) + C(property_type) + C(area)"
         " + has_aircon + has_washer + near_rail + fac_swimming_pool + fac_gymnasium + fac_security")
    tr_l = tr.fillna({"bathroom": tr.bathroom.median()})
    te_l = te.fillna({"bathroom": tr.bathroom.median()})
    te_l = te_l[te_l.area.isin(tr_l.area.unique()) & te_l.property_type.isin(tr_l.property_type.unique())]
    ols = smf.ols(f, data=tr_l).fit()
    resid_var = ols.mse_resid
    p_lin = pd.Series(np.exp(ols.predict(te_l) + resid_var / 2), index=te_l.index)  # back to RM (smearing)
    # Gradient boosting with quantiles for a range
    params = dict(n_estimators=600, learning_rate=0.03, num_leaves=31, min_child_samples=20,
                  random_state=SEED, verbose=-1)
    gb = lgb.LGBMRegressor(objective="l1", **params).fit(Xtr, tr.rent)
    q10 = lgb.LGBMRegressor(objective="quantile", alpha=0.1, **params).fit(Xtr, tr.rent)
    q90 = lgb.LGBMRegressor(objective="quantile", alpha=0.9, **params).fit(Xtr, tr.rent)
    p_gb = pd.Series(gb.predict(Xte), index=te.index)
    lo, hi = q10.predict(Xte), q90.predict(Xte)
    cover = ((te.rent >= lo) & (te.rent <= hi)).mean()
    width = np.median(hi - lo)
    return p_lin, p_gb, cover, width


for name, splitter in [
    ("A. Random split (buildings seen)", None),
    ("B. Split by building (unseen buildings)", GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)),
]:
    if splitter is None:
        tr, te = train_test_split(d, test_size=0.2, random_state=SEED)
    else:
        i_tr, i_te = next(splitter.split(d, groups=d.prop_name))
        tr, te = d.iloc[i_tr], d.iloc[i_te]
    b1, b2, used_b = baselines(tr, te)
    p_lin, p_gb, cover, width = fit_models(tr, te)
    say(f"\n{name}: train {len(tr)}, test {len(te)}; B1 used same-building rate for {used_b:.0%} of test units")
    say("  B1 building RM/sqft x size :", errors(te.rent, b1))
    say("  B2 area x furnishing median:", errors(te.rent, b2))
    say("  Linear (log rent)          :", errors(te.rent.loc[p_lin.index], p_lin), f"(n={len(p_lin)})")
    say("  Gradient boosting          :", errors(te.rent, p_gb))
    say(f"  10-90% range: covers {cover:.0%} of actual rents, median width RM {width:,.0f}")
    sub = te.area.str.contains("Cheras|Kajang", case=False)
    say(f"  Cheras+Kajang only (n={sub.sum()}): B1", errors(te.rent[sub], b1[sub]), " GB", errors(te.rent[sub], p_gb[sub]))

# Furnishing premium: raw gap vs within-building (building fixed effects)
say("\nFurnishing premium")
raw = d.groupby("furnished", observed=True).rent.median()
say("  Raw median rent by furnishing:", raw.to_dict())
multi = d.groupby("prop_name").furnished.nunique()
w = d[d.prop_name.isin(multi[multi > 1].index)].copy()
w["fur"] = w.furnished.astype(str)
fe = smf.ols("np.log(rent) ~ C(fur, Treatment('Not Furnished')) + np.log(size_sqft) + rooms + C(prop_name)",
             data=w).fit()
say(f"  Within-building sample: {len(w)} units in {w.prop_name.nunique()} buildings with >1 furnishing level")
med_empty = w.loc[w.fur == "Not Furnished", "rent"].median()
for lvl in ["Partially Furnished", "Fully Furnished"]:
    k = [c for c in fe.params.index if lvl in c][0]
    b, (l, h) = fe.params[k], fe.conf_int().loc[k]
    say(f"  {lvl} vs empty, same building: +{np.expm1(b):.1%} (95% CI {np.expm1(l):.1%} to {np.expm1(h):.1%})"
        f" = about RM {med_empty * np.expm1(b):,.0f}/month on a RM {med_empty:,.0f} empty unit")

# Finer furnishing tiers from the extra-facilities text
w["tier"] = np.select(
    [w.fur == "Not Furnished",
     (w.fur == "Partially Furnished") & (w.has_aircon == 0),
     (w.fur == "Partially Furnished") & (w.has_aircon == 1),
     (w.fur == "Fully Furnished") & (w.has_washer == 0),
     (w.fur == "Fully Furnished") & (w.has_washer == 1)],
    ["0 Empty", "1 Partial, no aircon", "2 Partial + aircon", "3 Full, no washer", "4 Full + washer"], default="")
say("  Tier counts:", w.tier.value_counts().sort_index().to_dict())
fe2 = smf.ols("np.log(rent) ~ C(tier) + np.log(size_sqft) + rooms + C(prop_name)", data=w).fit()
for k in [c for c in fe2.params.index if c.startswith("C(tier)")]:
    l, h = fe2.conf_int().loc[k]
    say(f"  {k[10:-1]:<22} vs empty: +{np.expm1(fe2.params[k]):.1%} (95% CI {np.expm1(l):.1%} to {np.expm1(h):.1%})")

(ROOT / "reports").mkdir(exist_ok=True)
(ROOT / "reports" / "prelim_results.txt").write_text("\n".join(out_lines))
