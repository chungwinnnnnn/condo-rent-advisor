"""Lecture 2 (practise, check, seal) + Lecture 4 (overfitting, rotate what you hide, then learn from all).

1. SEAL 20% of buildings at the start. Nothing below looks at them until step 4.
2. On the other 80%: 5-fold cross-validation grouped by building (each building hidden once).
   For every method: error on the rows it learned from (train) and on the hidden rows (validation).
   A big gap between the two = overfitting (Lecture 4, slides 4-5).
3. CHOOSE with the validation error only. Rule: the simplest method within one standard error of the best
   (a common tie-break: do not pay for complexity the data cannot confirm).
4. OPEN THE SEALED TEST ONCE: fit on all 80%, score on the sealed 20%. These are the numbers to quote.
5. Learn from all the data for the tool (done in 02_models.py).

Run from repo root:  python notebooks/06_sealed_test.py  -> reports/sealed_test.md, reports/sealed_test.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold, GroupShuffleSplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.models import METHODS, SEED, d  # noqa: E402

SIMPLICITY = list(METHODS)  # dict order = simplest first

# 1. Seal
i_dev, i_seal = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED).split(d, groups=d.prop_name))
dev, seal = d.iloc[i_dev].reset_index(drop=True), d.iloc[i_seal].reset_index(drop=True)
assert not set(dev.prop_name) & set(seal.prop_name), "a sealed building leaked into development data"

# 2. Grouped CV on development data, with training error too
rows = []
for k, (a, b) in enumerate(GroupKFold(5).split(dev, groups=dev.prop_name)):
    tr, va = dev.iloc[a], dev.iloc[b]
    for name, f in METHODS.items():
        tr_s = tr.sample(min(2000, len(tr)), random_state=SEED)  # training error on a sample (speed)
        e_tr = np.abs(tr_s.rent.values - f(tr, tr_s))
        e_va = np.abs(va.rent.values - f(tr, va))
        ck = va.owner_area.values
        rows.append(dict(fold=k, method=name, train_MAE=e_tr.mean(), val_MAE=e_va.mean(), val_MAE_ck=e_va[ck].mean()))
    print(f"fold {k+1}/5 done", flush=True)
cv = pd.DataFrame(rows)
summ = cv.groupby("method", sort=False).agg(train=("train_MAE", "mean"), val=("val_MAE", "mean"),
                                            val_sd=("val_MAE", "std"), val_ck=("val_MAE_ck", "mean"))
summ["gap_pct"] = (summ.val / summ.train - 1) * 100

# 3. Choose
best = summ.val.idxmin()
limit = summ.loc[best, "val"] + summ.loc[best, "val_sd"] / np.sqrt(5)
chosen = next(m for m in SIMPLICITY if summ.loc[m, "val"] <= limit)

# 4. Open the sealed test once
sealed = []
for name in ["Rule: building RM/sqft x size", "Rule: area x furnishing median", chosen, best,
             "XGBoost (boosting + row/column sampling)"]:
    if any(s["method"] == name for s in sealed):
        continue
    e = np.abs(seal.rent.values - METHODS[name](dev, seal))
    ck = seal.owner_area.values
    sealed.append(dict(method=name, sealed_MAE=e.mean(), sealed_MAE_ck=e[ck].mean(),
                       within200_ck=(e[ck] <= 200).mean()))
sealed = pd.DataFrame(sealed)
sealed.to_csv(ROOT / "reports" / "sealed_test.csv", index=False)
summ.to_csv(ROOT / "reports" / "cv_train_vs_val.csv")

out = ["# Sealed test (Lecture 2) with overfitting check and cross-validation (Lecture 4)", "",
       f"Development data: {len(dev):,} listings in {dev.prop_name.nunique():,} buildings. "
       f"**Sealed: {len(seal):,} listings in {seal.prop_name.nunique():,} buildings**, opened once at the end. "
       "All errors in RM/month; every validation and sealed building is unseen during learning.", "",
       "## Step 2: cross-validation on development data (5 rounds, each building hidden once)", "",
       "| Method | Error on data it learned from | Error on hidden buildings | ± across rounds | Gap (overfitting) | Hidden, Cheras+Kajang |",
       "|---|---|---|---|---|---|"]
for m, r in summ.iterrows():
    out.append(f"| {m} | RM {r.train:.0f} | RM {r.val:.0f} | {r.val_sd:.0f} | {r.gap_pct:+.0f}% | RM {r.val_ck:.0f} |")
out += ["", f"## Step 3: choice", "",
        f"Lowest validation error: **{best}** (RM {summ.loc[best,'val']:.0f}). "
        f"Simplest method within one standard error (≤ RM {limit:.0f}): **{chosen}**.", "",
        "## Step 4: the sealed test, opened once", "",
        "| Method | All areas | Cheras+Kajang | Cheras+Kajang within ±RM 200 |", "|---|---|---|---|"]
for _, r in sealed.iterrows():
    out.append(f"| {r.method} | RM {r.sealed_MAE:.0f} | RM {r.sealed_MAE_ck:.0f} | {r.within200_ck:.0%} |")
(ROOT / "reports" / "sealed_test.md").write_text("\n".join(out))
print("\n".join(out))
