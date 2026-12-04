"""Simple answers first, then simple -> complex models, on two test designs. All errors in RM per month.

Run from repo root:  python notebooks/02_models.py
Writes: reports/model_comparison.csv, reports/models_summary.txt, reports/figures/*.png,
        tool/model_params.json (parameters for the owner tool).
"""
import json
import sys
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import lightgbm as lgb
import statsmodels.formula.api as smf
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, KFold, train_test_split
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.clean import clean, load_raw  # noqa: E402
from condo_rent.external import uplift_since_listing  # noqa: E402

SEED = 42
FIG = ROOT / "reports" / "figures"; FIG.mkdir(parents=True, exist_ok=True)
lines = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); lines.append(s)


d, _ = clean(load_raw())
d["bathroom"] = d["bathroom"].fillna(d["bathroom"].median())
d["parking"] = d["parking"].fillna(0)
d["fur"] = d["furnished"].astype(str)
d["owner_area"] = d["area"].str.contains("Cheras|Kajang", case=False)
FAC = ["has_aircon", "near_rail", "fac_swimming_pool", "fac_gymnasium", "fac_security", "fac_minimart"]
NUM = ["size_sqft", "rooms", "bathroom", "parking"] + FAC
CAT = ["fur", "property_type", "area"]

# ---------------------------------------------------------------- Step 0: simple answers
say("STEP 0  Simple answers the owner can read today")
loc = d[d.owner_area]
say("  Cheras+Kajang median rent by furnishing:", loc.groupby("fur").rent.median().to_dict())
say(f"  Cheras+Kajang median RM per sq ft: {loc.rent_psf.median():.2f}")


def mae_table(y, p):
    e = np.abs(np.asarray(y) - np.asarray(p))
    return {"MAE_RM": round(e.mean()), "MedAE_RM": round(np.median(e)),
            "within_100": round((e <= 100).mean(), 3), "within_200": round((e <= 200).mean(), 3)}


def rule_B1(tr, te):
    b = tr.groupby("prop_name").rent_psf.median()
    a = tr.groupby(["area", "fur"]).rent_psf.median()
    psf = te.prop_name.map(b)
    fb = pd.Series([a.get((x, f), np.nan) for x, f in zip(te.area, te.fur)], index=te.index)
    return psf.fillna(fb).fillna(tr.rent_psf.median()) * te.size_sqft


def rule_B2(tr, te):
    m = tr.groupby(["area", "fur"]).rent.median()
    return pd.Series([m.get((x, f), np.nan) for x, f in zip(te.area, te.fur)], index=te.index).fillna(tr.rent.median())


def ohe():
    return OneHotEncoder(handle_unknown="ignore", min_frequency=5)


MLR_F = ("np.log(rent) ~ np.log(size_sqft) + rooms + bathroom + parking + C(fur) + C(property_type) + C(area) + "
         + " + ".join(FAC))


def fit_predict(tr, te):
    out = {}
    out["0a Rule: area x furnishing median"] = rule_B2(tr, te)
    out["0b Rule: building RM/sqft x size"] = rule_B1(tr, te)
    slr = smf.ols("rent ~ size_sqft", data=tr).fit()
    out["1 Simple linear (size only)"] = slr.predict(te)
    tr_ok = te.area.isin(tr.area.unique()) & te.property_type.isin(tr.property_type.unique())
    mlr = smf.ols(MLR_F, data=tr).fit()
    p = pd.Series(np.nan, index=te.index)
    p[tr_ok] = np.exp(mlr.predict(te[tr_ok]) + mlr.mse_resid / 2)
    out["2 Multiple linear (log rent)"] = p.fillna(rule_B2(tr, te))
    Xtr, Xte = tr[NUM + CAT], te[NUM + CAT]
    rf = make_pipeline(ColumnTransformer([("c", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), CAT)],
                                         remainder="passthrough"),
                       RandomForestRegressor(n_estimators=300, min_samples_leaf=3, max_features=0.5, n_jobs=-1, random_state=SEED))
    out["3 Random forest"] = rf.fit(Xtr, tr.rent).predict(Xte)
    cats = {c: pd.CategoricalDtype(sorted(d[c].unique())) for c in CAT}
    cast = lambda X: X.assign(**{c: X[c].astype(cats[c]) for c in CAT})
    gb = lgb.LGBMRegressor(objective="l1", n_estimators=600, learning_rate=0.03, random_state=SEED, verbose=-1)
    out["4 Gradient boosting"] = gb.fit(cast(Xtr), tr.rent).predict(cast(Xte))
    nn = make_pipeline(ColumnTransformer([("c", ohe(), CAT), ("n", StandardScaler(), NUM)]),
                       MLPRegressor(hidden_layer_sizes=(64, 32), alpha=1e-3, max_iter=400, early_stopping=True,
                                    random_state=SEED))
    out["5 Neural network"] = np.exp(nn.fit(Xtr, np.log(tr.rent)).predict(Xte))
    return out, mlr


rows = []
splits = {"A_building_seen": train_test_split(d, test_size=0.2, random_state=SEED)}
i_tr, i_te = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED).split(d, groups=d.prop_name))
splits["B_new_building"] = (d.iloc[i_tr], d.iloc[i_te])
for sname, (tr, te) in splits.items():
    preds, _ = fit_predict(tr, te)
    for m, p in preds.items():
        p = pd.Series(np.asarray(p), index=te.index)
        rows.append({"split": sname, "model": m, "scope": "All KL+Selangor", **mae_table(te.rent, p)})
        o = te.owner_area
        rows.append({"split": sname, "model": m, "scope": "Cheras+Kajang", **mae_table(te.rent[o], p[o])})
res = pd.DataFrame(rows)
res.to_csv(ROOT / "reports" / "model_comparison.csv", index=False)
say("\nSTEPS 1-5  Model comparison, average error (MAE, RM/month)")
say(res.pivot_table(index="model", columns=["split", "scope"], values="MAE_RM").to_string())

# Figure: MAE by model, two splits
fig, ax = plt.subplots(figsize=(9, 4.5))
pv = res[res.scope == "All KL+Selangor"].pivot(index="model", columns="split", values="MAE_RM")
pv.plot.barh(ax=ax, color=["#4C78A8", "#F58518"])
ax.set_xlabel("Average error, RM per month (lower is better)"); ax.set_ylabel("")
ax.set_title("Rent error: simple rules vs models, on buildings seen and new buildings")
ax.invert_yaxis(); ax.legend(["Building already has listings", "New building"], loc="lower right")
fig.tight_layout(); fig.savefig(FIG / "model_error_by_split.png", dpi=150); plt.close(fig)

# ---------------------------------------------------------------- Logistic regression: market furnishing norm
say("\nLOGISTIC REGRESSION  P(competing listing is fully furnished)")
tr, te = splits["A_building_seen"]
Xc = ["property_type", "area"]; Xn = ["size_sqft", "rooms", "bathroom"]
logit = make_pipeline(ColumnTransformer([("c", ohe(), Xc), ("n", StandardScaler(), Xn)]),
                      LogisticRegression(max_iter=2000))
logit.fit(tr[Xc + Xn], tr.fur == "Fully Furnished")
pp = logit.predict_proba(te[Xc + Xn])[:, 1]
base = te.area.map(tr.groupby("area").apply(lambda g: (g.fur == "Fully Furnished").mean())).fillna(0.4)
say(f"  AUC logistic {roc_auc_score(te.fur == 'Fully Furnished', pp):.2f} vs simple rule (area share) "
    f"{roc_auc_score(te.fur == 'Fully Furnished', base):.2f}")

# ---------------------------------------------------------------- Furnishing premium within building, owner areas vs all
say("\nFURNISHING PREMIUM within the same building (log-rent fixed effects)")
prem = {}
for scope, sub in [("all", d), ("cheras_kajang", d[d.owner_area])]:
    multi = sub.groupby("prop_name").fur.nunique()
    w = sub[sub.prop_name.isin(multi[multi > 1].index)].copy()
    w["tier"] = np.where(w.fur == "Not Furnished", "empty",
                np.where(w.fur == "Fully Furnished", "full",
                np.where(w.has_aircon == 1, "partial_aircon", "partial_basic")))
    fe = smf.ols("np.log(rent) ~ C(tier, Treatment('empty')) + np.log(size_sqft) + rooms + C(prop_name)", data=w).fit()
    prem[scope] = {}
    for t in ["partial_basic", "partial_aircon", "full"]:
        k = f"C(tier, Treatment('empty'))[T.{t}]"
        lo, hi = np.expm1(fe.conf_int().loc[k])
        prem[scope][t] = {"pct": float(np.expm1(fe.params[k])), "lo": float(lo), "hi": float(hi)}
        say(f"  {scope:<14} {t:<15} +{np.expm1(fe.params[k]):.1%} (95% CI {lo:.1%} to {hi:.1%}), n={len(w)}")
    # by size: small (<=800 sqft) vs larger, full furnishing only
    if scope == "all":
        for lab, m in [("small <=800 sqft", w.size_sqft <= 800), ("large >800 sqft", w.size_sqft > 800)]:
            f2 = smf.ols("np.log(rent) ~ C(tier, Treatment('empty')) + np.log(size_sqft) + rooms + C(prop_name)",
                         data=w[m]).fit()
            fk = "C(tier, Treatment('empty'))[T.full]"
            say(f"    full premium, {lab}: +{np.expm1(f2.params[fk]):.1%}")

# ---------------------------------------------------------------- Calibrated 80% range for the tool (cross-validated residuals)
resid = []
for a, b in GroupKFold(5).split(d, groups=d.prop_name):  # calibrate on hidden buildings (mistakes log #19)
    m = smf.ols(MLR_F, data=d.iloc[a]).fit()
    te_ = d.iloc[b]; ok = te_.area.isin(d.iloc[a].area.unique()) & te_.property_type.isin(d.iloc[a].property_type.unique())
    resid.append(np.log(te_.rent[ok]) - m.predict(te_[ok]))
resid = pd.concat(resid)
q10, q90 = np.quantile(resid, [0.10, 0.90])
cov = ((resid >= q10) & (resid <= q90)).mean()
say(f"\nCALIBRATED RANGE  log-residual 10th/90th pct {q10:.3f}/{q90:.3f}; covers {cov:.0%} (target 80%)")

# ---------------------------------------------------------------- Export tool parameters (MLR fitted on all data)
full = smf.ols(MLR_F, data=d).fit()


def levels(P, var):
    pre = f"C({var})[T."
    out = {sorted(d[var].unique())[0]: 0.0}
    out.update({k[len(pre):-1]: v for k, v in P.items() if k.startswith(pre)})
    return out


uplift, when = uplift_since_listing()
P = full.params
params = {
    "intercept": P["Intercept"], "log_size": P["np.log(size_sqft)"], "rooms": P["rooms"], "bathroom": P["bathroom"],
    "parking": P["parking"], "smearing": full.mse_resid / 2,
    # Reference level of each category = first in sorted order (patsy default), coefficient 0.
    # NB the furnishing reference is "Fully Furnished" (alphabetical), not "Not Furnished": see mistakes log #9.
    "fur": levels(P, "fur"),
    "property_type": levels(P, "property_type"),
    "area": levels(P, "area"),
    "fac": {f: P[f] for f in FAC},
    "range_log": [q10, q90],
    "premium": prem,
    "cpi_uplift": uplift, "cpi_month": f"{when:%b %Y}",
    "area_counts": d.area.value_counts().to_dict(),
    "types": sorted(d.property_type.value_counts()[lambda s: s >= 30].index),
    "mae": res.set_index(["split", "model", "scope"])["MAE_RM"].to_dict().__repr__(),
}
(ROOT / "tool").mkdir(exist_ok=True)
(ROOT / "tool" / "model_params.json").write_text(json.dumps(params, indent=1, default=float))
(ROOT / "reports" / "models_summary.txt").write_text("\n".join(lines))
say("\nWrote tool/model_params.json and reports/model_comparison.csv")
