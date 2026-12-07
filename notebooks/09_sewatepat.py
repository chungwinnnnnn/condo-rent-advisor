"""SewaTepat: the analysis behind the owner brief (asking rent vs range, cost of an empty week, empty or furnished).

Reuses the cleaned data, the baselines and LightGBM (chosen by the one-standard-error rule in 06_sealed_test.py).
New analyses (docs/ideation/iteration_4.md):
  N0  Estimate used in the brief: LightGBM, or LightGBM blended with the building rule when the building already has
      3+ listings. Tested on random folds (building seen) and grouped folds (new building).
  N1  Range calibration: 10th-90th range from out-of-fold errors; checked on held-out data in both designs (target 80%).
  N2  Furnishing premium within the same building: bootstrap over whole buildings, and stability by area, size, age, rent.
  N3  Over-asking: share of listings priced well above comparable units (same building, same furnishing).
  N4  Cost of an empty week and the break-even for over-asking and for furnishing, for the owner's three units.
Writes the tool's parameters (LightGBM trees, building table, ranges, premium) for tool/build_sewatepat.py.

Run from repo root:  python notebooks/09_sewatepat.py  -> reports/sewatepat_analysis.md, tool/sewatepat_params.json
Seed 42 throughout. Duplicates were removed in cleaning, before any split.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, KFold, ShuffleSplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.models import CAT, FAC, NUM, SEED, castX, cats, d, rule_building  # noqa: E402

MIN_N = 3              # building needs this many other listings before its own rents are used
CPI = json.loads((ROOT / "tool" / "model_params.json").read_text())  # written by 02_models.py (DOSM rent index)
UPLIFT, CPI_MONTH = CPI["cpi_uplift"], CPI["cpi_month"]
out = []


def say(*a):
    s = "\n".join(str(x) for x in a); print(s, flush=True); out.append(s)


def fit_lgbm(tr):
    return lgb.LGBMRegressor(objective="l1", n_estimators=600, learning_rate=0.03, random_state=SEED,
                             verbose=-1).fit(castX(tr), tr.rent)


def furnish_k(tr, te):
    """Within-building furnishing multipliers (exp of fixed-effects coefficients), fitted on tr only."""
    v = tr[tr.groupby("prop_name").fur.transform("nunique") > 1]
    X = pd.DataFrame({"full": (v.fur == "Fully Furnished").astype(float), "part": (v.fur == "Partially Furnished").astype(float),
                      "lsize": np.log(v.size_sqft), "rooms": v.rooms, "bathroom": v.bathroom, "lrent": np.log(v.rent)})
    X = X - X.groupby(v.prop_name.values).transform("mean")
    bf, bp = np.linalg.lstsq(X.drop(columns="lrent").values, X.lrent.values, rcond=None)[0][:2]
    k = lambda df: np.exp(bf * (df.fur == "Fully Furnished") + bp * (df.fur == "Partially Furnished")).values
    return k(tr), k(te), (bf, bp)


def rule_building_empty_eq(tr, te):
    """Building rule on an empty-equivalent basis: each listing's RM/sq ft is divided by its furnishing multiplier,
    the building median is taken, and the target unit's multiplier is applied back. Without this, the building's
    furnished listings pull up the estimate for an empty unit (and the reverse)."""
    k_tr, k_te, _ = furnish_k(tr, te)
    b = (tr.rent_psf / k_tr).groupby(tr.prop_name).median()
    out = te.prop_name.map(b).values * te.size_sqft.values * k_te
    return np.where(np.isnan(out), rule_building(tr, te), out)


def estimate(tr, te, w, rule=None):
    """Brief's estimate: LightGBM; where the building has >= MIN_N listings in tr, blend with the building rule (weight w)."""
    g = fit_lgbm(tr).predict(castX(te))
    b1 = (rule or rule_building_empty_eq)(tr, te)
    n = te.prop_name.map(tr.prop_name.value_counts()).fillna(0).values
    known = n >= MIN_N
    return np.where(known, w * b1 + (1 - w) * g, g), g, b1, known


def mae(e):
    return f"RM {np.mean(e):,.0f}"


ck_all = d.owner_area.values

# ------------------------------------------------------------------ N0: which estimate? (out-of-fold, 5 folds)
say("# SewaTepat analysis", "", f"{len(d):,} listings, {d.prop_name.nunique():,} buildings; Cheras+Kajang "
    f"{ck_all.sum():,} listings in {d[ck_all].prop_name.nunique()} buildings. Seed {SEED}.", "",
    "## N0. The estimate in the brief", "")
W = [0, 0.25, 0.5, 0.75, 1.0]
oof = {w: np.full(len(d), np.nan) for w in W}
b1_plain, g_r = np.full(len(d), np.nan), np.full(len(d), np.nan)  # plain building rule (mixes furnishing levels), LightGBM
known_r = np.zeros(len(d), bool)
for a, b in KFold(5, shuffle=True, random_state=SEED).split(d):
    tr, te = d.iloc[a], d.iloc[b]
    _, g, b1, known = estimate(tr, te, 0)
    for w in W:
        oof[w][b] = np.where(known, w * b1 + (1 - w) * g, g)
    b1_plain[b], g_r[b] = rule_building(tr, te), g
    known_r[b] = known
y = d.rent.values
say("Random folds (building seen). Listings whose building has 3+ other listings in the learning data "
    f"({known_r.mean():.0%} of listings):", "", "| Weight on building rule | All | Cheras+Kajang | Within ±RM 200 (C+K) |", "|---|---|---|---|")
res_w = {}
for w in W:
    e = np.abs(y - oof[w])[known_r]
    eck = np.abs(y - oof[w])[known_r & ck_all]
    res_w[w] = e.mean()
    lab = {0: "0 (LightGBM only)", 1.0: "1 (building rule only)"}.get(w, str(w))
    say(f"| {lab} | {mae(e)} | {mae(eck)} | {(eck <= 200).mean():.0%} |")
W_BEST = min(res_w, key=res_w.get)
say("", f"Best weight: **{W_BEST}**. In buildings with 3+ listings the brief uses {W_BEST:.0%} building rule + "
    f"{1 - W_BEST:.0%} LightGBM; otherwise LightGBM alone.")
empty = (d.fur == "Not Furnished").values & known_r
oof_plain = np.where(known_r, W_BEST * b1_plain + (1 - W_BEST) * g_r, g_r)
say("", "Building rule on an empty-equivalent basis (each listing's RM/sq ft divided by its same-building furnishing "
    f"multiplier, fitted on learning data only) vs the plain building median that mixes furnishing levels, both at weight {W_BEST}:", "",
    "| Building rule inside the blend | All | Cheras+Kajang | Empty listings, C+K |", "|---|---|---|---|")
for lab, o in [("Plain (mixes furnished and empty)", oof_plain), ("Empty-equivalent (used)", oof[W_BEST])]:
    e = np.abs(y - o)
    say(f"| {lab} | {mae(e[known_r])} | {mae(e[known_r & ck_all])} | {mae(e[empty & ck_all])} |")
bias = lambda o: np.median((o - y)[empty & ck_all])
say("", f"Median miss on empty Cheras+Kajang listings: plain RM {bias(oof_plain):+,.0f}, empty-equivalent RM {bias(oof[W_BEST]):+,.0f} "
    "(positive = estimate too high). The tool prices the empty unit first, so this is the case that matters.")
est_r = oof[W_BEST]

est_g = np.full(len(d), np.nan)
b1_g = np.full(len(d), np.nan)
for a, b in GroupKFold(5, shuffle=True, random_state=SEED).split(d, groups=d.prop_name):
    tr, te = d.iloc[a], d.iloc[b]
    est_g[b] = fit_lgbm(tr).predict(castX(te))
    b1_g[b] = rule_building(tr, te)
eg, eb = np.abs(y - est_g), np.abs(y - b1_g)
say("", f"Grouped folds (new building, no listings in the learning data): LightGBM {mae(eg)} vs building rule "
    f"(falls back to area) {mae(eb)}; Cheras+Kajang {mae(eg[ck_all])} vs {mae(eb[ck_all])}.")

# ------------------------------------------------------------------ N1: range calibration and its test
say("", "## N1. The 10th-90th range: does it hold 80% of rents?", "",
    "Range = estimate × (10th and 90th percentile of out-of-fold log(actual / estimate)). Calibrated on learning data only, "
    "then checked once on held-out data.", "")


def quants(r):
    return np.quantile(r, [0.10, 0.90])


rows = []
# Design B: new buildings. Same sealed 20% of buildings as 06_sealed_test.py.
i_dev, i_seal = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED).split(d, groups=d.prop_name))
dev, seal = d.iloc[i_dev], d.iloc[i_seal]
rr = []
for a, b in GroupKFold(5, shuffle=True, random_state=SEED).split(dev, groups=dev.prop_name):
    rr.append(np.log(dev.rent.values[b] / fit_lgbm(dev.iloc[a]).predict(castX(dev.iloc[b]))))
qn = quants(np.concatenate(rr))
p = fit_lgbm(dev).predict(castX(seal))
lo, hi = p * np.exp(qn[0]), p * np.exp(qn[1])
inside = (seal.rent.values >= lo) & (seal.rent.values <= hi)
ck = seal.owner_area.values
rows.append(("New building (sealed 20% of buildings)", inside.mean(), inside[ck].mean(), np.median(hi - lo), np.median((hi - lo)[ck]),
             np.abs(seal.rent.values - p)[ck].mean(), np.abs(seal.rent.values - rule_building(dev, seal))[ck].mean(), len(seal)))
# Design A: building seen. Random 20% of listings held out.
i_dev2, i_hold = next(ShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED).split(d))
dev2, hold = d.iloc[i_dev2], d.iloc[i_hold]
rk, rn = [], []
for a, b in KFold(5, shuffle=True, random_state=SEED).split(dev2):
    e, _, _, kn = estimate(dev2.iloc[a], dev2.iloc[b], W_BEST)
    r = np.log(dev2.rent.values[b] / e)
    rk.append(r[kn]); rn.append(r[~kn])
qk, qn2 = quants(np.concatenate(rk)), quants(np.concatenate(rn))
e, _, _, kn = estimate(dev2, hold, W_BEST)
b1h = rule_building(dev2, hold)  # the plain rule (B1) is the baseline the owner can use today
q = np.where(kn[:, None], qk, qn2)
lo, hi = e * np.exp(q[:, 0]), e * np.exp(q[:, 1])
inside = (hold.rent.values >= lo) & (hold.rent.values <= hi)
ck = hold.owner_area.values
rows.append(("Building seen (random 20% of listings)", inside.mean(), inside[ck].mean(), np.median(hi - lo), np.median((hi - lo)[ck]),
             np.abs(hold.rent.values - e)[ck].mean(), np.abs(hold.rent.values - b1h)[ck].mean(), len(hold)))
say("| Held-out test | Rents inside range, all | Cheras+Kajang | Median width, all | Median width, C+K | Error C+K: SewaTepat | Error C+K: building rule | Listings |",
    "|---|---|---|---|---|---|---|---|")
for r in rows:
    say(f"| {r[0]} | {r[1]:.0%} | {r[2]:.0%} | RM {r[3]:,.0f} | RM {r[4]:,.0f} | RM {r[5]:,.0f} | RM {r[6]:,.0f} | {r[7]:,} |")
ok = all(0.75 <= r[1] <= 0.85 for r in rows)
say("", f"Pass test (75-85% inside, both designs): **{'pass' if ok else 'FAIL'}**.")

# Final calibration for the tool: all data
Q_KNOWN = quants(np.log(y / est_r)[known_r])
Q_UNSEEN_R = quants(np.log(y / est_r)[~known_r])
Q_NEW = quants(np.log(y / est_g))
say(f"Tool ranges (all data): building with 3+ listings {np.expm1(Q_KNOWN[0]):+.0%} to {np.expm1(Q_KNOWN[1]):+.0%}; "
    f"new or thin building {np.expm1(Q_NEW[0]):+.0%} to {np.expm1(Q_NEW[1]):+.0%}.")

# ------------------------------------------------------------------ N2: furnishing premium, bootstrap by building
say("", "## N2. Furnishing premium within the same building", "",
    "Log rent on furnishing level, log size, rooms and bathrooms, comparing units only with others in the same building "
    "(building fixed effects, by demeaning). 90% range: 1,000 bootstrap draws of whole buildings.", "")
fe = d.copy()
fe["full"] = (fe.fur == "Fully Furnished").astype(float)
fe["part"] = (fe.fur == "Partially Furnished").astype(float)
fe["lsize"] = np.log(fe.size_sqft)
fe["lrent"] = np.log(fe.rent)
XC = ["full", "part", "lsize", "rooms", "bathroom"]
bage = fe.groupby("prop_name").completion_year.median()
bmed = fe.groupby("prop_name").rent.median()


def demean(df):
    df = df[df.groupby("prop_name").fur.transform("nunique") > 1]
    v = df[["lrent"] + XC]
    return (v - v.groupby(df.prop_name).transform("mean")).assign(b=df.prop_name.values)


def coef(dm):
    X, yv = dm[XC].values, dm.lrent.values
    return np.linalg.lstsq(X, yv, rcond=None)[0][0]


def premium_ci(df, reps=1000, seed=SEED):
    dm = demean(df)
    blds = dm.b.unique()
    groups = {b: g for b, g in dm.groupby("b")}
    rng = np.random.default_rng(seed)
    pts = []
    for _ in range(reps):
        pick = rng.choice(blds, len(blds))
        s = pd.concat([groups[b] for b in pick])
        pts.append(coef(s))
    return np.expm1(coef(dm)), np.expm1(np.percentile(pts, [5, 95])), dm.b.nunique(), len(dm)


P0, PCI, nb, nl = premium_ci(fe)
say(f"All listings: fully furnished adds **{P0:+.1%}** (90% range {PCI[0]:+.1%} to {PCI[1]:+.1%}); "
    f"{nl:,} listings in {nb:,} buildings with more than one furnishing level.", "",
    "| Group | Premium | 90% range | Buildings | Inside the overall range? |", "|---|---|---|---|---|")
groups = [
    ("Cheras + Kajang", fe.owner_area), ("Rest of KL and Selangor", ~fe.owner_area),
    ("Up to 800 sq ft", fe.size_sqft <= 800), ("Over 800 sq ft", fe.size_sqft > 800),
    ("Built before 2010", fe.prop_name.map(bage) < 2010), ("Built 2010-2017", fe.prop_name.map(bage).between(2010, 2017)),
    ("Built 2018 or later", fe.prop_name.map(bage) >= 2018),
]
t1, t2 = bmed.quantile([1 / 3, 2 / 3])
groups += [("Building median rent: lower third", fe.prop_name.map(bmed) <= t1),
           ("Building median rent: middle third", fe.prop_name.map(bmed).between(t1, t2, inclusive="right")),
           ("Building median rent: upper third", fe.prop_name.map(bmed) > t2)]
prem_groups = {}
for name, m in groups:
    pg, cig, nbg, _ = premium_ci(fe[m.values], reps=300)
    prem_groups[name] = (pg, cig)
    say(f"| {name} | {pg:+.1%} | {cig[0]:+.1%} to {cig[1]:+.1%} | {nbg:,} | {'yes' if PCI[0] <= pg <= PCI[1] else 'no'} |")
n_in = sum(PCI[0] <= v[0] <= PCI[1] for v in prem_groups.values())
say("", f"{n_in} of {len(groups)} groups fall inside the overall 90% range. Read: the premium is a share of rent that moves "
    "by group; the brief shows the Cheras + Kajang figure with its own range, not one national number.")
P_CK, PCI_CK = prem_groups["Cheras + Kajang"]

# ------------------------------------------------------------------ N3: over-asking
say("", "## N3. How often is a unit priced well above comparable units?", "",
    "Comparable = other listings in the same building with the same furnishing (at least 3). Expected rent = their median "
    "rent per sq ft × this unit's size. Asking rents, March 2023.", "")
g = d.groupby(["prop_name", "fur"])
n = g.rent_psf.transform("size") - 1
loo = np.full(len(d), np.nan)
for _, idx in g.indices.items():
    if len(idx) < MIN_N + 1:
        continue
    v = d.rent_psf.values[idx]
    for j, i in enumerate(idx):
        loo[i] = np.median(np.delete(v, j))
exp_rent = loo * d.size_sqft.values
gap = d.rent.values - exp_rent
okm = ~np.isnan(gap)
say("| Scope | Listings with 3+ comparables | Over by RM 200+ | Over by 15%+ | Median gap of those RM 200+ over | Under by RM 200+ |",
    "|---|---|---|---|---|---|")
OVER = {}
for scope, m in [("All", np.ones(len(d), bool)), ("Cheras+Kajang", ck_all)]:
    mm = okm & m
    gg, ee = gap[mm], exp_rent[mm]
    over = gg >= 200
    OVER[scope] = over.mean()
    say(f"| {scope} | {mm.sum():,} | {over.mean():.0%} | {(gg / ee >= 0.15).mean():.0%} | RM {np.median(gg[over]):,.0f} | {(gg <= -200).mean():.0%} |")
say("", "Read: these are differences in asking rents between near-identical units; the data cannot show whether the higher "
    "ones let more slowly (no time on market). That is what the pilot measures.")

# ------------------------------------------------------------------ N4: owner's three units
say("", "## N4. The owner's three units: rent, cost of an empty week, and furnishing", "",
    f"Assumed unit profiles (the brief gives none); new-building estimate (no building named); rents raised by the DOSM rent "
    f"index to {CPI_MONTH} (×{UPLIFT:.3f}). A month is 52/12 weeks.", "")
UNITS = [("Unit 1, Cheras 3-room", "Cheras", 900, 3), ("Unit 2, Cheras 2-room", "Cheras", 750, 2),
         ("Unit 3, Kajang 3-room", "Kajang", 1000, 3)]
full = fit_lgbm(d)
base_unit = dict(bathroom=2, parking=1, has_aircon=0, near_rail=0, fac_swimming_pool=1, fac_gymnasium=1,
                 fac_security=1, fac_minimart=0, property_type="Condominium")
CASES = {"low": dict(cost=20_000, life=3), "base": dict(cost=15_000, life=5), "high": dict(cost=10_000, life=6)}
say("| Unit | Empty rent (range) | One empty week | Over-ask RM 200: empty weeks that cancel 24 months of it | Furnished premium RM/month (range) | Payback on RM 15k | Furnishing net over 24 months (low / base / high) |",
    "|---|---|---|---|---|---|---|")
owner = []
for name, area, size, rooms in UNITS:
    u = pd.DataFrame([dict(base_unit, size_sqft=size, rooms=rooms, area=area, fur="Not Furnished")])
    r0 = float(full.predict(castX(u))[0]) * UPLIFT
    lo, hi = r0 * np.exp(Q_NEW[0]), r0 * np.exp(Q_NEW[1])
    week = r0 * 12 / 52
    weeks_over = 24 * 200 / ((r0 + 200) * 12 / 52)
    prem = r0 * P_CK
    nets = {c: 24 * prem - v["cost"] * 24 / (v["life"] * 12) for c, v in CASES.items()}
    owner.append(dict(unit=name, empty=r0, lo=lo, hi=hi, week=week, weeks_over=weeks_over, prem=prem,
                      prem_lo=r0 * PCI_CK[0], prem_hi=r0 * PCI_CK[1], payback=15_000 / prem, **{f"net_{c}": v for c, v in nets.items()}))
    say(f"| {name} | RM {r0:,.0f} (RM {lo:,.0f}-{hi:,.0f}) | RM {week:,.0f} | {weeks_over:.1f} weeks | RM {prem:,.0f} "
        f"(RM {r0 * PCI_CK[0]:,.0f}-{r0 * PCI_CK[1]:,.0f}) | {15_000 / prem:.0f} months | "
        f"RM {nets['low']:,.0f} / {nets['base']:,.0f} / {nets['high']:,.0f} |")
pd.DataFrame(owner).to_csv(ROOT / "reports" / "sewatepat_owner_units.csv", index=False)
say("", "Furniture cost and life: low RM 20k over 3 years, base RM 15k over 5 years, high RM 10k over 6 years "
    "(straight-line depreciation, decisions log). Net = extra rent − depreciation over 24 months; a negative net means "
    "furnishing pays only if it saves that many weeks of vacancy.")
ch = d[(d.area == "Cheras") & (d.furnished == "Not Furnished") & d.rooms.isin([2, 3])].groupby("rooms")
say("", "Why Unit 2 (smaller) is estimated slightly above Unit 1: in Cheras, empty 3-room listings ask a median "
    f"RM {ch.rent.median()[3]:,.0f} ({ch.size()[3]} listings) vs RM {ch.rent.median()[2]:,.0f} for 2-room "
    f"({ch.size()[2]}). Most 3-room units there are in older, cheaper blocks, so with no building named the number of "
    f"rooms stands in for building type. Naming the building puts {W_BEST:.0%} of the weight on that building's own RM per sq ft.")

# ------------------------------------------------------------------ Export for the tool
bd = d.groupby("prop_name")
first_mode = lambda s: s.value_counts().index[0]
btab = pd.DataFrame({
    "area": bd.area.agg(first_mode), "type": bd.property_type.agg(first_mode), "n": bd.size(),
    "bath": bd.bathroom.median(), "park": bd.parking.median(),
    **{f: bd[f].agg(lambda s: int(s.mean() >= 0.5)) for f in FAC},
})
psf = d.groupby(["prop_name", "fur"]).rent_psf.median().unstack()
k_all, _, (BF, BP) = furnish_k(d, d.iloc[:1])
bpsf = (d.rent_psf / k_all).groupby(d.prop_name).median()  # empty-equivalent building RM/sq ft (what the blend uses)
btab["psf"] = bpsf.round(3)
btab["nf"] = d[d.fur == "Not Furnished"].groupby("prop_name").size().reindex(btab.index).fillna(0).astype(int)
btab["ff"] = d[d.fur == "Fully Furnished"].groupby("prop_name").size().reindex(btab.index).fillna(0).astype(int)
btab = btab.reset_index()
dump = full.booster_.dump_model()
feat = dump["feature_names"]


def flat(node, nodes):
    i = len(nodes); nodes.append(None)
    if "leaf_value" in node:
        nodes[i] = [round(node["leaf_value"], 3)]
        return i
    f = node["split_feature"] if isinstance(node["split_feature"], int) else feat.index(node["split_feature"])
    if node["decision_type"] == "==":
        thr = [int(x) for x in str(node["threshold"]).split("||")]
    else:
        thr = round(float(node["threshold"]), 4)
    l = flat(node["left_child"], nodes); r = flat(node["right_child"], nodes)
    nodes[i] = [f, thr, l, r]
    return i


trees = []
for t in dump["tree_info"]:
    nodes = []; flat(t["tree_structure"], nodes); trees.append(nodes)
# check the JS-style evaluation reproduces LightGBM on a sample
Xs = castX(d.sample(300, random_state=SEED))
codes = Xs.copy()
for c in CAT:
    codes[c] = codes[c].cat.codes


def ev(row):
    s = 0.0
    for nodes in trees:
        i = 0
        while len(nodes[i]) > 1:
            f, thr, l, r = nodes[i]
            x = row[f]
            i = l if ((x in thr) if isinstance(thr, list) else (x <= thr)) else r
        s += nodes[i][0]
    return s


mine = np.array([ev(list(r)) for r in codes[feat].values])
gap_ev = np.max(np.abs(mine - full.predict(Xs)))
say("", f"Export check: tree walk reproduces LightGBM within RM {gap_ev:.2f} on 300 listings.")
assert gap_ev < 1.0
areas = d.groupby("area").agg(n=("rent", "size"), ck=("owner_area", "max")).reset_index()
params = {
    "features": feat, "cats": {c: list(cats[c].categories) for c in CAT}, "trees": trees,
    "w_building": W_BEST, "min_n": MIN_N,
    "q_known": [round(float(x), 4) for x in Q_KNOWN], "q_new": [round(float(x), 4) for x in Q_NEW],
    "premium_ck": [round(float(P_CK), 4), round(float(PCI_CK[0]), 4), round(float(PCI_CK[1]), 4)],
    "premium_all": [round(float(P0), 4), round(float(PCI[0]), 4), round(float(PCI[1]), 4)],
    "cpi_uplift": UPLIFT, "cpi_month": CPI_MONTH,
    "buildings": btab.values.tolist(), "building_cols": list(btab.columns),
    "areas": areas.values.tolist(), "types": sorted(d.property_type.value_counts()[lambda s: s >= 30].index),
    "test": {r[0]: dict(inside=round(r[1], 3), inside_ck=round(r[2], 3), err_ck=round(r[5]), rule_ck=round(r[6]), width_ck=round(r[4])) for r in rows},
    "over_ask_share_ck": round(float(OVER["Cheras+Kajang"]), 3),
}
(ROOT / "tool" / "sewatepat_params.json").write_text(json.dumps(params, separators=(",", ":"), default=float))
(ROOT / "reports" / "sewatepat_analysis.md").write_text("\n".join(out) + "\n")
say(f"Wrote tool/sewatepat_params.json ({(ROOT / 'tool' / 'sewatepat_params.json').stat().st_size / 1e3:,.0f} KB)")
