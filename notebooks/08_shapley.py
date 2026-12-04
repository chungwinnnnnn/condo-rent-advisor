"""Shapley values: how much each input moves a rent estimate, in RM per month.

Uses LightGBM's exact tree Shapley values (pred_contrib=True) on the boosting model fitted to all listings.
For each listing: estimate = average rent + sum of the inputs' contributions.

1. Which inputs matter most overall (average size of contribution, RM/month), grouped.
2. Which facilities and areas add the most rent (a direction in the brief).
3. The Cheras 900 sq ft unit, broken down input by input.
4. Furnishing: Shapley contribution vs the within-building premium. Shapley values describe what the model
   associates with each input; they are not causal. The model does not know the building, so furnished units'
   better buildings partly show up as "furnishing".

Run from repo root:  python notebooks/08_shapley.py  -> reports/shapley.md, reports/figures/shapley_importance.png
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import lightgbm as lgb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.models import CAT, NUM, SEED, cats, d  # noqa: E402

X = d[NUM + CAT].assign(**{c: d[c].astype(cats[c]) for c in CAT})
m = lgb.LGBMRegressor(objective="l1", n_estimators=600, learning_rate=0.03, random_state=SEED, verbose=-1).fit(X, d.rent)
phi = pd.DataFrame(m.predict(X, pred_contrib=True), columns=list(X.columns) + ["base"], index=d.index)
pred = m.predict(X)
check = np.abs(phi.sum(axis=1) - pred).max()  # Shapley values must add up to the prediction

GROUP = {"area": "Location (area)", "size_sqft": "Size", "fur": "Furnishing", "property_type": "Property type",
         "rooms": "Rooms, bathrooms, parking", "bathroom": "Rooms, bathrooms, parking", "parking": "Rooms, bathrooms, parking"}
grp = phi.drop(columns="base").T.groupby(lambda c: GROUP.get(c, "Facilities")).sum().T
imp = grp.abs().mean().sort_values(ascending=False)

out = ["# Shapley values (LightGBM, exact tree Shapley)", "",
       f"Model fitted on all {len(d):,} listings. Average estimate (the starting point) RM {phi.base.iloc[0]:,.0f}/month. "
       f"Check: contributions add up to each estimate (largest gap RM {check:.4f}).", "",
       "## 1. What moves a rent estimate most (average size of contribution, RM/month)", "", "| Input | RM/month |", "|---|---|"]
out += [f"| {k} | {v:,.0f} |" for k, v in imp.items()]

# 2. facilities and areas
fac = [c for c in X.columns if c.startswith("fac_") or c in ("has_aircon", "near_rail")]
lab = {"has_aircon": "Air conditioning", "near_rail": "Near public transport", "fac_swimming_pool": "Pool",
       "fac_gymnasium": "Gym", "fac_security": "Security", "fac_minimart": "Minimart"}
rows = []
for f in fac:
    on = d[f] == 1
    rows.append((lab.get(f, f), phi.loc[on, f].mean() - phi.loc[~on, f].mean(), on.mean()))
out += ["", "## 2a. Facilities: average contribution with vs without (RM/month)", "", "| Facility | With minus without | Share of listings with it |", "|---|---|---|"]
out += [f"| {n} | {v:+,.0f} | {s:.0%} |" for n, v, s in sorted(rows, key=lambda r: -r[1])]
ar = phi.groupby(d.area)["area"].mean()
cnt = d.area.value_counts()
ar = ar[cnt[ar.index] >= 100].sort_values()
out += ["", "## 2b. Areas with 100+ listings: average location contribution (RM/month)", "",
        "Highest: " + ", ".join(f"{a} {v:+,.0f}" for a, v in ar[::-1].head(5).items()) + ".",
        "Lowest: " + ", ".join(f"{a} {v:+,.0f}" for a, v in ar.head(5).items()) + ".",
        f"Cheras {ar.get('Cheras', np.nan):+,.0f}; Kajang {ar.get('Kajang', np.nan):+,.0f}."]

# 3. one unit
u = pd.DataFrame([dict(size_sqft=900, rooms=3, bathroom=2, parking=1, has_aircon=0, near_rail=0, fac_swimming_pool=1,
                       fac_gymnasium=1, fac_security=1, fac_minimart=0, fur="Not Furnished", property_type="Condominium", area="Cheras")])
uX = u[NUM + CAT].assign(**{c: u[c].astype(cats[c]) for c in CAT})
up = pd.Series(m.predict(uX, pred_contrib=True)[0], index=list(X.columns) + ["base"])
ug = up.drop("base").groupby(lambda c: GROUP.get(c, "Facilities")).sum().sort_values()
out += ["", "## 3. Cheras, 900 sq ft, 3 rooms, empty (2023 asking rent)", "", f"Start from the average: RM {up.base:,.0f}"]
out += [f"- {k}: {v:+,.0f}" for k, v in ug.items()]
out += [f"- = estimate RM {up.sum():,.0f} (model prediction RM {m.predict(uX)[0]:,.0f})"]

# 4. furnishing: Shapley vs within-building
f_full = phi.loc[d.fur == "Fully Furnished", "fur"].mean()
f_none = phi.loc[d.fur == "Not Furnished", "fur"].mean()
ck = d.area.str.contains("Cheras|Kajang")
f_full_ck = phi.loc[ck & (d.fur == "Fully Furnished"), "fur"].mean()
f_none_ck = phi.loc[ck & (d.fur == "Not Furnished"), "fur"].mean()
out += ["", "## 4. Furnishing: what Shapley values can and cannot say", "",
        f"Fully furnished minus empty, average furnishing contribution: RM {f_full - f_none:,.0f}/month overall, "
        f"RM {f_full_ck - f_none_ck:,.0f} in Cheras and Kajang. Raw gap in medians: RM 800. Same-building estimate: about RM 280-340.",
        "The model knows the area and property type but not the building, so part of the better buildings that furnished "
        "units sit in is credited to furnishing. Shapley values explain the model; the within-building comparison answers the "
        "owner's causal question."]

(ROOT / "reports" / "shapley.md").write_text("\n".join(out))
fig, ax = plt.subplots(figsize=(8, 3.6))
imp[::-1].plot.barh(ax=ax, color="#2563eb")
ax.set_xlabel("Average size of contribution to the rent estimate, RM per month"); ax.set_ylabel("")
ax.set_title("What moves a rent estimate most (Shapley values)")
fig.tight_layout(); fig.savefig(ROOT / "reports" / "figures" / "shapley_importance.png", dpi=150)
print("\n".join(out))
