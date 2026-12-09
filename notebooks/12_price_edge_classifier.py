"""Stage B: can a model find under-priced listings before we look at the rent? (logistic step of the course ladder)

Decided at checkpoint 2 (D2 + improvements):
  B1  Label ("price edge"): asking rent at least RM 200 AND at least 10% below the comparable rent, where comparable rent
      = median rent per sq ft of the OTHER listings in the same building with the same furnishing (at least 3) × size.
      Same leave-one-out loop as 09 N3. Only listings with 3+ comparables are labelled.
  B2  Inputs: size, rooms, bathrooms, parking, facilities, furnishing, type, area, building listing count, km to KLCC.
      Rent and rent per sq ft are left out (they define the label: leakage, Lecture 3).
  B3  Ladder: area base rate (rule) -> logistic regression -> random forest -> LightGBM -> neural network.
      Grouped 5-fold CV by building; balanced class weights where the method supports them.
  B4  Metrics: AUC, precision and recall at the cost cutoff, Brier score, reliability by decile.
      Cutoff by the cost of each mistake: wasted viewing RM 120 vs missed deal RM 480 (base) or RM 2,400 (sensitivity).
  B5  Gate: the model goes into the tool only if AUC >= base rate + 0.05 AND it costs less than both "view all" and
      "view none". Otherwise it is reported as a tested negative result and the tool shows the direct edge.

Run from repo root:  python notebooks/12_price_edge_classifier.py  -> reports/price_edge.md
Seed 42. Duplicates were removed in cleaning, before any split.
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.models import CAT, NUM, SEED, d  # noqa: E402

MIN_N, EDGE_RM, EDGE_PCT = 3, 200, 0.10
VIEW, MISS_BASE, MISS_HIGH = 120, 480, 2400
out = []


def say(*a):
    s = "\n".join(str(x) for x in a); print(s, flush=True); out.append(s)


# ------------------------------------------------------------------ B1 label (09 N3 loop)
d = d.reset_index(drop=True)
g = d.groupby(["prop_name", "fur"])
loo = np.full(len(d), np.nan)
for _, idx in g.indices.items():
    if len(idx) < MIN_N + 1:
        continue
    v = d.rent_psf.values[idx]
    for j, i in enumerate(idx):
        loo[i] = np.median(np.delete(v, j))
d["comp_rent"] = loo * d.size_sqft
d["gap"] = d.rent - d.comp_rent
lab = d[d.comp_rent.notna()].copy()
lab["edge"] = ((lab.gap <= -EDGE_RM) & (lab.gap <= -EDGE_PCT * lab.comp_rent)).astype(int)

coords = pd.read_csv(ROOT / "tool" / "area_coords.csv")
KLCC = (3.1579, 101.7116)
c1 = coords.drop_duplicates("area").set_index("area")
cc = coords.set_index(["area", "region"])
lat = [cc.lat.get((a, r), c1.lat.get(a)) for a, r in zip(lab.area, lab.region)]
lon = [cc.lon.get((a, r), c1.lon.get(a)) for a, r in zip(lab.area, lab.region)]
lab["km_to_klcc"] = 111 * np.hypot(np.array(lat) - KLCC[0], (np.array(lon) - KLCC[1]) * np.cos(np.radians(KLCC[0])))
lab["bldg_n"] = lab.groupby("prop_name").prop_name.transform("size")
X_NUM = NUM + ["bldg_n", "km_to_klcc"]
lab = lab.reset_index(drop=True)
y = lab.edge.values

say("# Stage B: a price-edge classifier", "",
    f"Labelled listings (3+ comparables in the same building and furnishing): {len(lab):,} of {len(d):,}, "
    f"in {lab.prop_name.nunique():,} buildings.",
    f"Price edge (asking rent RM {EDGE_RM}+ and {EDGE_PCT:.0%}+ below comparables): {y.sum():,} listings "
    f"({y.mean():.1%}). Cheras + Kajang: {lab[lab.area.str.contains('Cheras|Kajang')].edge.mean():.1%} of "
    f"{lab.area.str.contains('Cheras|Kajang').sum():,}.",
    "Inputs leave out rent and rent per sq ft (they define the label).")

# ------------------------------------------------------------------ B3 ladder, grouped CV
def onehot_pipe(model):
    return make_pipeline(ColumnTransformer([("c", OneHotEncoder(handle_unknown="ignore", min_frequency=5), CAT),
                                            ("n", StandardScaler(), X_NUM)]), model)


def ordinal_pipe(model):
    return make_pipeline(ColumnTransformer([("c", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), CAT)],
                                           remainder="passthrough"), model)


MODELS = {
    "Logistic regression": lambda: onehot_pipe(LogisticRegression(class_weight="balanced", max_iter=2000, C=1.0)),
    "Random forest": lambda: ordinal_pipe(RandomForestClassifier(n_estimators=300, min_samples_leaf=5, max_features=0.5,
                                                                 class_weight="balanced", n_jobs=-1, random_state=SEED)),
    "LightGBM": lambda: ordinal_pipe(lgb.LGBMClassifier(n_estimators=400, learning_rate=0.03, num_leaves=31,
                                                        class_weight="balanced", random_state=SEED, verbose=-1)),
    "Neural network": lambda: onehot_pipe(MLPClassifier(hidden_layer_sizes=(32,), alpha=1e-3, max_iter=400,
                                                        early_stopping=True, random_state=SEED)),
}
folds = list(GroupKFold(5).split(lab, groups=lab.prop_name))
P = {"Area base rate (rule)": np.zeros(len(lab))}
for name in MODELS:
    P[name] = np.zeros(len(lab))
for a, b in folds:
    tr, te = lab.iloc[a], lab.iloc[b]
    rate = tr.groupby("area").edge.mean()
    P["Area base rate (rule)"][b] = te.area.map(rate).fillna(tr.edge.mean()).values
    for name, mk in MODELS.items():
        P[name][b] = mk().fit(tr[X_NUM + CAT], tr.edge).predict_proba(te[X_NUM + CAT])[:, 1]


def cost(p, cut, miss):
    view = p > cut
    return view.sum() * VIEW + ((~view) & (y == 1)).sum() * miss, view


say("", "## B3-B4 Results (out-of-fold, whole buildings hidden)", "",
    f"Cost per 100 labelled listings: each viewing RM {VIEW}; each missed edge RM {MISS_BASE} (base: RM 200 × 12 months × "
    f"the ~20% chance the unit then passes the screen; assumption). Cutoff = cost-optimal on these folds; "
    f"\"view all\" costs RM {VIEW * 100:,} per 100, \"view none\" RM {y.mean() * 100 * MISS_BASE:,.0f}.", "",
    "| Method | AUC | Brier | Best cutoff | Precision | Recall | Cost per 100 listings (RM) |", "|---|---|---|---|---|---|---|")
base_cost = min(VIEW * len(y), y.sum() * MISS_BASE)
summ = {}
for name, p in P.items():
    auc = roc_auc_score(y, p)
    cuts = np.unique(np.quantile(p, np.linspace(0, 1, 101)))
    costs = [cost(p, c, MISS_BASE)[0] for c in cuts]
    cbest = cuts[int(np.argmin(costs))]
    c_rm, view = cost(p, cbest, MISS_BASE)
    prec = y[view].mean() if view.any() else np.nan
    rec = (view & (y == 1)).sum() / y.sum()
    summ[name] = dict(auc=auc, cost=c_rm, cut=cbest)
    say(f"| {name} | {auc:.3f} | {brier_score_loss(y, p):.3f} | {cbest:.2f} | {prec:.0%} | {rec:.0%} | "
        f"{c_rm / len(y) * 100:,.0f} |")

say("", f"Cost of the better simple policy (view all or view none): RM {base_cost / len(y) * 100:,.0f} per 100.")
say("", f"Sensitivity, missed edge RM {MISS_HIGH:,} (12 months of a RM 200 edge, no screen discount):", "",
    "| Method | Cost per 100 (RM) | View all (RM) | Precision | Recall |", "|---|---|---|---|---|")
for name, p in P.items():
    cuts = np.unique(np.quantile(p, np.linspace(0, 1, 101)))
    cbest = cuts[int(np.argmin([cost(p, c, MISS_HIGH)[0] for c in cuts]))]
    c_rm, view = cost(p, cbest, MISS_HIGH)
    say(f"| {name} | {c_rm / len(y) * 100:,.0f} | {VIEW * 100:,} | {y[view].mean() if view.any() else 0:.0%} | "
        f"{(view & (y == 1)).sum() / y.sum():.0%} |")

# ------------------------------------------------------------------ reliability of the best model
best = max(MODELS, key=lambda n: summ[n]["auc"])
q = pd.qcut(P[best], 10, labels=False, duplicates="drop")
rel = pd.DataFrame({"pred": P[best], "obs": y, "q": q}).groupby("q").agg(pred=("pred", "mean"), obs=("obs", "mean"))
say("", f"## Reliability by decile: {best}", "",
    "| Decile | Mean predicted | Observed edge rate |", "|---|---|---|")
for i, r in rel.iterrows():
    say(f"| {i + 1} | {r.pred:.0%} | {r.obs:.0%} |")
say("", "Balanced class weights push predicted chances up, so the predicted column overstates the true rate; "
    "ranking (AUC) is what matters for \"where to hunt\".")

# ------------------------------------------------------------------ B5 gate
base_auc = summ["Area base rate (rule)"]["auc"]
gate_auc = summ[best]["auc"] >= base_auc + 0.05
gate_cost = summ[best]["cost"] < base_cost
say("", "## B5 Gate: does it go into the tool?", "",
    f"- Best model: {best}, AUC {summ[best]['auc']:.3f} vs area base rate {base_auc:.3f} "
    f"({'passes' if gate_auc else 'fails'} the +0.05 test).",
    f"- Cost per 100: RM {summ[best]['cost'] / len(y) * 100:,.0f} vs the better simple policy RM "
    f"{base_cost / len(y) * 100:,.0f} ({'passes' if gate_cost else 'fails'}).",
    "", ("**In the tool:** shown as a \"where to hunt\" rank for buildings with few comparables." if gate_auc and gate_cost else
         "**Not in the tool: tested negative result.** Without the rent, the listing's features do not tell us well enough "
         "whether it is under-priced. In practice the rent is visible on every listing, so the tool shows the direct edge "
         "(asking rent vs comparables) instead."))

(ROOT / "reports" / "price_edge.md").write_text("\n".join(out) + "\n")
