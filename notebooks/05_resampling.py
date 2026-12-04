"""Are the model differences real, or luck of one split?

Repeated k-fold (5 folds x 2 repeats = 10 rounds) for two designs:
  A. Random k-fold        : buildings shared between training and test rounds
  B. Grouped k-fold       : whole buildings held out (the "new building" question)
Adds XGBoost and Extra Trees. Reports mean and spread of the error (RM/month), and how often each
method beats the owner's simple rule round by round. Also a bootstrap confidence interval for the gap.

Run from repo root:  python notebooks/05_resampling.py   -> reports/resampling_results.csv, reports/resampling_summary.md
"""
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import lightgbm as lgb
import statsmodels.formula.api as smf
import xgboost as xgb
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.model_selection import GroupKFold, KFold
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.clean import clean, load_raw  # noqa: E402

SEED, K, REPEATS = 42, 5, 2
d, _ = clean(load_raw())
d["bathroom"] = d["bathroom"].fillna(d["bathroom"].median())
d["parking"] = d["parking"].fillna(0)
d["fur"] = d["furnished"].astype(str)
d["owner_area"] = d["area"].str.contains("Cheras|Kajang", case=False)
d = d.reset_index(drop=True)
FAC = ["has_aircon", "near_rail", "fac_swimming_pool", "fac_gymnasium", "fac_security", "fac_minimart"]
NUM = ["size_sqft", "rooms", "bathroom", "parking"] + FAC
CAT = ["fur", "property_type", "area"]
MLR_F = ("np.log(rent) ~ np.log(size_sqft) + rooms + bathroom + parking + C(fur) + C(property_type) + C(area) + "
         + " + ".join(FAC))
cats = {c: pd.CategoricalDtype(sorted(d[c].unique())) for c in CAT}


def rule_building(tr, te):
    b = tr.groupby("prop_name").rent_psf.median()
    a = tr.groupby(["area", "fur"]).rent_psf.median()
    psf = te.prop_name.map(b)
    fb = pd.Series([a.get((x, f), np.nan) for x, f in zip(te.area, te.fur)], index=te.index)
    return (psf.fillna(fb).fillna(tr.rent_psf.median()) * te.size_sqft).values


def rule_area(tr, te):
    m = tr.groupby(["area", "fur"]).rent.median()
    return pd.Series([m.get((x, f), np.nan) for x, f in zip(te.area, te.fur)], index=te.index).fillna(tr.rent.median()).values


def mlr(tr, te):
    m = smf.ols(MLR_F, data=tr).fit()
    ok = te.area.isin(tr.area.unique()) & te.property_type.isin(tr.property_type.unique())
    p = pd.Series(rule_area(tr, te), index=te.index)
    p[ok] = np.exp(m.predict(te[ok]) + m.mse_resid / 2)
    return p.values


def slr(tr, te):
    return smf.ols("rent ~ size_sqft", data=tr).fit().predict(te).values


def ordinal_pipe(model):
    return make_pipeline(ColumnTransformer([("c", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), CAT)],
                                           remainder="passthrough"), model)


def rf(tr, te):
    return ordinal_pipe(RandomForestRegressor(n_estimators=300, min_samples_leaf=3, max_features=0.5, n_jobs=-1,
                                              random_state=SEED)).fit(tr[NUM + CAT], tr.rent).predict(te[NUM + CAT])


def et(tr, te):
    return ordinal_pipe(ExtraTreesRegressor(n_estimators=300, min_samples_leaf=3, max_features=0.5, n_jobs=-1,
                                            random_state=SEED)).fit(tr[NUM + CAT], tr.rent).predict(te[NUM + CAT])


def castX(df):
    return df[NUM + CAT].assign(**{c: df[c].astype(cats[c]) for c in CAT})


def lgbm(tr, te):
    m = lgb.LGBMRegressor(objective="l1", n_estimators=600, learning_rate=0.03, random_state=SEED, verbose=-1)
    return m.fit(castX(tr), tr.rent).predict(castX(te))


def xgboost_(tr, te):
    m = xgb.XGBRegressor(objective="reg:absoluteerror", n_estimators=600, learning_rate=0.05, max_depth=6,
                         subsample=0.8, colsample_bytree=0.8, enable_categorical=True, tree_method="hist",
                         random_state=SEED, n_jobs=4)
    return m.fit(castX(tr), tr.rent).predict(castX(te))


def nn(tr, te):
    m = make_pipeline(ColumnTransformer([("c", OneHotEncoder(handle_unknown="ignore", min_frequency=5), CAT),
                                         ("n", StandardScaler(), NUM)]),
                      MLPRegressor(hidden_layer_sizes=(64, 32), alpha=1e-3, max_iter=400, early_stopping=True,
                                   random_state=SEED))
    return np.exp(m.fit(tr[NUM + CAT], np.log(tr.rent)).predict(te[NUM + CAT]))


METHODS = {
    "Rule: area x furnishing median": rule_area,
    "Rule: building RM/sqft x size": rule_building,
    "Simple linear (size only)": slr,
    "Multiple linear (log rent)": mlr,
    "Random forest (bagging)": rf,
    "Extra trees (bagging, more random)": et,
    "LightGBM (boosting)": lgbm,
    "XGBoost (boosting + row/column sampling)": xgboost_,
    "Neural network": nn,
}


def rounds(design):
    for r in range(REPEATS):
        if design == "A_random_kfold":
            yield from (("r%d" % r, a, b) for a, b in KFold(K, shuffle=True, random_state=SEED + r).split(d))
        else:
            yield from (("r%d" % r, a, b) for a, b in
                        GroupKFold(K, shuffle=True, random_state=SEED + r).split(d, groups=d.prop_name))


rows, abs_err = [], {}
t0 = time.time()
for design in ["A_random_kfold", "B_grouped_kfold_by_building"]:
    for i, (rep, a, b) in enumerate(rounds(design)):
        tr, te = d.iloc[a], d.iloc[b]
        for name, f in METHODS.items():
            p = f(tr, te)
            e = np.abs(te.rent.values - p)
            for scope, m in [("All", np.ones(len(te), bool)), ("Cheras+Kajang", te.owner_area.values)]:
                rows.append({"design": design, "round": i, "method": name, "scope": scope, "MAE": e[m].mean(),
                             "within200": (e[m] <= 200).mean()})
            # keep per-listing errors (Cheras+Kajang) for the bootstrap
            abs_err.setdefault((design, name), []).append(pd.Series(e[te.owner_area.values], index=te.index[te.owner_area.values]))
        print(f"{design} round {i+1}/{K*REPEATS} done ({time.time()-t0:.0f}s)", flush=True)

res = pd.DataFrame(rows)
res.to_csv(ROOT / "reports" / "resampling_results.csv", index=False)

out = ["# Repeated cross-validation (5 folds x 2 repeats = 10 rounds per design)", "",
       "Average error in RM/month: mean across rounds ± standard deviation across rounds. "
       "'Beats rule' = share of rounds where the method's error is lower than the building RM/sq ft rule.", ""]
for scope in ["Cheras+Kajang", "All"]:
    out += [f"## {scope}", "", "| Method | A: random k-fold | beats rule | B: whole buildings held out | beats rule |", "|---|---|---|---|---|"]
    base = {dz: res[(res.design == dz) & (res.scope == scope) & (res.method == "Rule: building RM/sqft x size")]
            .set_index("round").MAE for dz in res.design.unique()}
    for name in METHODS:
        cells = []
        for dz in ["A_random_kfold", "B_grouped_kfold_by_building"]:
            s = res[(res.design == dz) & (res.scope == scope) & (res.method == name)].set_index("round").MAE
            win = (s < base[dz]).mean()
            cells += [f"RM {s.mean():.0f} ± {s.std():.0f}", "–" if "building RM/sqft" in name else f"{win:.0%}"]
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    out.append("")

# Bootstrap: 95% CI for (rule error - method error) per listing, grouped-by-building design, Cheras+Kajang
out += ["## Bootstrap: is the gain over the simple rule real? (whole buildings held out, Cheras+Kajang)", "",
        "Per-listing errors pooled over the 10 rounds; whole buildings resampled with replacement 2,000 times.", "",
        "| Method | Error saved vs rule, RM/month | 95% interval |", "|---|---|---|"]
rng = np.random.default_rng(SEED)
dz = "B_grouped_kfold_by_building"
rule_s = pd.concat(abs_err[(dz, "Rule: building RM/sqft x size")])
bld = d.loc[rule_s.index, "prop_name"].values
codes, uniq = pd.factorize(bld)
for name in METHODS:
    if "building RM/sqft" in name:
        continue
    diff = rule_s.values - pd.concat(abs_err[(dz, name)]).values
    # resample whole buildings (listings in one building are not independent)
    s_sum, s_n = np.bincount(codes, diff), np.bincount(codes)
    boots = []
    for _ in range(2000):
        pick = rng.integers(0, len(uniq), len(uniq))
        boots.append(s_sum[pick].sum() / s_n[pick].sum())
    lo, hi = np.percentile(boots, [2.5, 97.5])
    out.append(f"| {name} | {diff.mean():+.0f} | {lo:+.0f} to {hi:+.0f} |")
out += ["", f"Runtime {time.time()-t0:.0f}s."]
(ROOT / "reports" / "resampling_summary.md").write_text("\n".join(out))
print("\n".join(out))
