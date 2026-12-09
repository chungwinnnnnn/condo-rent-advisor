"""Stages D and E: the arbitrage decision for every listing, and the deal screen.

Decided at checkpoint 2 (D2 + 11 improvements); framing (Sean, 9 Dec): selective arbitrage, i.e. the tool's job is
saying NO and setting the maximum lease we would sign.

  D1  Monthly profit = gross x (1 - 15.5% host fee - 3% maintenance) - cleaning x stays - utilities - internet
      - furnishing / 36 - lease.  Stays = gross / nightly rate / 2.5 nights (assumption). Lease = asking rent (Mar 2023)
      x CPI uplift x negotiation (0.95-1.00, assumption). Deposit (3.5 months) = cash tied up, not a cost.
      Gross = market median monthly revenue x bedroom factor x month-of-year factor (AirROI; Stage C for areas without
      their own market page). Costs cited in docs/ideation/arbitrage/costs.md.
  D2  Monte Carlo (seed 42): which listing we turn out to be (lognormal fitted to the market's 25th/50th/75th),
      costs triangular over low/base/high, lease negotiation. p = chance that 12 months of operating cash repays the
      furnishing. Loss if wrong L = 70% of furnishing (resale 30%) + 2 months' lease (exit); gain if right G = mean
      12-month profit of the draws that pay back. Cutoff = L / (L + G)  (Lecture 4).
  D3  Verdict: YES if p > cutoff AND base-case profit (median demand, base costs) >= 0; CLOSE CALL if not YES,
      base profit >= 0 and p > cutoff - 0.10 (checkpoint 4); NO otherwise. Areas without their own market page are capped at CLOSE CALL.
  D4  Checks: hand check (Cheras KL, 900 sq ft, lease RM 1,341) within RM 150; 4,000 vs 10,000 draws (<1% flips);
      rule of thumb "market gross >= 1.5 x lease" as a confusion table.
  D5  Sensitivities: top-quarter host (p75 as base), low-case gate, lease at the 90th percentile of its range, ramp-up
      (60% of gross in months 1-3), KL city median for KL areas.
  E   Deal screen: verdicts per 100 listings by market and mapping rule, Cheras and Kajang (rule 9); maximum lease we
      would sign by market x bedrooms; break-even gross and its percentile; top buildings; YES-unit profit and payback;
      outlook (CPI + AirROI year-on-year).

Run from repo root:  python notebooks/14_arbitrage_screen.py
  -> reports/arbitrage_analysis.md, reports/arbitrage_screen.csv (derived figures only)
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.model_selection import KFold

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.models import SEED, d, lgbm  # noqa: E402

EXT = ROOT / "data" / "external"
FAST = "--fast" in sys.argv
CPI = json.loads((ROOT / "tool" / "model_params.json").read_text())["cpi_uplift"]
FEE, MAINT, STAY, MONTHS = 0.155, 0.03, 2.5, 12
COST = {  # low, base, high (docs/ideation/arbitrage/costs.md)
    "cleaning": (70, 100, 250), "utilities": (250, 350, 450), "internet": (89, 99, 139), "furnishing": (9000, 15000, 25000)}
NEG = (0.95, 1.00)       # agreed lease / asking rent (assumption)
Z75 = norm.ppf(0.75)
out = []


def say(*a):
    s = "\n".join(str(x) for x in a); print(s, flush=True); out.append(s)


# ------------------------------------------------------------------ inputs per listing
d = d.reset_index(drop=True)
ad = pd.read_csv(EXT / "area_demand.csv")
mk = pd.read_csv(EXT / "airbnb_markets.csv")
mk["key"] = mk.market + " (" + mk.state + ")"
season_pooled = pd.read_csv(EXT / "season_pooled.csv", index_col=0).iloc[:, 0].values
# Each listing takes its area's demand row; a few listings carry the other state's label (notebook 10), so match on
# (area, region) first, then on the area alone.
key2 = ad.set_index(["area", "region"])
one = ad.drop_duplicates("area", keep=False).set_index("area")
rows = [key2.loc[(a, r)] if (a, r) in key2.index else one.loc[a] for a, r in zip(d.area, d.region)]
dm = pd.DataFrame(rows).reset_index(drop=True)
dm["region"] = [r if (a, r) in key2.index else one.loc[a, "region"] for a, r in zip(d.area, d.region)]
assert dm.region.notna().all()
for c in ["market", "rule", "p25", "p50", "p75", "adr", "demand_source", "kl_city_p50"]:
    d[c] = dm[c].values
d["own_page"] = d.demand_source.eq("market page")
d["mkey"] = np.where(d.own_page, d.market + " (" + dm.region.values + ")", "")

# Bedroom factor: the market's revenue for this bedroom count / its average annual revenue; pooled where not shown.
BED = {1: "1BR", 2: "2BR", 3: "3BR"}
ratios = {}
for r in mk.itertuples():
    b = json.loads(r.bedroom_json) if isinstance(r.bedroom_json, str) and r.bedroom_json else {}
    ratios[r.key] = {k: v["revenue_year_rm"] / r.avg_annual_revenue_rm for k, v in b.items()}
pooled = {k: float(np.median([v[k] for v in ratios.values() if k in v])) for k in ["1BR", "2BR", "3BR", "4BR"]}
bk = d.rooms.clip(1, 4).astype(int).map(lambda x: BED.get(x, "4BR"))
d["bed_factor"] = [ratios.get(m, {}).get(b, pooled[b]) for m, b in zip(d.mkey, bk)]
season = {r.key: np.array([getattr(r, f"season_{c:02d}") for c in range(1, 13)]) for r in mk.itertuples()}
d["lease"] = d.rent * CPI

say("# Stages D-E: the arbitrage decision and the deal screen", "",
    f"Listings screened: {len(d):,} (mudah.my, March 2023; rents raised ×{CPI:.3f} to {json.loads((ROOT / 'tool' / 'model_params.json').read_text())['cpi_month']}).",
    f"Bedroom factor (pooled over markets, revenue for that size / market average): "
    + ", ".join(f"{k} {v:.2f}" for k, v in pooled.items()) + ".",
    "Gross demand: source AirROI, accessed Dec 2026 (derived figures only).")

# ------------------------------------------------------------------ fair rent (Stage A) for the price edge
fair = np.zeros(len(d))
for a, b in KFold(5, shuffle=True, random_state=SEED).split(d):
    fair[b] = lgbm(d.iloc[a], d.iloc[b])
d["fair_rent"] = fair * CPI
d["edge_rm"] = d.fair_rent - d.lease


# ------------------------------------------------------------------ D1 deterministic base case
def month_profit(g, lease, adr, clean=100, util=350, net=99, furn=15000):
    """Accounting profit for one month at gross g."""
    return g * (1 - FEE - MAINT) - clean * g / adr / STAY - util - net - furn / 36 - lease


def be_gross(lease, adr, clean=100, util=350, net=99, furn=15000):
    """Gross a month at which accounting profit is zero."""
    return (lease + util + net + furn / 36) / (1 - FEE - MAINT - clean / adr / STAY)


d["g50"] = d.p50 * d.bed_factor
d["base_profit"] = month_profit(d.g50, d.lease, d.adr)
d["be_gross"] = be_gross(d.lease, d.adr)
d["sigma"] = (np.log(d.p75) - np.log(d.p25)) / (2 * Z75)
d["be_pctile"] = norm.cdf((np.log(d.be_gross / d.bed_factor) - np.log(d.p50)) / d.sigma)
d["max_lease_p50"] = d.g50 * (1 - FEE - MAINT - 100 / d.adr / STAY) - 350 - 99 - 15000 / 36
d["max_lease_p75"] = d.p75 * d.bed_factor * (1 - FEE - MAINT - 100 / d.adr / STAY) - 350 - 99 - 15000 / 36

# ------------------------------------------------------------------ D4 hand check (decisions.md, 9 Dec)
hc = month_profit(1830, 1341, 213)
say("", "## D4 Hand check (Cheras KL, 900 sq ft, lease RM 1,341, median gross RM 1,830, bedroom factor 1)", "",
    f"- Formula here: RM {hc:,.0f} a month; hand check in decisions.md: RM -1,059. Difference RM {abs(hc + 1059):,.0f} "
    f"({'within' if abs(hc + 1059) <= 150 else 'OUTSIDE'} RM 150). Break-even gross RM {be_gross(1341, 213):,.0f}.")


# ------------------------------------------------------------------ D2 Monte Carlo
def tri(rng, lo, mode, hi, n):
    return rng.triangular(lo, mode, hi, n)


def make_draws(n_draw, seed=SEED):
    """The shared draws. Rounded to float32 so the tool (tool/arbitrage_params.json) reuses exactly the same numbers."""
    rng = np.random.default_rng(seed)
    f32 = lambda a: a.astype(np.float32).astype(float)  # noqa: E731
    z = f32(rng.standard_normal(n_draw))
    costs = {k: f32(tri(rng, *v, n_draw)) for k, v in COST.items()}
    neg = f32(rng.uniform(*NEG, n_draw))
    return z, costs, neg


def simulate(n_draw, seed=SEED, demand="p50", lease_mult=1.0, ramp=False, kl_city=False):
    p, cut, gain, loss = (np.zeros(len(d)) for _ in range(4))
    z, costs, neg = make_draws(n_draw, seed)
    ramp_f = np.where(np.arange(MONTHS) < 3, 0.6, 1.0) if ramp else np.ones(MONTHS)
    for i, r in enumerate(d.itertuples()):
        med = r.kl_city_p50 if (kl_city and r.rule == "KL city average") else r.p50
        if demand == "p75":
            med = med * (r.p75 / r.p50)
        s = season.get(r.mkey, season_pooled) if r.own_page else season_pooled
        g0 = med * r.bed_factor * np.exp(r.sigma * z)                         # which listing we turn out to be
        g = g0[:, None] * s[None, :] * ramp_f[None, :]                        # draws x months
        lease = r.lease * lease_mult * neg
        cash = (g * (1 - FEE - MAINT) - costs["cleaning"][:, None] * g / r.adr / STAY
                - costs["utilities"][:, None] - costs["internet"][:, None] - lease[:, None]).sum(1)
        win = cash >= costs["furnishing"]
        L = 0.7 * costs["furnishing"] + 2 * lease
        G = cash - costs["furnishing"]
        p[i] = win.mean()
        loss[i] = L.mean()
        gain[i] = G[win].mean() if win.any() else 0.0
        cut[i] = loss[i] / (loss[i] + gain[i]) if gain[i] > 0 else 1.0
    return p, cut, gain, loss


def verdict(p, cut, base_profit, own_page):
    # Checkpoint 4 (unanimous): a unit that loses money at the base case is always NO
    v = np.where((p > cut) & (base_profit >= 0), "YES",
                 np.where((p > cut - 0.10) & (base_profit >= 0), "CLOSE CALL", "NO"))
    return np.where((v == "YES") & ~own_page, "CLOSE CALL", v)


N = 1000 if FAST else 4000
p, cut, gain, loss = simulate(N)
d["p_payback"], d["cutoff"], d["gain_if_right"], d["loss_if_wrong"] = p, cut, gain, loss
d["verdict"] = verdict(p, cut, d.base_profit.values, d.own_page.values)

if not FAST:
    p10, c10, _, _ = simulate(10000)
    flips = (verdict(p10, c10, d.base_profit.values, d.own_page.values) != d.verdict).mean()
    say("", f"Monte Carlo stability: 4,000 vs 10,000 draws change {flips:.2%} of verdicts "
        f"({'under' if flips < 0.01 else 'OVER'} the 1% limit{'' if flips < 0.01 else '; 10,000 draws used'}).")
    if flips >= 0.01:
        N = 10000  # sensitivities below use the same draw count
        d["p_payback"], d["cutoff"] = p10, c10
        d["verdict"] = verdict(p10, c10, d.base_profit.values, d.own_page.values)

# ------------------------------------------------------------------ E results
def per100(s):
    return f"{(s == 'YES').mean() * 100:.1f} / {(s == 'CLOSE CALL').mean() * 100:.1f} / {(s == 'NO').mean() * 100:.1f}"


say("", "## E1 Verdicts (YES / close call / NO per 100 listings)", "",
    f"- **All listings: {per100(d.verdict)}** ({(d.verdict == 'YES').sum():,} YES of {len(d):,}).",
    f"- Median base-case profit: RM {d.base_profit.median():,.0f} a month; share with base profit ≥ 0: "
    f"{(d.base_profit >= 0).mean():.1%}.",
    f"- Median break-even gross sits at the {d.be_pctile.median():.0%} point of its market (a unit must earn more than "
    f"{d.be_pctile.median():.0%} of local Airbnbs to break even).", "",
    "| Group | Listings | YES / close / NO per 100 | Median base profit (RM) | Median break-even percentile |", "|---|---|---|---|---|")
for name, g in [("Cheras (KL)", d[(d.area == "Cheras") & (d.region == "Kuala Lumpur")]),
                ("Cheras (Selangor)", d[(d.area == "Cheras") & (d.region == "Selangor")]),
                ("Kajang", d[d.area == "Kajang"])] + [(f"Rule: {k}", g) for k, g in d.groupby("rule")]:
    say(f"| {name} | {len(g):,} | {per100(g.verdict)} | {g.base_profit.median():,.0f} | {g.be_pctile.median():.0%} |")

say("", "By market (own market page only, 100+ listings):", "",
    "| Market | Listings | YES / close / NO per 100 | Median lease (RM) | Median max lease at median demand (RM) |", "|---|---|---|---|---|")
for k, g in d[d.own_page].groupby("mkey"):
    if len(g) >= 100:
        say(f"| {k} | {len(g):,} | {per100(g.verdict)} | {g.lease.median():,.0f} | {g.max_lease_p50.median():,.0f} |")

if (d.verdict == "YES").mean() < 0.05:
    say("", f"**Planned finding: under 5% of listings pass ({(d.verdict == 'YES').mean():.1%}).** At today's asking rents "
        "an average Airbnb does not cover the lease and running costs. The tool's value is saying NO and setting the "
        "maximum lease we would sign; the pilot is sized on this rate.")

# Maximum lease table (market x bedrooms), median and top-quarter demand
say("", "## E2 Maximum lease we would sign (break-even, base costs), by market and bedrooms", "",
    "Median demand = an average host; top quarter = if we run like a top-25% host (sensitivity, not the base).", "",
    "| Market | Bedrooms | Listings | Median asking lease (RM) | Max lease, median demand | Max lease, top-quarter demand |",
    "|---|---|---|---|---|---|")
d["beds"] = bk.values
for (k, b), g in d[d.own_page].groupby(["mkey", "beds"]):
    if len(g) >= 50:
        say(f"| {k} | {b} | {len(g):,} | {g.lease.median():,.0f} | {g.max_lease_p50.median():,.0f} | {g.max_lease_p75.median():,.0f} |")

# YES units
y = d[d.verdict == "YES"]
if len(y):
    pay = 15000 / np.maximum(y.base_profit + 15000 / 36, 1)
    say("", "## E3 YES units", "",
        f"- {len(y):,} listings in {y.prop_name.nunique():,} buildings. Base profit: median RM {y.base_profit.median():,.0f} "
        f"a month (10th-90th RM {y.base_profit.quantile(.1):,.0f}-{y.base_profit.quantile(.9):,.0f}).",
        f"- Months to repay furnishing (RM 15,000) at base: median {pay.median():.0f}.",
        f"- Chance of payback within 12 months: median {y.p_payback.median():.0%}; loss if wrong: median RM {y.loss_if_wrong.median():,.0f}.",
        "", "Top buildings by YES count:", "", "| Building | Area | YES | Median base profit (RM) |", "|---|---|---|---|")
    top = y.groupby(["prop_name", "area"]).agg(n=("verdict", "size"), prof=("base_profit", "median")).sort_values(
        ["n", "prof"], ascending=False).head(10)
    for (b, a), r in top.iterrows():
        say(f"| {b} | {a} | {r.n} | {r.prof:,.0f} |")

# ------------------------------------------------------------------ D4 rule of thumb
rot = d.g50 >= 1.5 * d.lease
say("", "## D4 Rule of thumb vs the tool (\"take it if market gross ≥ 1.5 × lease\")", "",
    "| | Tool YES | Tool close call | Tool NO |", "|---|---|---|---|",
    f"| Rule says take | {((d.verdict == 'YES') & rot).sum():,} | {((d.verdict == 'CLOSE CALL') & rot).sum():,} | {((d.verdict == 'NO') & rot).sum():,} |",
    f"| Rule says skip | {((d.verdict == 'YES') & ~rot).sum():,} | {((d.verdict == 'CLOSE CALL') & ~rot).sum():,} | {((d.verdict == 'NO') & ~rot).sum():,} |",
    "", "Read: with a 15.5% host fee and cleaning per stay, 1.5 × lease is not enough; the tool's break-even is higher.")

# ------------------------------------------------------------------ D5 sensitivities
if not FAST:
    say("", "## D5 Sensitivities (share of YES per 100 listings)", "", "| Case | YES per 100 | Close call per 100 |", "|---|---|---|")
    say(f"| Base (median demand, asking lease × 0.95-1.00) | {(d.verdict == 'YES').mean() * 100:.1f} | {(d.verdict == 'CLOSE CALL').mean() * 100:.1f} |")
    for name, kw, gross_mult in [("Top-quarter host (p75 demand)", dict(demand="p75"), d.p75 / d.p50),
                                 ("Lease at 90th percentile (+15%)", dict(lease_mult=1.15), 1.0),
                                 ("Lease negotiated 15% below asking", dict(lease_mult=0.85), 1.0),
                                 ("Ramp-up: 60% of gross in months 1-3", dict(ramp=True), 1.0),
                                 ("KL areas at the KL city median", dict(kl_city=True), 1.0)]:
        pp, cc, _, _ = simulate(N, **kw)
        lm = kw.get("lease_mult", 1.0)
        gm = np.where((d.rule == "KL city average") & kw.get("kl_city", False), d.kl_city_p50 / d.p50, 1.0) * gross_mult
        bp = month_profit(d.g50 * gm, d.lease * lm, d.adr)
        v = verdict(pp, cc, bp.values, d.own_page.values)
        say(f"| {name} | {(v == 'YES').mean() * 100:.1f} | {(v == 'CLOSE CALL').mean() * 100:.1f} |")
    lowgate = month_profit(d.p25 * d.bed_factor, d.lease, d.adr) >= 0
    say(f"| Low-case gate (also profitable at the market's 25th percentile) | {((d.verdict == 'YES') & lowgate).mean() * 100:.1f} | |")

# ------------------------------------------------------------------ outlook
from condo_rent.external import SHORT_STAY_SUBCLASSES, change_since, cpi_subclass  # noqa: E402
say("", "## E4 Outlook (not a forecast)", "")
try:
    say(f"- Rents paid (CPI 04110) since March 2023: {change_since(cpi_subclass('04110')):+.1%}.")
    for code, name in SHORT_STAY_SUBCLASSES.items():
        say(f"- {name} prices (CPI {code}) since March 2023: {change_since(cpi_subclass(code)):+.1%}.")
except Exception as e:  # network
    say(f"- CPI series not reachable ({type(e).__name__}); see notebook 10 / external.py.")
yo = mk.dropna(subset=["yoy_revenue_change_pct"])
say(f"- AirROI year-on-year revenue change, {len(yo)} markets that show it: "
    + ", ".join(f"{r.market} {r.yoy_revenue_change_pct:+.0f}%" for r in yo.itertuples()) + ".",
    "- Regulation: national short-term rental guidelines not yet in force (Oct 2026); Selangor studying a 180-night cap; "
    "building bans lawful (Federal Court, 2020). See docs/ideation/arbitrage/costs.md.")

cols = ["ads_id", "prop_name", "area", "region", "rooms", "size_sqft", "fur", "rent", "lease", "fair_rent", "edge_rm",
        "market", "rule", "demand_source", "bed_factor", "base_profit", "be_gross", "be_pctile", "max_lease_p50",
        "max_lease_p75", "p_payback", "cutoff", "gain_if_right", "loss_if_wrong", "verdict"]
if not FAST:
    d[cols + ["mkey", "own_page", "p_payback", "cutoff"]].loc[:, lambda x: ~x.columns.duplicated()].to_csv(
        ROOT / "reports" / "arbitrage_screen.csv", index=False)  # full precision: the tool's parity test reads it

    # ---------------------------------------------------------------- export for the tool (checkpoint 3, D3)
    import base64
    import hashlib
    z, costs, neg = make_draws(N)
    cols_d = [z, costs["cleaning"], costs["utilities"], costs["internet"], costs["furnishing"], neg]
    raw = np.stack(cols_d, 1).astype(np.float32).tobytes()          # row-major: draw x [z, clean, util, net, furn, neg]
    ar = d.groupby(["area", "region"]).first()
    areas = []
    for (a, rg), r in ar.iterrows():
        s_ = season.get(r.mkey, season_pooled) if r.own_page else season_pooled
        bf = [ratios.get(r.mkey, {}).get(k, pooled[k]) for k in ["1BR", "2BR", "3BR", "4BR"]]
        areas.append(dict(area=a, region=rg, n=int(((d.area == a) & (d.region == rg)).sum()),
                          market=r.market if isinstance(r.market, str) else "average of other markets",
                          rule=r.rule, source=r.demand_source, own_page=bool(r.own_page), p25=r.p25, p50=r.p50,
                          p75=r.p75, adr=r.adr, sigma=r.sigma, kl_city_p50=None if pd.isna(r.kl_city_p50) else r.kl_city_p50,
                          bed=bf, season=[float(x) for x in s_]))
    # Deal list: building-level summaries only (no listing rows)
    d["disc_be"] = np.where(d.max_lease_p50 > 0, 1 - d.max_lease_p50 / d.lease, np.nan)
    order = {"YES": 0, "CLOSE CALL": 1, "NO": 2}
    bl = d.assign(vo=d.verdict.map(order)).groupby(["prop_name", "area", "region"]).agg(
        n=("verdict", "size"), yes=("verdict", lambda v: int((v == "YES").sum())),
        close=("verdict", lambda v: int((v == "CLOSE CALL").sum())), best=("vo", "min"),
        lease=("lease", "median"), max_lease=("max_lease_p50", "median"), profit=("base_profit", "median"),
        disc=("disc_be", "median"), rule=("rule", "first")).reset_index()
    bl["best"] = bl.best.map({v: k for k, v in order.items()})
    counts = {name: {k: int((g.verdict == k).sum()) for k in order} | {"n": len(g)} for name, g in
              [("All listings", d), ("Cheras (KL)", d[(d.area == "Cheras") & (d.region == "Kuala Lumpur")]),
               ("Cheras (Selangor)", d[(d.area == "Cheras") & (d.region == "Selangor")]), ("Kajang", d[d.area == "Kajang"])]}
    ml = d[d.own_page].groupby(["mkey", "beds"]).agg(n=("lease", "size"), lease=("lease", "median"),
                                                     p50=("max_lease_p50", "median"), p75=("max_lease_p75", "median")).reset_index()
    ml = ml[ml.n >= 50]
    params = dict(
        made_by="notebooks/14_arbitrage_screen.py", seed=SEED, n_draws=N, months=MONTHS, fee=FEE, maint=MAINT, stay=STAY,
        cost=COST, neg=NEG, cpi_uplift=CPI, flip_band=0.02, close_band=0.10, lease_term=24,
        draws_b64=base64.b64encode(raw).decode(), draws_sha256=hashlib.sha256(raw).hexdigest(),
        areas=areas, deal_cols=list(bl.columns), deals=bl.round(3).astype(object).where(bl.notna(), None).values.tolist(),
        counts=counts, max_lease=ml.round(0).values.tolist(), max_lease_cols=list(ml.columns),
        rule_of_thumb=dict(take_but_tool_no=int(((d.verdict == "NO") & rot).sum()),
                           take_and_tool_yes=int(((d.verdict == "YES") & rot).sum())),
        yes_units=dict(n=int((d.verdict == "YES").sum()), buildings=int(d[d.verdict == "YES"].prop_name.nunique()),
                       profit=float(d[d.verdict == "YES"].base_profit.median())),
        bregion=d.groupby("prop_name").region.agg(lambda s_: s_.mode().iloc[0]).to_dict())
    (ROOT / "tool" / "arbitrage_params.json").write_text(json.dumps(params, separators=(",", ":"), allow_nan=False))
    say("", f"Tool parameters written: tool/arbitrage_params.json ({N:,} shared draws, sha256 {params['draws_sha256'][:12]}...).")
(ROOT / "reports" / ("arbitrage_analysis_fast.md" if FAST else "arbitrage_analysis.md")).write_text("\n".join(out) + "\n")
