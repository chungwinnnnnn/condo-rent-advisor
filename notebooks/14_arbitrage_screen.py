"""Stages D and E: the arbitrage decision for every listing, and the deal screen.

Decided at checkpoint 2 (D2 + 11 improvements); framing (Sean, 9 Dec): selective arbitrage, i.e. the tool's job is
saying NO and setting the maximum lease we would sign.

  D1  Monthly profit = gross x (1 - 15.5% host fee - 3% maintenance) - cleaning x stays - utilities - internet
      - furnishing x 70% / 36 (30% resold) - lease.  Stays = gross / nightly rate / 4 nights (12 Dec; was 2.5). Lease = asking
      rent (Mar 2023) x CPI uplift x 0.90 (10% below asking, assumption; was 0.95-1.00). Deposit (3.5 months) = cash tied up, not a cost.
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

Pipeline fixes (Sean, 10 Dec; docs/ideation/arbitrage/pipeline_review.md). The report shows the YES count before and
after each one:
  F1  Bedroom factor: market ratio where AirROI shows it, else the pooled median; 4+ rooms capped at the pooled 4BR
      value; then forced to rise (never fall) with rooms by pooling adjacent values (isotonic). The old raw ratios gave
      e.g. Puchong 4BR 3.28 vs 3BR 0.67.
  F2  Only strata units are screened (condo, apartment, service residence, studio, duplex, flat, SoHo, penthouse,
      loft); landed, "Others" and unknown types are dropped and counted.
  F3  A listing whose building name is only a place name ("Puchong") is capped at CLOSE CALL (no real building).
      The tool applies the same cap. Building key for "one unit per building" ignores word order and "apartmen".
  F4  profit_shrunk = base profit shrunk toward the YES median by n / (n + 3), n = listings in the building. Used only
      to rank units and buildings (one-listing buildings no longer top the list); verdicts are unchanged by it.
  F5  Rule of thumb at 1.5x, 2x, 2.5x and 3x the lease (published guides use 2.5-3x; Truvi).
  F6  YES counts with and without the same-council rule (1b).

Review round 5 (12 Dec, delegated by Sean):
  F8b Room lets: also capped at CLOSE CALL when the asking rent is below 57% of the median asking rent of the same
      building's listings with the same bedroom count (3+ such listings), or below 52% of the building's median asking
      rent per bedroom x bedrooms (3+ listings). Catches the Suriamas 5-room RM 850 listing (mistakes log #41).
  G3  Policy comparison for the deck: screen, 3x / 2.5x / 2x rules and "lease every listing": units, typical and
      average year-1 result a unit, total, share of picks that lose money at area-median income.
  H   Cost sensitivity: each 12 Dec cost change reverted to its 9 Dec value, one at a time and all at once
      -> reports/cost_sensitivity.md and .json.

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
from condo_rent.clean import area_only_name, building_key, strata_type_ok  # noqa: E402

EXT = ROOT / "data" / "external"
FAST = "--fast" in sys.argv
CPI = json.loads((ROOT / "tool" / "model_params.json").read_text())["cpi_uplift"]
# 12 Dec cost update (decisions.md; docs/ideation/arbitrage/costs.md). Before: 2.5 nights a stay, cleaning 70/100/250,
# utilities 250/350/450, internet 89/99/139, furniture written off to zero, lease 0.95-1.00 x asking.
FEE, MAINT, STAY, MONTHS = 0.155, 0.03, 4.0, 12   # 4 nights a stay: KL averages 4.6 (Airbtics) and 4.8-5.5 (bnbcalc); 4 is below both
COST = {  # low, base, high (docs/ideation/arbitrage/costs.md)
    "cleaning": (50, 69, 100), "utilities": (250, 300, 450), "internet": (89, 89, 139), "furnishing": (9000, 15000, 25000)}
NEG = (0.90, 0.90)       # agreed lease / asking rent: 10% below asking (assumption: an owner's agent fee + empty months)
LEASE_K = sum(NEG) / 2   # the base case's lease factor
RESALE = 0.30            # furniture sold for 30% at the end (costs.md; the money model already used it)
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
BEDS = ["1BR", "2BR", "3BR", "4BR"]


def isotonic(v):
    """Pool adjacent values until the list never falls (unweighted pool-adjacent-violators)."""
    blocks = [[x, 1] for x in v]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] > blocks[i + 1][0]:
            a, b = blocks[i], blocks.pop(i + 1)
            a[0], a[1] = (a[0] * a[1] + b[0] * b[1]) / (a[1] + b[1]), a[1] + b[1]
            i = max(i - 1, 0)
        else:
            i += 1
    return [m for m, n in blocks for _ in range(n)]


def bed_factors(mkey):
    """F1: the four bedroom factors used for a market (1BR..4BR+)."""
    f = [ratios.get(mkey, {}).get(k, pooled[k]) for k in BEDS]
    f[3] = min(f[3], pooled["4BR"])
    return isotonic(f)


bk = d.rooms.clip(1, 4).astype(int).map(lambda x: BED.get(x, "4BR"))
d["bed_factor_old"] = [ratios.get(m, {}).get(b, pooled[b]) for m, b in zip(d.mkey, bk)]
BF = {m: bed_factors(m) for m in set(d.mkey)}
d["bed_factor"] = [BF[m][BEDS.index(b)] for m, b in zip(d.mkey, bk)]
d["beds"] = bk.values                                   # set before the type filter drops rows
# F2, F3: unit type and building identity
d["type_ok"] = strata_type_ok(d.property_type.astype(str))
d["area_only"] = area_only_name(d.prop_name, d.area.unique())
d["bkey"] = d.prop_name.map(building_key)
season = {r.key: np.array([getattr(r, f"season_{c:02d}") for c in range(1, 13)]) for r in mk.itertuples()}
d["lease"] = d.rent * CPI

say("# Stages D-E: the arbitrage decision and the deal screen", "",
    f"Listings screened: {len(d):,} (mudah.my, March 2023; rents raised ×{CPI:.3f} to {json.loads((ROOT / 'tool' / 'model_params.json').read_text())['cpi_month']}).",
    f"Bedroom factor (pooled over markets, revenue for that size / market average): "
    + ", ".join(f"{k} {v:.2f}" for k, v in pooled.items()) + ".",
    "Gross demand: source AirROI, accessed Dec 2026 (derived figures only).",
    f"F1 bedroom factor: 4+ rooms capped at {pooled['4BR']:.2f}; factors forced to rise with rooms. Listings whose factor "
    f"changed: {(abs(d.bed_factor - d.bed_factor_old) > 1e-9).mean():.1%}; median change for those: "
    f"{(d.bed_factor / d.bed_factor_old - 1)[abs(d.bed_factor - d.bed_factor_old) > 1e-9].median():+.0%}.")

# ------------------------------------------------------------------ fair rent (Stage A) for the price edge
fair = np.zeros(len(d))
for a, b in KFold(5, shuffle=True, random_state=SEED).split(d):
    fair[b] = lgbm(d.iloc[a], d.iloc[b])
d["fair_rent"] = fair * CPI
d["edge_rm"] = d.fair_rent - d.lease


# ------------------------------------------------------------------ D1 deterministic base case
def month_profit(g, lease, adr, clean=69, util=300, net=89, furn=15000, k=LEASE_K, resale=RESALE, stay=STAY):
    """Accounting profit for one month at gross g. `lease` is the asking lease (2026); we pay k x lease.
    Furniture is used up over 36 months, net of what it sells for at the end."""
    return g * (1 - FEE - MAINT) - clean * g / adr / stay - util - net - furn * (1 - resale) / 36 - lease * k


def be_gross(lease, adr, clean=69, util=300, net=89, furn=15000, k=LEASE_K, resale=RESALE, stay=STAY):
    """Gross a month at which accounting profit is zero."""
    return (lease * k + util + net + furn * (1 - resale) / 36) / (1 - FEE - MAINT - clean / adr / stay)


d["g50"] = d.p50 * d.bed_factor
d["base_profit"] = month_profit(d.g50, d.lease, d.adr)
d["be_gross"] = be_gross(d.lease, d.adr)
d["sigma"] = (np.log(d.p75) - np.log(d.p25)) / (2 * Z75)
d["be_pctile"] = norm.cdf((np.log(d.be_gross / d.bed_factor) - np.log(d.p50)) / d.sigma)
_FIX = 300 + 89 + 15000 * (1 - RESALE) / 36   # base utilities + internet + furniture used up (lease we pay = max)
d["max_lease_p50"] = d.g50 * (1 - FEE - MAINT - 69 / d.adr / STAY) - _FIX
d["max_lease_p75"] = d.p75 * d.bed_factor * (1 - FEE - MAINT - 69 / d.adr / STAY) - _FIX

# ------------------------------------------------------------------ D4 hand check (decisions.md, 9 Dec)
OLD = dict(clean=100, util=350, net=99, k=1.0, resale=0.0, stay=2.5)   # the 9 Dec costs the hand check was done with
hc = month_profit(1830, 1341, 213, **OLD)
say("", "## D4 Hand check (Cheras KL, 900 sq ft, lease RM 1,341, median gross RM 1,830, bedroom factor 1)", "",
    f"- Formula here: RM {hc:,.0f} a month; hand check in decisions.md: RM -1,059. Difference RM {abs(hc + 1059):,.0f} "
    f"({'within' if abs(hc + 1059) <= 150 else 'OUTSIDE'} RM 150). Break-even gross RM {be_gross(1341, 213, **OLD):,.0f} (9 Dec costs); "
    f"with the 12 Dec costs the same unit makes RM {month_profit(1830, 1341, 213):,.0f}.")


# ------------------------------------------------------------------ D2 Monte Carlo
def tri(rng, lo, mode, hi, n):
    return rng.triangular(lo, mode, hi, n)


def make_draws(n_draw, seed=SEED, cost=None, neg_range=None):
    """The shared draws. Rounded to float32 so the tool (tool/arbitrage_params.json) reuses exactly the same numbers.
    cost / neg_range: other cost ranges (section H only); default the base ranges."""
    rng = np.random.default_rng(seed)
    f32 = lambda a: a.astype(np.float32).astype(float)  # noqa: E731
    z = f32(rng.standard_normal(n_draw))
    costs = {k: f32(tri(rng, *v, n_draw)) for k, v in (cost or COST).items()}
    neg = f32(rng.uniform(*(neg_range or NEG), n_draw))
    return z, costs, neg


def simulate(n_draw, seed=SEED, demand="p50", lease_mult=1.0, ramp=False, kl_city=False, bed="bed_factor", gmult=None, extra=False,
             cost=None, neg_range=None, stay=STAY):
    """gmult: per-listing multiple on gross (G2 stress test). extra=True also returns the expected 12-month profit
    (operating cash minus 12 months of furniture used up) and the chance that it is negative.
    cost, neg_range, stay: other cost assumptions (section H, cost sensitivity); defaults are the base case."""
    p, cut, gain, loss, m12, plose, med12 = (np.zeros(len(d)) for _ in range(7))
    gm_all = np.ones(len(d)) if gmult is None else np.asarray(gmult, float)
    z, costs, neg = make_draws(n_draw, seed, cost, neg_range)
    ramp_f = np.where(np.arange(MONTHS) < 3, 0.6, 1.0) if ramp else np.ones(MONTHS)
    for i, (r, bf) in enumerate(zip(d.itertuples(), d[bed].values)):
        med = r.kl_city_p50 if (kl_city and r.rule == "KL city average") else r.p50
        if demand == "p75":
            med = med * (r.p75 / r.p50)
        s = season.get(r.mkey, season_pooled) if r.own_page else season_pooled
        g0 = med * bf * gm_all[i] * np.exp(r.sigma * z)             # which listing we turn out to be
        g = g0[:, None] * s[None, :] * ramp_f[None, :]                        # draws x months
        lease = r.lease * lease_mult * neg
        cash = (g * (1 - FEE - MAINT) - costs["cleaning"][:, None] * g / r.adr / stay
                - costs["utilities"][:, None] - costs["internet"][:, None] - lease[:, None]).sum(1)
        win = cash >= costs["furnishing"]
        L = 0.7 * costs["furnishing"] + 2 * lease
        G = cash - costs["furnishing"]
        p[i] = win.mean()
        loss[i] = L.mean()
        gain[i] = G[win].mean() if win.any() else 0.0
        cut[i] = loss[i] / (loss[i] + gain[i]) if gain[i] > 0 else 1.0
        if extra:
            yr = cash - costs["furnishing"] * (1 - RESALE) * MONTHS / 36
            m12[i], plose[i], med12[i] = yr.mean(), (yr < 0).mean(), np.median(yr)
    return (p, cut, gain, loss, m12, plose, med12) if extra else (p, cut, gain, loss)


# F7 (10 Dec hand check): Petaling Jaya City Council (MBPJ) licenses short stays ("rumah penginapan") only in
# serviced apartments / SOHO, SOVO / SOFO, or residential units gazetted as limited-commercial zones; low-cost,
# PPR, PR1MA, Rumah SelangorKu and affordable units are never allowed. Source: MBPJ "Garis panduan bagi menjalankan
# aktiviti penginapan komersil di bangunan kediaman (rumah penginapan)", approved 27 Nov 2019,
# https://www.mbpj.gov.my/sites/default/files/garis_panduan_rumah_penginapan_mbpj_2024.pdf (pp. 5-6).
# Our data has no zoning, so in MBPJ areas only Service Residence and Studio listings may be YES or CLOSE CALL.
MBPJ_AREAS = {"Petaling Jaya", "Kota Damansara", "Damansara Damai", "Ara Damansara", "Bandar Sri Damansara",
              "Damansara Perdana", "Kelana Jaya", "Bandar Utama", "Mutiara Damansara", "Damansara Jaya"}
MBPJ_TYPES_OK = {"Service Residence", "Studio"}


# F8 (10 Dec hand check): the top "YES units" were rooms let in shared units but listed as whole units (e.g. 5 rooms,
# 910 sq ft, fully furnished, RM 500). An asking rent below half of the building's usual RM/sq ft x size is treated
# as a likely room let: YES is capped at CLOSE CALL ("check it is the whole unit"). Building RM/sq ft and the
# minimum count are the ones the tool uses (tool/sewatepat_params.json, notebooks/09), so both apply the same rule.
ROOM_RATIO = 0.5
_S = json.loads((ROOT / "tool" / "sewatepat_params.json").read_text())
_BPSF = {r[0]: (r[_S["building_cols"].index("psf")], r[_S["building_cols"].index("n")]) for r in _S["buildings"]}


# F8b (12 Dec, review round 5): the RM/sq ft test above missed Suriamas, 5 rooms, 1,300 sq ft, fully furnished, RM 850
# (mistakes log #41), by RM 7, because the building's RM/sq ft is an empty-unit figure while its other listings are
# furnished 4-room units at RM 1,950-2,300. Two more tests on the building's own asking rents (2026 terms, lease column):
# below ROOM_RATIO_BED x the median of its listings with the same bedroom count (4+ rooms pooled, as in the tool's
# input; at least ROOM_MIN_N such listings), or below ROOM_RATIO_PERBED x its median asking rent per bedroom x bedrooms
# (at least ROOM_MIN_N listings). Ratios set at 0.55 / 0.50 by the round-5 fix list, then raised only as far as needed to
# catch the six likely room lets the quant review lists in the best 300 (M Vertica RM 1,400 is 0.56 of its same-bedroom
# median; Symphony Tower RM 850 is 0.515 of its per-bedroom median); an ordinary cheap unit such as Taman Cheras Awana
# (2 rooms, 517 sq ft, RM 500 in 2023) is not flagged. Building figures come from the strata listings only (F2) and are
# exported to the tool (room_b), so both apply the same numbers.
ROOM_RATIO_BED, ROOM_RATIO_PERBED, ROOM_MIN_N = 0.57, 0.52, 3
_kk = d[d.type_ok].assign(rg=lambda x: x.rooms.clip(1, 4).astype(int), rpb=lambda x: x.lease / x.rooms.clip(lower=1))
_bn = _kk.groupby("prop_name").lease.size()
_bpb = _kk.groupby("prop_name").rpb.median()
_brg = _kk.groupby(["prop_name", "rg"]).lease.agg(["median", "size"])
ROOM_B = {n: [float(_bpb[n]), [float(_brg.loc[(n, k), "median"]) if (n, k) in _brg.index and _brg.loc[(n, k), "size"] >= ROOM_MIN_N
                                else None for k in (1, 2, 3, 4)]] for n in _bn[_bn >= ROOM_MIN_N].index}


def room_let(which="all"):
    """True where the listing looks like a single room let as a whole unit (F8, F8b). which: "psf" = the F8 RM/sq ft
    test only; "all" = F8 or F8b."""
    ps = d.prop_name.map(lambda n: _BPSF.get(n, (np.nan, 0))[0]).astype(float)
    nn = d.prop_name.map(lambda n: _BPSF.get(n, (np.nan, 0))[1]).astype(float)
    old = ((nn >= _S["min_n"]) & (d.rent < ROOM_RATIO * ps * d.size_sqft)).values
    if which == "psf":
        return old
    rg = d.rooms.clip(1, 4).astype(int).values
    mbed = np.array([(ROOM_B[n][1][k - 1] if n in ROOM_B else None) for n, k in zip(d.prop_name, rg)], dtype=float)
    mpb = d.prop_name.map(lambda n: ROOM_B[n][0] if n in ROOM_B else np.nan).astype(float).values
    bed = d.lease.values < ROOM_RATIO_BED * mbed                      # NaN (fewer than 3 listings) compares False
    perbed = d.lease.values < ROOM_RATIO_PERBED * mpb * d.rooms.clip(lower=1).values
    return old | bed | perbed


def council_bar():
    """True where the council rule bars short stays (F7)."""
    return (d.area.isin(MBPJ_AREAS) & (d.region == "Selangor") & ~d.property_type.astype(str).isin(MBPJ_TYPES_OK)).values


def verdict(p, cut, base_profit, ok, bar=None, room="all"):
    """ok: may be YES (own market page and a real building name, F3); otherwise YES is capped at CLOSE CALL.
    bar: the council rule forbids short stays (F7) -> always NO. Default: council_bar() on the current rows.
    room: which room-let test caps YES ("all" = F8 + F8b; "psf" = F8 only, to count what F8b moves)."""
    # Checkpoint 4 (unanimous): a unit that loses money at the base case is always NO
    v = np.where((p > cut) & (base_profit >= 0), "YES",
                 np.where((p > cut - 0.10) & (base_profit >= 0), "CLOSE CALL", "NO"))
    v = np.where((v == "YES") & ~ok, "CLOSE CALL", v)
    if bar is None:
        v = np.where((v == "YES") & room_let(room), "CLOSE CALL", v)
    return np.where(council_bar() if bar is None else bar, "NO", v)


def ok_yes():
    return (d.own_page & ~d.area_only).values


N = 1000 if FAST else 4000
# Step-by-step YES counts (F1-F3), on all cleaned listings, before the type filter drops rows
po, co, _, _ = simulate(N, bed="bed_factor_old")
bp_old = month_profit(d.p50 * d.bed_factor_old, d.lease, d.adr)
NOBAR = np.zeros(len(d), bool)
v_old = verdict(po, co, bp_old.values, d.own_page.values, NOBAR)
p, cut, gain, loss = simulate(N)
v_f1 = verdict(p, cut, d.base_profit.values, d.own_page.values, NOBAR)
v_f3 = verdict(p, cut, d.base_profit.values, ok_yes(), NOBAR)
v_f7 = verdict(p, cut, d.base_profit.values, ok_yes())
v_f8psf = verdict(p, cut, d.base_profit.values, ok_yes(), room="psf")   # before F8b (as committed on 12 Dec)
steps = [("Before the fixes (as in the 9 Dec deck)", v_old, np.ones(len(d), bool)),
         ("+ F1 bedroom factor", v_f1, np.ones(len(d), bool)),
         ("+ F2 strata units only", v_f1, d.type_ok.values),
         ("+ F3 place-name buildings capped", v_f3, d.type_ok.values),
         ("+ F7 Petaling Jaya council rule and F8 likely room lets capped (RM/sq ft test)", v_f8psf, d.type_ok.values),
         ("+ F8b same-building rent tests (12 Dec, review round 5)", v_f7, d.type_ok.values)]
say("", "## F Pipeline fixes: YES count after each step (10 Dec)", "",
    "| Step | Listings screened | YES | YES per 100 | YES buildings |", "|---|---|---|---|---|")
for name, v, keep in steps:
    yy = (v == "YES") & keep
    say(f"| {name} | {keep.sum():,} | {yy.sum():,} | {yy.sum() / keep.sum() * 100:.1f} | {d.bkey[yy].nunique():,} |")
pt = d.groupby(d.property_type.astype(str)).agg(n=("type_ok", "size"), kept=("type_ok", "first"))
say("", "F2 property types: kept " + ", ".join(f"{k} {r.n:,}" for k, r in pt[pt.kept].iterrows())
    + "; dropped " + (", ".join(f"{k} {r.n:,}" for k, r in pt[~pt.kept].iterrows()) or "none") + ".",
    f"F3 listings with a place name as building: {d.area_only.sum():,}.",
    f"F8b (asking rent < {ROOM_RATIO_BED:g} x the building's same-bedroom median, or < {ROOM_RATIO_PERBED:g} x its per-bedroom "
    f"median x bedrooms; {ROOM_MIN_N}+ listings): moves {((v_f8psf == 'YES') & (v_f7 != 'YES') & d.type_ok.values).sum():,} YES units "
    "to close call: " + "; ".join(f"{r.prop_name} {int(r.rooms)} rooms RM {r.rent:,.0f}" for r in
                                  d[(v_f8psf == "YES") & (v_f7 != "YES") & d.type_ok.values].sort_values("rent").itertuples()) + ".")
d["p_payback"], d["cutoff"], d["gain_if_right"], d["loss_if_wrong"] = p, cut, gain, loss
d["verdict"] = v_f7
d = d[d.type_ok].reset_index(drop=True)                 # F2: the screen continues with strata units only

if not FAST:
    p10, c10, _, _ = simulate(10000)
    flips = (verdict(p10, c10, d.base_profit.values, ok_yes()) != d.verdict).mean()
    say("", f"Monte Carlo stability: 4,000 vs 10,000 draws change {flips:.2%} of verdicts "
        f"({'under' if flips < 0.01 else 'OVER'} the 1% limit{'' if flips < 0.01 else '; 10,000 draws used'}).")
    if flips >= 0.01:
        N = 10000  # sensitivities below use the same draw count
        d["p_payback"], d["cutoff"] = p10, c10
        d["verdict"] = verdict(p10, c10, d.base_profit.values, ok_yes())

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
for (k, b), g in d[d.own_page].groupby(["mkey", "beds"]):
    if len(g) >= 50:
        say(f"| {k} | {b} | {len(g):,} | {g.lease.median():,.0f} | {g.max_lease_p50.median():,.0f} | {g.max_lease_p75.median():,.0f} |")

# F4: shrunk profit for ranking only
n_b = d.groupby("bkey").bkey.transform("size")
w_b = n_b / (n_b + 3)
yes_med = d.loc[d.verdict == "YES", "base_profit"].median() if (d.verdict == "YES").any() else 0.0
d["n_building"] = n_b
d["profit_shrunk"] = w_b * d.base_profit + (1 - w_b) * yes_med

# YES units
y = d[d.verdict == "YES"]
if len(y):
    pay = 15000 / np.maximum(y.base_profit + 15000 * (1 - RESALE) / 36, 1)
    say("", "## E3 YES units", "",
        f"- {len(y):,} listings in {y.bkey.nunique():,} buildings. Base profit: median RM {y.base_profit.median():,.0f} "
        f"a month (10th-90th RM {y.base_profit.quantile(.1):,.0f}-{y.base_profit.quantile(.9):,.0f}).",
        f"- Months to repay furnishing (RM 15,000) at base: median {pay.median():.0f}.",
        f"- Over the first 24-month lease, if it is not renewed (furniture sold at 30% after 24 months): median "
        f"RM {(y.base_profit + 15000 * (1 - RESALE) / 36 - 15000 * (1 - RESALE) / 24).median():,.0f} a month; the furniture "
        "is repaid only if the lease renews.",
        f"- Chance of payback within 12 months: median {y.p_payback.median():.0%}; loss if wrong: median RM {y.loss_if_wrong.median():,.0f}.",
        f"- YES buildings with a single listing: {(y.groupby('bkey').n_building.first() == 1).sum():,} of {y.bkey.nunique():,}.",
        f"- F6 without the same-council rule (1b): {(~y.rule.str.startswith('1b')).sum():,} YES in "
        f"{y[~y.rule.str.startswith('1b')].bkey.nunique():,} buildings (with it: {len(y):,} in {y.bkey.nunique():,}).",
        "", "Top buildings (one row per building key; ranked by shrunk profit, F4):", "",
        "| Building | Area | Listings | YES | Median base profit (RM) | Shrunk profit (RM) |", "|---|---|---|---|---|---|")
    top = y.groupby("bkey").agg(name=("prop_name", lambda s_: s_.mode().iloc[0]), area=("area", "first"),
                                n=("n_building", "first"), yes=("verdict", "size"), prof=("base_profit", "median"),
                                shr=("profit_shrunk", "median")).sort_values("shr", ascending=False).head(10)
    for _, r in top.iterrows():
        say(f"| {r['name']} | {r.area} | {r.n} | {r.yes} | {r.prof:,.0f} | {r.shr:,.0f} |")

    # E3b lease term and break-even (added 13 Dec, Kaiden: how long a lease must run so that a landlord who does not
    # renew cannot leave a unit at a loss). Per unit at the base case and area-median income: operating cash a month =
    # base profit + the furniture wear already in it (RM 15,000 x 70% / 36). Money a unit cannot get back = furniture x 70%
    # (sold at 30%) + RM 500 setup (notebook 03's assumption); the deposit comes back. Break-even month = that money /
    # operating cash. Furniture RM 15,000 (base) and RM 25,000 (notebook 03's low case). "Best 300" = the 300 YES units
    # with the highest shrunk profit, as in notebook 03's scale run. No slow first months and no month-to-month noise,
    # so real break-even is later.
    SETUP_UNIT, TERM_M = 500, (24, 36, 48, 60)
    cash_m = y.base_profit + 15000 * (1 - RESALE) / 36
    best = y.assign(cash_m=cash_m).sort_values("profit_shrunk", ascending=False).head(300)
    lease_be = dict(made_by="notebooks/14_arbitrage_screen.py (section E3b)", setup=SETUP_UNIT, resale=RESALE, groups={})
    say("", "## E3b Lease term and break-even per unit (added 13 Dec)", "",
        "Break-even month = (furniture x 70% + RM 500 setup) / operating cash a month (base case, area-median income; "
        "deposit returned). Profit over a term = operating cash x months minus that money. No slow start and no noise.", "",
        "| Units | Furniture (RM) | Operating cash a month, median (RM) | Break-even month: median / 75th / 90th pct | "
        "Repaid within 24 / 36 months | Profit over 24 / 36 / 48 / 60 months, median (RM) | In profit at 36 months |",
        "|---|---|---|---|---|---|---|")
    for gname, g_ in (("all YES", y.assign(cash_m=cash_m)), ("best 300", best)):
        for furn in (15000, 25000):
            sunk = furn * (1 - RESALE) + SETUP_UNIT
            be_m = sunk / np.maximum(g_.cash_m, 1)
            prof = {T: g_.cash_m * T - sunk for T in TERM_M}
            row = dict(n=len(g_), furniture=furn, cash_p50=float(g_.cash_m.median()),
                       be_p50=float(be_m.median()), be_p75=float(be_m.quantile(.75)), be_p90=float(be_m.quantile(.9)),
                       within24=float((be_m <= 24).mean()), within36=float((be_m <= 36).mean()),
                       **{f"profit{T}_p50": float(prof[T].median()) for T in TERM_M},
                       **{f"profit{T}_p10": float(prof[T].quantile(.1)) for T in TERM_M},
                       **{f"in_profit{T}": float((prof[T] > 0).mean()) for T in TERM_M})
            lease_be["groups"][f"{gname}, furniture {furn}"] = row
            say(f"| {gname} ({len(g_):,}) | {furn:,} | {row['cash_p50']:,.0f} | {row['be_p50']:.0f} / {row['be_p75']:.0f} / "
                f"{row['be_p90']:.0f} | {row['within24']:.0%} / {row['within36']:.0%} | "
                + " / ".join(f"{row[f'profit{T}_p50']:,.0f}" for T in TERM_M) + f" | {row['in_profit36']:.0%} |")
    say("", "Read: a 2-year lease the landlord does not renew repays the furniture in the best 300 only at the base cost; at "
        "RM 25,000 it needs about 3 years. Profit comes from the months after break-even, so the option to extend must be ours.")
    if not FAST:
        (ROOT / "reports" / "lease_breakeven.json").write_text(json.dumps(lease_be, indent=1))

# ------------------------------------------------------------------ D4 rule of thumb (F5: several multiples)
rot = d.g50 >= 1.5 * d.lease                           # kept for the tool export
say("", "## D4 Rules of thumb vs the tool (\"take it if market gross ≥ k × lease\")", "",
    "Published guides use 2.5-3x (Truvi: \"at least 2.5 to 3 times your monthly rent ... Below 2x, you're very likely "
    "losing money\"). 1.5x was our own assumption.", "",
    "| Rule | Rule says take | of which tool YES | tool close call | tool NO | of the rule's picks, base-case loss |",
    "|---|---|---|---|---|---|")
for k in (1.5, 2.0, 2.5, 3.0):
    t = d.g50 >= k * d.lease
    say(f"| {k:g}x | {t.sum():,} | {((d.verdict == 'YES') & t).sum():,} | {((d.verdict == 'CLOSE CALL') & t).sum():,} | "
        f"{((d.verdict == 'NO') & t).sum():,} | {(t & (d.base_profit < 0)).sum() / max(t.sum(), 1):.0%} |")
say("", "Read: the rule's picks that lose money at the base case are the units a rule of thumb would wrongly lease. "
    "Units the tool takes but a rule skips show where the tool is less strict than the rule.")

# ------------------------------------------------------------------ D5 sensitivities
if not FAST:
    say("", "## D5 Sensitivities (share of YES per 100 listings)", "", "| Case | YES per 100 | Close call per 100 |", "|---|---|---|")
    say(f"| Base (median demand, asking lease × 0.90) | {(d.verdict == 'YES').mean() * 100:.1f} | {(d.verdict == 'CLOSE CALL').mean() * 100:.1f} |")
    for name, kw, gross_mult in [("Top-quarter host (p75 demand)", dict(demand="p75"), d.p75 / d.p50),
                                 ("Lease at 90th percentile (+15%)", dict(lease_mult=1.15), 1.0),
                                 ("Lease negotiated 15% below asking", dict(lease_mult=0.85 / LEASE_K), 1.0),
                                 ("Ramp-up: 60% of gross in months 1-3", dict(ramp=True), 1.0),
                                 ("KL areas at the KL city median", dict(kl_city=True), 1.0)]:
        pp, cc, _, _ = simulate(N, **kw)
        lm = kw.get("lease_mult", 1.0)
        gm = np.where((d.rule == "KL city average") & kw.get("kl_city", False), d.kl_city_p50 / d.p50, 1.0) * gross_mult
        bp = month_profit(d.g50 * gm, d.lease * lm, d.adr)
        v = verdict(pp, cc, bp.values, ok_yes())
        say(f"| {name} | {(v == 'YES').mean() * 100:.1f} | {(v == 'CLOSE CALL').mean() * 100:.1f} |")
    relr = (d.lease / d.groupby(["market", "beds"]).lease.transform("median")).values
    for beta in (0.25, 0.5):
        gmb = relr ** beta
        pp, cc, _, _ = simulate(N, gmult=gmb)
        v = verdict(pp, cc, month_profit(d.g50 * gmb, d.lease, d.adr).values, ok_yes())
        say(f"| Income rises with relative rent (^{beta:g}; review A2) | {(v == 'YES').mean() * 100:.1f} | {(v == 'CLOSE CALL').mean() * 100:.1f} |")
    lowgate = month_profit(d.p25 * d.bed_factor, d.lease, d.adr) >= 0
    say(f"| Low-case gate (also profitable at the market's 25th percentile) | {((d.verdict == 'YES') & lowgate).mean() * 100:.1f} | |")

# ------------------------------------------------------------------ G: the decision against simple rules, and in money
# Gap found in the 10 Dec review: the verdict has no outcome data, so it cannot be scored on a test set. What can be
# done now: (G1) compare the screen with the rules an operator would use today, in RM, under our income assumption;
# (G2) repeat the comparison in a world where our income assumption is wrong, i.e. a unit's Airbnb income rises with
# its rent relative to similar units in its market (income x (lease / market median lease for the same bedrooms)^beta).
# Decisions are always made with the screen's own figures; only the "true" income used to score them changes, so G2
# is a fair stress test of the screen, not a second fit. The pilot remains the only real outcome test.
if not FAST:
    rel = (d.lease / d.groupby(["market", "beds"]).lease.transform("median")).fillna(1.0)   # no market: neutral
    bar = council_bar()
    POL = [("Screen: YES", (d.verdict == "YES").values)] + [
        (f"Rule: income ≥ {k:g} × lease", (d.g50 >= k * d.lease).values & ~bar) for k in (3.0, 2.5, 2.0, 1.5)] + [
        ("Lease every listing", ~bar)]
    say("", "## G The decision tested against simple rules, in RM (10 Dec)", "",
        "Each policy leases the units it picks (all policies obey the Petaling Jaya council rule, F7). Year-1 result "
        "= 12 months of operating cash minus 12 months of furniture used up (RM 15,000 over 36 months, 30% back at the end), over the same "
        f"{N:,} simulated years per unit. 'Typical' = median year; 'average' includes the few very good years (the "
        "income spread has a long upper tail). 'Loses money' = chance the year is negative, averaged over the picked "
        "units. This is not an outcome test (no unit has run yet): it shows what each rule costs under the stated "
        "income assumption.")
    G = {}
    for beta in (0.0, 0.25, 0.5):
        gm = rel.values ** beta
        _, _, _, _, m12, pl, md = simulate(N, gmult=gm, extra=True)
        G[beta] = (m12, pl, md)
        title = ("G1 Our income assumption (a unit earns its market's median for its size)" if beta == 0 else
                 f"G2 Stress test: income × (relative rent)^{beta:g}")
        say("", f"### {title}", "", "| Policy | Units picked | Loses money in year 1 (avg chance) | Typical year-1 "
            "result a unit (RM) | Average year-1 result a unit (RM) |", "|---|---|---|---|---|")
        for name, pick in POL:
            if pick.sum():
                say(f"| {name} | {pick.sum():,} | {pl[pick].mean():.0%} | {np.median(md[pick]):,.0f} | {m12[pick].mean():,.0f} |")
    m0, md0 = G[0.0][0], G[0.0][2]
    r3 = POL[1][1]
    avoided = r3 & ~POL[0][1]
    yes_m = POL[0][1]
    say("", f"F8 likely room lets (asking rent < {ROOM_RATIO:g} × building RM/sq ft × size): {room_let('psf').sum():,} listings; "
        f"with F8b (same-building rent tests): {room_let().sum():,} listings.")
    # G3 (12 Dec, review round 5): the policy comparison as the deck shows it. Total = units x average year-1 result; the
    # average rests on the hosts above the median (long upper tail), so the typical (median) result and the share of
    # picks that lose money at area-median income are shown next to it.
    PC = {}
    say("", "### G3 Policy comparison for the deck (our income assumption, G1 draws)", "",
        "| Policy | Units picked | Typical year-1 result a unit (RM) | Average year-1 result a unit (RM) | Total = units × average (RM) | "
        "Picks that lose money at area-median income |", "|---|---|---|---|---|---|")
    for key, name, pick in [("screen", "Screen: YES", POL[0][1]), ("rule_3x", "Rule: income ≥ 3 × lease", POL[1][1]),
                            ("rule_2_5x", "Rule: income ≥ 2.5 × lease", POL[2][1]), ("rule_2x", "Rule: income ≥ 2 × lease", POL[3][1]),
                            ("lease_all", "Lease every listing", POL[5][1])]:
        PC[key] = dict(name=name, units=int(pick.sum()), typical=float(np.median(md0[pick])), average=float(m0[pick].mean()),
                       total=float(pick.sum() * m0[pick].mean()), loss_share_median_income=float((d.base_profit.values[pick] < 0).mean()))
        say(f"| {name} | {PC[key]['units']:,} | {PC[key]['typical']:,.0f} | {PC[key]['average']:,.0f} | {PC[key]['total']:,.0f} | "
            f"{PC[key]['loss_share_median_income']:.0%} |")
    say("", "Loses money at area-median income = base-case profit a month below zero (median demand, base costs). The screen "
        "picks none by construction (its base-profit gate).")
    say("", f"Value of the screen against the strictest published rule (3×): the rule also picks {avoided.sum():,} units "
        f"the screen rejects. Their typical year-1 result is RM {np.median(md0[avoided]):,.0f} a unit with a "
        f"{G[0.0][1][avoided].mean():.0%} chance of a loss, against RM {np.median(md0[yes_m]):,.0f} and "
        f"{G[0.0][1][yes_m].mean():.0%} for the screen's YES units. Under the stress test (beta 0.5): screen YES typical "
        f"RM {np.median(G[0.5][2][yes_m]):,.0f}, the rule's extra picks RM {np.median(G[0.5][2][avoided]):,.0f}.")
    d["rel_rent"] = rel.values
    d["m12"], d["m12_beta05"], d["med12"], d["council_bar"] = m0, G[0.5][0], md0, bar

# ------------------------------------------------------------------ H cost sensitivity (12 Dec, review round 5)
# Starting from the 12 Dec base, each 12 Dec cost change is put back to its 9 Dec value one at a time, then all at once,
# and the screen is rerun (same draws, same verdict rules incl. F7, F8 and F8b). 9 Dec values: cleaning 70/100/250,
# 2.5 nights a stay, utilities 250/350/450, internet 89/99/139, furniture written off to zero (no resale), lease at
# 0.95-1.00 of asking in the draws and 1.00 in the base-case profit.
if not FAST:
    H9 = {"cleaning": dict(cost={"cleaning": (70, 100, 250)}, bp=dict(clean=100)),
          "nights a stay": dict(stay=2.5, bp=dict(stay=2.5)),
          "utilities": dict(cost={"utilities": (250, 350, 450)}, bp=dict(util=350)),
          "internet": dict(cost={"internet": (89, 99, 139)}, bp=dict(net=99)),
          "furniture resale": dict(bp=dict(resale=0.0)),
          "lease 10% below asking": dict(neg=(0.95, 1.00), bp=dict(k=1.0))}
    H9["all six at once"] = dict(cost={k: v for x in H9.values() for k, v in x.get("cost", {}).items()}, stay=2.5,
                                 neg=(0.95, 1.00), bp={k: v for x in H9.values() for k, v in x["bp"].items()})
    HC = {"12 Dec base": int((d.verdict == "YES").sum())}

    def yes_with(spec):
        pp, cc, _, _ = simulate(N, cost=COST | spec.get("cost", {}), neg_range=spec.get("neg"), stay=spec.get("stay", STAY))
        bp = month_profit(d.g50, d.lease, d.adr, **spec["bp"])
        return int((verdict(pp, cc, bp.values, ok_yes()) == "YES").sum())
    for name, spec in H9.items():
        HC[f"revert {name}" + (" (4 -> 2.5 nights)" if name == "nights a stay" else "")] = yes_with(spec)
    HC["3 nights a stay (sensitivity)"] = yes_with(dict(stay=3.0, bp=dict(stay=3.0)))
    hl = ["# Cost sensitivity of the screen (notebook 14, section H; 12 Dec, review round 5)", "",
          f"YES units among {len(d):,} listings. The 12 Dec cost update raised YES from 37 (9 Dec costs, before F8b) to "
          f"{HC['12 Dec base']:,}. Each row puts one 12 Dec change back to its 9 Dec value; the others stay at 12 Dec.", "",
          "| Case | YES units |", "|---|---|"] + [f"| {k} | {v:,} |" for k, v in HC.items()] + [
          "", "9 Dec values: cleaning RM 100 a stay (70-250), 2.5 nights a stay, utilities RM 350 (250-450), internet RM 99 "
          "(89-139), furniture written off to zero, lease at asking (0.95-1.00 in the draws). Cleaning RM 69 is the fee "
          "listings charge guests, used as a proxy for our cost."]
    (ROOT / "reports" / "cost_sensitivity.md").write_text("\n".join(hl) + "\n")
    (ROOT / "reports" / "cost_sensitivity.json").write_text(json.dumps(dict(made_by="notebooks/14_arbitrage_screen.py (section H)",
                                                                          listings=len(d), yes=HC), indent=1))
    say("", "## H Cost sensitivity (YES units; reports/cost_sensitivity.md)", "", "| Case | YES units |", "|---|---|",
        *[f"| {k} | {v:,} |" for k, v in HC.items()])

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

d["room_let"] = room_let()
cols = ["ads_id", "prop_name", "area", "region", "rooms", "size_sqft", "fur", "rent", "lease", "fair_rent", "edge_rm",
        "market", "rule", "demand_source", "bed_factor", "base_profit", "be_gross", "be_pctile", "max_lease_p50",
        "max_lease_p75", "p_payback", "cutoff", "gain_if_right", "loss_if_wrong", "verdict", "property_type", "bkey",
        "area_only", "n_building", "profit_shrunk", "bed_factor_old", "rel_rent", "m12", "m12_beta05", "med12", "council_bar", "room_let"]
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
        bf = BF.get(r.mkey) or bed_factors(r.mkey)    # F1: the same factors as the screen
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
        cost=COST, neg=NEG, resale=RESALE, cpi_uplift=CPI, flip_band=0.02, close_band=0.10, lease_term=24,
        draws_b64=base64.b64encode(raw).decode(), draws_sha256=hashlib.sha256(raw).hexdigest(),
        areas=areas, deal_cols=list(bl.columns), deals=bl.round(3).astype(object).where(bl.notna(), None).values.tolist(),
        counts=counts, max_lease=ml.round(0).values.tolist(), max_lease_cols=list(ml.columns),
        rule_of_thumb=dict(take_but_tool_no=int(((d.verdict == "NO") & rot).sum()),
                           take_and_tool_yes=int(((d.verdict == "YES") & rot).sum())),
        rule_3x=dict(picks=int(r3.sum()), yes_also=int((r3 & yes_m).sum()), rejected=int(avoided.sum()),
                     rejected_med12=float(np.median(md0[avoided])), rejected_plose=float(G[0.0][1][avoided].mean()),
                     loss_share=float((d.base_profit[r3] < 0).mean()),
                     screen_med12=float(np.median(md0[yes_m])), screen_plose=float(G[0.0][1][yes_m].mean()),
                     screen_med12_beta05=float(np.median(G[0.5][2][yes_m]))),
        room_ratio=ROOM_RATIO, room_ratio_bed=ROOM_RATIO_BED, room_ratio_perbed=ROOM_RATIO_PERBED, room_min_n=ROOM_MIN_N,
        room_b=ROOM_B,   # F8b: building -> [median asking rent per bedroom (2026), [median asking rent for 1, 2, 3, 4+ rooms or null]]
        policy_comparison=PC,
        # unit economics of the YES units at the base case (12 Dec, review round 5): profit after furniture wear (36 months,
        # 30% back), months of cash to repay the furniture, and profit a month over the first 24-month lease if it is not
        # renewed (furniture sold at 30% after 24 months: RM 15,000 x 70% / 24 a month)
        unit_economics=dict(profit_p50=float(y.base_profit.median()), payback_p50=float(pay.median()),
                            first_lease_profit_p50=float((y.base_profit + 15000 * (1 - RESALE) / 36 - 15000 * (1 - RESALE) / 24).median()),
                            cash_before_furniture_p50=float((y.base_profit + 15000 * (1 - RESALE) / 36).median())),
        council=dict(source="MBPJ guideline (approved 27 Nov 2019), pp. 5-6", areas=sorted(MBPJ_AREAS),
                     types_ok=sorted(MBPJ_TYPES_OK), barred=int(bar.sum())),
        yes_units=dict(n=int((d.verdict == "YES").sum()), buildings=int(d[d.verdict == "YES"].bkey.nunique()),
                       profit=float(d[d.verdict == "YES"].base_profit.median()),
                       # for the deck's SOM: median-demand gross a month of the YES units (sum and median)
                       gross_sum=float(d[d.verdict == "YES"].g50.sum()), gross_p50=float(d[d.verdict == "YES"].g50.median())),
        bregion=d.groupby("prop_name").region.agg(lambda s_: s_.mode().iloc[0]).to_dict(),
        btype=d.groupby("prop_name").property_type.agg(lambda s_: s_.astype(str).mode().iloc[0]).to_dict())
    (ROOT / "tool" / "arbitrage_params.json").write_text(json.dumps(params, separators=(",", ":"), allow_nan=False))
    say("", f"Tool parameters written: tool/arbitrage_params.json ({N:,} shared draws, sha256 {params['draws_sha256'][:12]}...).")
(ROOT / "reports" / ("arbitrage_analysis_fast.md" if FAST else "arbitrage_analysis.md")).write_text("\n".join(out) + "\n")
