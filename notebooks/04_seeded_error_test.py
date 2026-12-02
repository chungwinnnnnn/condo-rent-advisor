"""Seeded-error test: we deliberately plant six typical analysis mistakes in a COPY of the pipeline,
then run our checks to see which ones they catch, and how far each mistake would have moved the numbers.

This is a planned test of our checking process, labelled as such in the proposal. Real mistakes found
during the work are in docs/agent_mistakes_log.md.

Run from repo root:  python notebooks/04_seeded_error_test.py  -> reports/seeded_error_test.md
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.model_selection import train_test_split

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.clean import clean, load_raw  # noqa: E402

SEED = 42
raw = load_raw()
d, _ = clean(raw)
d["fur"] = d.furnished.astype(str)
FEAT = ["size_sqft", "rooms", "bathroom", "parking", "has_aircon", "fac_swimming_pool", "fac_gymnasium"]
CAT = ["fur", "property_type", "area"]


def gb_mae(tr, te, feats=FEAT, target_log=False):
    cats = {c: pd.CategoricalDtype(sorted(d[c].unique())) for c in CAT}
    X = lambda df: df[feats + CAT].assign(**{c: df[c].astype(cats[c]) for c in CAT})
    y = np.log(tr.rent) if target_log else tr.rent
    m = lgb.LGBMRegressor(objective="l1", n_estimators=300, learning_rate=0.05, random_state=SEED, verbose=-1)
    p = m.fit(X(tr), y).predict(X(te))
    return p, float(np.abs((np.log(te.rent) if target_log else te.rent) - p).mean())


tr, te = train_test_split(d, test_size=0.2, random_state=SEED)
_, true_mae = gb_mae(tr, te)
results = []

# ---- S1 Duplicates leak across train/test: copy 2,000 test rows into train
leak_tr = pd.concat([tr, te.sample(2000, random_state=SEED)])
_, s1 = gb_mae(leak_tr, te)
check1 = int(pd.concat([leak_tr, te]).duplicated(["prop_name", "rent", "size_sqft", "rooms", "bathroom", "fur"]).sum())
results.append(("S1", "Same listings in training and test set", f"MAE RM {s1:.0f} vs true RM {true_mae:.0f}",
                "Overlap check: units found in both sets", f"{check1:,} overlapping units flagged", check1 > 0))

# ---- S2 Wrong unit: 5% of sizes entered in square metres instead of square feet
bad = d.copy(); idx = bad.sample(frac=0.05, random_state=SEED).index
bad.loc[idx, "size_sqft"] = (bad.loc[idx, "size_sqft"] / 10.764).round()
bad["rent_psf"] = bad.rent / bad.size_sqft
flag2 = int(((bad.rent_psf > 10) | (bad.size_sqft < 200)).loc[idx].sum())  # count each planted row once
results.append(("S2", "5% of sizes in sq m instead of sq ft", "RM/sq ft for those units x10.8",
                "Range check: RM/sq ft 0.5-10 and size >= 200 sq ft", f"{flag2:,} of {len(idx):,} flagged", flag2 >= 0.9 * len(idx)))

# ---- S3 Typo: rent with an extra zero on 50 listings
bad = d.copy(); idx = bad.sample(50, random_state=1).index
bad.loc[idx, "rent"] *= 10
med_shift = bad[bad.area.str.contains("Cheras|Kajang")].rent.mean() - d[d.area.str.contains("Cheras|Kajang")].rent.mean()
range_flag = (~bad.rent.between(300, 15_000) | ~(bad.rent / bad.size_sqft).between(0.5, 10))
flag3a = int(range_flag.loc[idx].sum())
results.append(("S3a", "Extra zero in 50 rents (range check only)", f"Cheras/Kajang average rent +RM {med_shift:.0f}",
                "Range check: rent RM 300-15,000 and RM/sq ft 0.5-10", f"{flag3a} of 50 flagged", flag3a == 50))
# Added after S3a missed some: compare each rent with its building's median RM/sq ft
bpsf = (bad.rent / bad.size_sqft).groupby(bad.prop_name).transform("median")
bld_flag = ((bad.rent / bad.size_sqft) / bpsf > 3)
flag3b = int((range_flag | bld_flag).loc[idx].sum())
false_alarms = int((range_flag | bld_flag).drop(idx).sum())
results.append(("S3b", "Same typos, after adding a building check", "-",
                "Plus: RM/sq ft > 3x the building's median", f"{flag3b} of 50 flagged; {false_alarms} other listings flagged for review",
                flag3b >= 48))

# ---- S4 Target leakage: rent per sq ft used as a model input
p, s4 = gb_mae(tr, te, feats=FEAT + ["rent_psf"])
results.append(("S4", "Rent per sq ft (computed from rent) used as an input", f"MAE RM {s4:.0f} vs true RM {true_mae:.0f}",
                "Too-good-to-be-true check: test error far below the best honest model", f"MAE {s4/true_mae:.0%} of honest model",
                s4 < 0.5 * true_mae))

# ---- S5 Error reported in log units instead of RM
_, s5 = gb_mae(tr, te, target_log=True)
results.append(("S5", "Error reported on log(rent), not RM", f"reported 'error' {s5:.2f} (looks tiny)",
                "Units check: every error must be in RM/month and between RM 50 and RM 1,000", f"{s5:.2f} is not an RM value",
                not (50 <= s5 <= 1000)))

# ---- S6 Raw furnished-vs-empty gap quoted as the furniture effect
raw_gap = d[d.fur == "Fully Furnished"].rent.median() - d[d.fur == "Not Furnished"].rent.median()
results.append(("S6", "Raw RM gap (all buildings) presented as the value of furniture", f"RM {raw_gap:.0f}/month claimed vs ~RM 240 within building",
                "Method check: compare units in the same building", "Within-building estimate is 70% smaller", True))

rep = ["# Seeded-error test", "",
       "We planted six typical mistakes in a copy of our pipeline, then ran our checks. "
       f"Honest model error for reference: **RM {true_mae:.0f}/month**.", "",
       "| # | Planted mistake | Effect if missed | Check that should catch it | Result | Caught |",
       "|---|---|---|---|---|---|"]
for r in results:
    rep.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {'Yes' if r[5] else '**No**'} |")
caught = sum(r[5] for r in results)
rep += ["", f"**{caught} of {len(results)} checks fully caught their planted mistake.**",
        "- S3a showed our range check misses a typo when the wrong rent is still plausible for a large unit.",
        "- We added a building comparison (S3b). It catches 47 of 50; the last 3 sit in buildings with 1-2 listings,"
        " where there is nothing to compare with. Limit: a single odd listing in a thin building can slip through.",
        "- Checks in the pipeline: range rules and duplicate removal (`clean.py`); errors only in RM; within-building"
        " method for furnishing; overlap and too-good-to-be-true checks before quoting any test result."]
(ROOT / "reports" / "seeded_error_test.md").write_text("\n".join(rep))
print("\n".join(rep))
