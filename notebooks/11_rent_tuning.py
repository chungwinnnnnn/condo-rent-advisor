"""Stage A: tune the lease-rent models (the biggest cost line in the arbitrage screen).

Decided at checkpoint 2 (docs/ideation/arbitrage/checkpoint_2.md, D2):
  T1  Small grids per model family, scored by inner 5-fold CV grouped by building on the 80% development set only.
      LightGBM and XGBoost use early stopping on a held-back 10% of the inner-training buildings (not the scored fold).
  T2  One-standard-error rule inside each family: the simplest setting within 1 SE of the family's best.
  T3  Switch rule: replace the current LightGBM (fixed settings, chosen in 06) only if a tuned model beats it by more
      than 1 SE of the paired fold differences. The sealed 20% plays no part in the choice.
  T4  Learning curve (20-100% of development buildings) for the current and the best tuned model: overfitting check.
  T5  Disclosed second look at the sealed test (it was opened once in 06): current vs best tuned, RM error,
      Cheras and Kajang separately.

Run from repo root:  nice -n 15 python notebooks/11_rent_tuning.py  -> reports/rent_tuning.md, reports/rent_tuning_grid.csv
Seed 42 throughout. Duplicates were removed in cleaning, before any split.
"""
import itertools
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, KFold
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.models import CAT, NUM, SEED, castX, d  # noqa: E402

FAST = "--fast" in sys.argv  # smoke test: 2 folds, first config of each family
out = []


def say(*a):
    s = "\n".join(str(x) for x in a); print(s, flush=True); out.append(s)


def ordinal(model):
    return make_pipeline(ColumnTransformer([("c", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), CAT)],
                                           remainder="passthrough"), model)


def es_split(tr):
    """Hold back 10% of the training buildings for early stopping, so the scored fold stays unseen."""
    a, b = next(GroupShuffleSplit(n_splits=1, test_size=0.1, random_state=SEED).split(tr, groups=tr.prop_name))
    return tr.iloc[a], tr.iloc[b]


# ------------------------------------------------------------------ model builders: fit on tr, predict te, return (pred, info)
def fit_rf(tr, te, leaf, mf, extra=False):
    M = ExtraTreesRegressor if extra else RandomForestRegressor
    m = ordinal(M(n_estimators=300, min_samples_leaf=leaf, max_features=mf, n_jobs=-1, random_state=SEED))
    return m.fit(tr[NUM + CAT], tr.rent).predict(te[NUM + CAT]), {}


def fit_lgb(tr, te, leaves, lr, mc):
    a, b = es_split(tr)
    m = lgb.LGBMRegressor(objective="l1", n_estimators=3000, learning_rate=lr, num_leaves=leaves, min_child_samples=mc,
                          random_state=SEED, verbose=-1)
    m.fit(castX(a), a.rent, eval_set=[(castX(b), b.rent)], callbacks=[lgb.early_stopping(50, verbose=False)])
    return m.predict(castX(te)), {"trees": m.best_iteration_}


def fit_lgb_current(tr, te):
    m = lgb.LGBMRegressor(objective="l1", n_estimators=600, learning_rate=0.03, random_state=SEED, verbose=-1)
    return m.fit(castX(tr), tr.rent).predict(castX(te)), {"trees": 600}


def fit_xgb(tr, te, depth, lr):
    a, b = es_split(tr)
    m = xgb.XGBRegressor(objective="reg:absoluteerror", n_estimators=3000, learning_rate=lr, max_depth=depth,
                         subsample=0.8, colsample_bytree=0.8, enable_categorical=True, tree_method="hist",
                         early_stopping_rounds=50, random_state=SEED, n_jobs=4)
    m.fit(castX(a), a.rent, eval_set=[(castX(b), b.rent)], verbose=False)
    return m.predict(castX(te)), {"trees": m.best_iteration}


def fit_nn(tr, te, hidden, alpha):
    m = make_pipeline(ColumnTransformer([("c", OneHotEncoder(handle_unknown="ignore", min_frequency=5), CAT),
                                         ("n", StandardScaler(), NUM)]),
                      MLPRegressor(hidden_layer_sizes=hidden, alpha=alpha, max_iter=400, early_stopping=True,
                                   random_state=SEED))
    return np.exp(m.fit(tr[NUM + CAT], np.log(tr.rent)).predict(te[NUM + CAT])), {}


# Each family: list of (label, kwargs, complexity). Lower complexity = simpler (used by the one-SE rule).
GRID = {
    "Random forest": [(f"leaf={l}, max_features={f}", dict(leaf=l, mf=f), f / l, fit_rf)
                      for l, f in itertools.product([1, 3, 10], [0.3, 0.5, 0.8])],
    "Extra trees": [(f"leaf={l}, max_features={f}", dict(leaf=l, mf=f, extra=True), f / l, fit_rf)
                    for l, f in itertools.product([1, 3, 10], [0.3, 0.5, 0.8])],
    "LightGBM": [(f"leaves={n}, lr={r}, min_child={c}", dict(leaves=n, lr=r, mc=c), n / c, fit_lgb)
                 for n, r, c in itertools.product([15, 31, 63], [0.03, 0.1], [10, 40])],
    "XGBoost": [(f"depth={dp}, lr={r}", dict(depth=dp, lr=r), dp, fit_xgb)
                for dp, r in itertools.product([4, 6, 8], [0.03, 0.1])],
    "Neural network": [(f"hidden={h}, alpha={a}", dict(hidden=h, alpha=a), sum(h) / (a * 1e4), fit_nn)
                       for h, a in itertools.product([(32,), (64, 32)], [1e-4, 1e-3, 1e-2])],
}
if FAST:
    GRID = {k: v[:1] for k, v in GRID.items()}

# ------------------------------------------------------------------ split (same as 06_sealed_test.py)
i_dev, i_seal = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED).split(d, groups=d.prop_name))
dev, seal = d.iloc[i_dev].reset_index(drop=True), d.iloc[i_seal].reset_index(drop=True)
assert not set(dev.prop_name) & set(seal.prop_name), "a sealed building leaked into development data"
K = 2 if FAST else 5
folds = list(GroupKFold(K).split(dev, groups=dev.prop_name))

say("# Stage A: tuning the lease-rent models", "",
    f"Development set {len(dev):,} listings / {dev.prop_name.nunique():,} buildings; sealed set {len(seal):,} / "
    f"{seal.prop_name.nunique():,} (same split as 06). Inner CV: {K} folds grouped by building (whole buildings hidden). "
    "Early stopping uses 10% of the inner-training buildings, never the scored fold. Error = mean absolute error, RM a month.",
    "" if not FAST else "**SMOKE TEST (--fast): 2 folds, one setting per family. Not for quoting.**")


def cv(fn, **kw):
    maes, info = [], []
    for a, b in folds:
        p, i = fn(dev.iloc[a], dev.iloc[b], **kw)
        maes.append(np.abs(dev.rent.values[b] - p).mean()); info.append(i)
    return np.array(maes), info


t0 = time.time()
cur, _ = cv(fit_lgb_current)
rows = [dict(family="LightGBM (current, fixed)", setting="600 trees, lr=0.03, leaves=31, min_child=20", complexity=np.nan,
             mae=cur.mean(), se=cur.std(ddof=1) / np.sqrt(K), folds=cur, trees=600)]
say("", f"Current LightGBM (fixed settings from 06): RM {cur.mean():.0f} ± {cur.std(ddof=1) / np.sqrt(K):.0f} (1 SE)")
for fam, cfgs in GRID.items():
    for label, kw, cx, fn in cfgs:
        m, info = cv(fn, **kw)
        trees = np.mean([i["trees"] for i in info]) if info and "trees" in info[0] else np.nan
        rows.append(dict(family=fam, setting=label, complexity=cx, mae=m.mean(), se=m.std(ddof=1) / np.sqrt(K), folds=m,
                         trees=trees))
        print(f"  {fam:15s} {label:36s} RM {m.mean():6.1f}  ({time.time() - t0:5.0f}s)", flush=True)
g = pd.DataFrame(rows)
g.drop(columns="folds").to_csv(ROOT / "reports" / "rent_tuning_grid.csv", index=False)

# ------------------------------------------------------------------ T2 one-SE inside each family
say("", "## T1-T2 Grid results and the one-standard-error choice per family", "",
    "| Family | Best setting | Best MAE (RM) | One-SE choice (simplest within 1 SE) | Its MAE (RM) | Trees (early stop) |",
    "|---|---|---|---|---|---|")
picks = []
for fam in GRID:
    f = g[g.family == fam]
    best = f.loc[f.mae.idxmin()]
    ok = f[f.mae <= best.mae + best.se]
    pick = ok.loc[ok.complexity.idxmin()]
    picks.append(pick)
    say(f"| {fam} | {best.setting} | {best.mae:.0f} ± {best.se:.0f} | {pick.setting} | {pick.mae:.0f} | "
        f"{'' if np.isnan(pick.trees) else f'{pick.trees:.0f}'} |")
picks = pd.DataFrame(picks)

# ------------------------------------------------------------------ T3 switch rule (paired differences vs current)
say("", "## T3 Switch rule: does any tuned model beat the current LightGBM by more than 1 SE?", "",
    "Paired by fold (same hidden buildings), so the comparison is fair.", "",
    "| Model (one-SE choice) | MAE (RM) | Gain vs current (RM) | 1 SE of the gain | Clear win? |", "|---|---|---|---|---|")
best_row, best_gain = None, 0.0
for _, r in picks.iterrows():
    diff = cur - r.folds
    gain, se = diff.mean(), diff.std(ddof=1) / np.sqrt(K)
    win = gain > se
    say(f"| {r.family}: {r.setting} | {r.mae:.0f} | {gain:+.0f} | {se:.0f} | {'yes' if win else 'no'} |")
    if win and gain > best_gain:
        best_row, best_gain = r, gain
switch = best_row is not None
say("", ("**Switch:** " + f"{best_row.family} ({best_row.setting}) beats the current LightGBM by RM {best_gain:.0f} a month, "
         "more than 1 SE. The rent export is rebuilt with it.") if switch else
    "**No switch:** no tuned model beats the current LightGBM by more than 1 SE. The current model and its export stay; "
    "notebooks 01-09 are not rerun.")

# ------------------------------------------------------------------ T4 learning curve
FIT = {"Random forest": fit_rf, "Extra trees": fit_rf, "LightGBM": fit_lgb, "XGBoost": fit_xgb, "Neural network": fit_nn}
lgb_pick = picks[picks.family == "LightGBM"].iloc[0]
cand = best_row if switch else lgb_pick
cand_kw = dict(next(kw for lab, kw, cx, fn in GRID[cand.family] if lab == cand.setting))
say("", "## T4 Learning curve: training vs validation error as the data grows (overfitting check)", "",
    f"Current LightGBM and the tuned {cand.family} ({cand.setting}). Grouped {K}-fold; a share of development buildings "
    "is used for training in each fold.", "",
    "| Share of buildings | Current: train / validation (RM) | Tuned: train / validation (RM) |", "|---|---|---|")
rng = np.random.default_rng(SEED)
for frac in ([0.2, 0.6, 1.0] if FAST else [0.2, 0.4, 0.6, 0.8, 1.0]):
    res = {"cur": ([], []), "tun": ([], [])}
    for a, b in folds:
        tr = dev.iloc[a]
        keep = rng.permutation(tr.prop_name.unique())[: max(1, int(frac * tr.prop_name.nunique()))]
        tr = tr[tr.prop_name.isin(keep)]
        te = dev.iloc[b]
        for key, fn, kw in [("cur", fit_lgb_current, {}), ("tun", FIT[cand.family], cand_kw)]:
            p_tr, _ = fn(tr, tr, **kw)
            p_te, _ = fn(tr, te, **kw)
            res[key][0].append(np.abs(tr.rent.values - p_tr).mean()); res[key][1].append(np.abs(te.rent.values - p_te).mean())
    say(f"| {frac:.0%} | {np.mean(res['cur'][0]):.0f} / {np.mean(res['cur'][1]):.0f} | "
        f"{np.mean(res['tun'][0]):.0f} / {np.mean(res['tun'][1]):.0f} |")
say("", "Read: a large, steady gap between training and validation error means the model memorises buildings it has seen; "
    "validation error still falling at 100% means more data would help.")

# ------------------------------------------------------------------ T5 disclosed second look at the sealed test
say("", "## T5 Sealed test: a disclosed second look", "",
    "The sealed 20% was opened once in 06 to report the chosen model. It is opened again here only to report, not to choose: "
    "the choice above used inner CV alone.", "",
    "| Model | Sealed MAE (RM) | Cheras + Kajang (RM) | Median abs. error (RM) | Within ±RM 200 |", "|---|---|---|---|---|")
ck = seal.area.str.contains("Cheras|Kajang", case=False).values
for name, fn, kw in [("Current LightGBM (untuned)", fit_lgb_current, {}), (f"Tuned {cand.family} ({cand.setting})", FIT[cand.family], cand_kw)]:
    p, _ = fn(dev, seal, **kw)
    e = np.abs(seal.rent.values - p)
    say(f"| {name} | {e.mean():.0f} | {e[ck].mean():.0f} | {np.median(e):.0f} | {(e <= 200).mean():.0%} |")
say("", f"Cheras + Kajang listings in the sealed set: {ck.sum()}.")

# Random-split design for the same two models (CLAUDE.md rule 2: report both designs).
say("", "Random 5-fold on the development set (buildings shared), for the same two models:")
for name, fn, kw in [("Current LightGBM", fit_lgb_current, {}), (f"Tuned {cand.family}", FIT[cand.family], cand_kw)]:
    es = []
    for a, b in KFold(K, shuffle=True, random_state=SEED).split(dev):
        p, _ = fn(dev.iloc[a], dev.iloc[b], **kw); es.append(np.abs(dev.rent.values[b] - p).mean())
    say(f"- {name}: RM {np.mean(es):.0f}")

say("", f"Run time {time.time() - t0:.0f} s.")
(ROOT / "reports" / ("rent_tuning_fast.md" if FAST else "rent_tuning.md")).write_text("\n".join(out) + "\n")
