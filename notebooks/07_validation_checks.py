"""Critical checks of how the data was split and shuffled for testing.

1. Do the two repeats of the by-building cross-validation really differ? (GroupKFold assigns buildings to
   folds by size, so relabelling buildings may barely change the folds.)
2. Do the same buildings appear under slightly different names (leaking a building into both learning and test data)?
3. Bootstrap interval for "model beats the rule": resample whole buildings, not single listings
   (listings in one building are not independent).

Run from repo root:  python notebooks/07_validation_checks.py  -> reports/validation_checks.md
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.models import SEED, d  # noqa: E402

out = ["# Validation checks", ""]

# ---------------------------------------------------------------- 1. repeat independence
def folds_as_run(r):
    """Exactly what notebooks/05_resampling.py did: permute building ids, then GroupKFold without shuffle."""
    rng = np.random.default_rng(SEED + r)
    ids = {b: i for i, b in enumerate(rng.permutation(d.prop_name.unique()))}
    g = d.prop_name.map(ids)
    f = pd.Series(-1, index=d.index)
    for k, (_, b) in enumerate(GroupKFold(5).split(d, groups=g)):
        f.iloc[b] = k
    return d.assign(f=f).groupby("prop_name").f.first()


def folds_shuffled(r):
    f = pd.Series(-1, index=d.index)
    for k, (_, b) in enumerate(GroupKFold(5, shuffle=True, random_state=SEED + r).split(d, groups=d.prop_name)):
        f.iloc[b] = k
    return d.assign(f=f).groupby("prop_name").f.first()


def same_partition_share(a, b):
    """Share of building PAIRS that are together in one repeat and also together in the other (fold labels can differ)."""
    both = pd.concat([a, b], axis=1).dropna()
    big = both.index[:]  # all buildings
    x, y = both.iloc[:, 0].values, both.iloc[:, 1].values
    rng = np.random.default_rng(1)
    i, j = rng.integers(0, len(x), 200_000), rng.integers(0, len(x), 200_000)
    together_a = x[i] == x[j]
    return float(((y[i] == y[j]) & together_a).sum() / together_a.sum())


a0, a1 = folds_as_run(0), folds_as_run(1)
s0, s1 = folds_shuffled(0), folds_shuffled(1)
listings = d.groupby("prop_name").size()
big = listings[listings >= 20].index
out += ["## 1. Do the two repeats of the by-building split differ?", "",
        "If the repeats were independent, two buildings sharing a fold in repeat 1 would share one in repeat 2 about 20% of the time.", "",
        "| Method | Pairs still together in repeat 2 | Large buildings (20+ listings) in the same fold position |",
        "|---|---|---|",
        f"| As run (relabel buildings, then GroupKFold) | {same_partition_share(a0, a1):.0%} | {(a0[big] == a1[big]).mean():.0%} |",
        f"| GroupKFold(shuffle=True) | {same_partition_share(s0, s1):.0%} | {(s0[big] == s1[big]).mean():.0%} |", ""]

# ---------------------------------------------------------------- 2. near-duplicate building names
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace("residensi", "residence").replace("@", "at"))
names = pd.Series(d.prop_name.unique())
key = names.map(norm)
dup = key[key.duplicated(keep=False)]
groups = names[dup.index].groupby(dup).apply(list)
n_rows = d.prop_name.isin(names[dup.index]).sum()
out += ["## 2. Same building under different names?", "",
        f"{len(groups)} name groups collapse to the same building once case, spaces and punctuation are ignored, "
        f"covering {n_rows:,} listings ({n_rows/len(d):.1%}). Examples: " +
        "; ".join(" / ".join(v) for v in groups.head(5)) + ".", ""]

# ---------------------------------------------------------------- 3. cluster bootstrap
res = pd.read_csv(ROOT / "reports" / "resampling_results.csv")
out += ["## 3. Bootstrap by building (re-run below in 05_resampling.py after the fixes)", ""]
(ROOT / "reports" / "validation_checks.md").write_text("\n".join(out))
print("\n".join(out))
