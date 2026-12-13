"""Notebook 17: the review-round-6 estimates, reproduced from code (12 Dec 2026).

    python notebooks/17_review_estimates.py  -> reports/review_estimates.json, reports/review_estimates.md

Why: review round 6 (docs/decisions.md, 12 Dec) disclosed six figures from reviewer scratch scripts that were never
committed (refit base 1.03x and 27% of runs losing; top quarter 1.29x at p75; a month-18 ban needing about RM 2.2 m of
reserve; service tax about RM 1.1 m and base about 1.06x; our 103 units adding 64% to Seri Kembangan). CLAUDE.md rule 8
says every number in the proposal must be reproducible from code in this repo, so this notebook recomputes each one with
notebook 03's own functions (loaded from its source, as notebook 16 does), seed 42, 300 runs a case.

Each estimate changes one thing and keeps everything else as in notebook 03's gated 300-unit run:
  A. Refit: each area's income spread (sigma) is set so the model's 90th percentile equals AirROI's own 90th percentile
     for its market (p50 unchanged). Notebook 03 sets sigma from AirROI's 25th-75th range, which puts its top end above
     AirROI's 90th percentile.
  B. Top quarter at p75: the high case with no spread (sigma = 0), so every unit earns exactly its area's 75th percentile.
  C. Ban at month 18: notebook 03's regulation shock at month 18 instead of 20 (leases held to their end, monthly re-lets
     at 85% / 70% of asking); reserve = low-case 90th-percentile need + 20% minus the ask, rounded up to RM 100,000.
  D. Service tax: 8% of guest income in each year whose guest income exceeds RM 500,000 (registration threshold; the
     whole year is taxed, a simplification), taken off the base case's cash at month 24.
  E. Own supply: our best-300 units by Airbnb market, against AirROI's active listings in that market.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FAST = "--fast" in sys.argv  # smoke test only; never quote its numbers

# ------------------------------------------------------------------ notebook 03's model, loaded from its source
src = (ROOT / "notebooks" / "03_money.py").read_text()


def cut(start, end):
    i = src.index(start)
    return src[i:src.index(end, i)]


head = src[:src.index("rng = np.random.default_rng(SEED)")]
defs = "\n".join([cut("def q(x, p):", "\n\nsay("), cut("best = Y.sort_values(", "\n\n\ndef company("),
                  cut("def company(", '\n\nsay("", f"## Sizing')])
ns = {"__file__": str(ROOT / "notebooks" / "03_money.py"), "__name__": "nb03"}
argv, sys.argv = sys.argv, ["03_money.py"]
exec(compile(head + "\n" + defs, "03_money.py", "exec"), ns)
sys.argv = argv
Y, AREA, CASES, ASSUME, SEED, q = (ns[k] for k in ("Y", "AREA", "CURVE_CASES", "ASSUME", "SEED", "q"))
company_gated, gated_summary = ns["company_gated"], ns["gated_summary"]

SCALE_UNITS, SCALE_PACE, N = 300, 24, (30 if FAST else 300)          # as in notebook 03's scale run
RAISE = 20_000_000
POOL = Y.sort_values("profit_shrunk", ascending=False).head(SCALE_UNITS).reset_index(drop=True)
S1, REST = ns["stage_one"](POOL)
TARGET = ns["gate_target"](S1)
M = json.loads((ROOT / "reports" / "money_summary.json").read_text())["scale"]
ASK, S1_ASK = M["ask"], M["stage1"]["ask"]
r100k = lambda v: float(np.ceil(v / 100_000) * 100_000)                # noqa: E731
Z90 = 1.2815515655446004
SIGMA0 = {k: a["sigma"] for k, a in AREA.items()}


def set_sigma(fn):
    for k, a in AREA.items():
        a["sigma"] = fn(k, a)


def gated_run(seed, cases=CASES, shock=None):
    """Notebook 03's gated scale-run loop (same seed, case order and signing order), optionally with a shock."""
    rng = np.random.default_rng(seed)
    return {c: [company_gated(S1, REST.iloc[rng.permutation(len(REST))].reset_index(drop=True), case, rng, TARGET,
                              pace=SCALE_PACE, mkt=ASSUME["marketing_share"],
                              **({} if shock is None else {"shock": shock[c]})) for _ in range(N)]
            for c, case in cases.items()}


def summ(res, ask=ASK):
    return {c: gated_summary(r, ask, S1_ASK, RAISE) for c, r in res.items()}


out, lines = {}, ["# Review-round-6 estimates, reproduced from code (notebook 17)", "",
                  f"{N} runs a case, seed 42, notebook 03's gated {SCALE_UNITS}-unit run; one change per estimate. "
                  "Multiples are on the RM 20 m raise at month 24 (median); 'lose' = share of runs with cash at month 24 below zero.", ""]

# ------------------------------------------------------------------ 0. baseline: must reproduce notebook 03
base_res = gated_run(SEED + SCALE_UNITS + 1)
B = summ(base_res)
if not FAST:
    for c in CASES:
        assert abs(B[c]["end_p50"] - M[f"{c}_end_p50"]) < 1, c
out["baseline"] = {c: dict(mult20=B[c]["mult20_p50"], lose=B[c]["loss_share"]) for c in CASES}

# ------------------------------------------------------------------ A. income spread refitted to AirROI's 90th percentile
MK = pd.read_csv(ROOT / "data" / "external" / "airbnb_markets.csv")


def mrow(market, region):
    """AirROI row for a market; a name in both states (Cheras) is matched on the unit's state."""
    r = MK[MK.market == market]
    if len(r) > 1:
        r = r[r.state == region]
    return r.iloc[0] if len(r) else None


def fit_sigma(market, region):
    r = mrow(market, region)
    if r is None or pd.isna(r.p90_month_rm) or pd.isna(r.p50_month_rm) or r.p50_month_rm <= 0:
        return None
    return float(np.log(r.p90_month_rm / r.p50_month_rm) / Z90)


FIT = {k: fit_sigma(a["market"], k[1]) for k, a in AREA.items()}
over = [np.exp(SIGMA0[(u.area, u.region)] * Z90) / np.exp(FIT[(u.area, u.region)] * Z90) - 1
        for u in POOL.itertuples() if FIT[(u.area, u.region)] is not None]
set_sigma(lambda k, a: FIT[k] if FIT[k] is not None else a["sigma"])
res_a = gated_run(SEED + SCALE_UNITS + 1)
set_sigma(lambda k, a: SIGMA0[k])
RA = summ(res_a)
ask_a = r100k(q([x["open"]["need"] for x in res_a["low"]], 90) * (1 + ASSUME["seed_buffer"]))
out["refit"] = dict(top_end_over_airroi_p90_mean=float(np.mean(over)), top_end_over_airroi_p90_median=float(np.median(over)),
                    units_matched=len(over), ask_refit=ask_a,
                    **{c: dict(mult20=RA[c]["mult20_p50"], lose=RA[c]["loss_share"], gate=RA[c]["gate_pass"]) for c in CASES})
lines += ["## A. Income spread refitted to AirROI's 90th percentile", "",
          f"Notebook 03's 90th percentile sits on average {np.mean(over):.0%} (median {np.median(over):.0%}) above AirROI's own "
          f"90th percentile for the best {SCALE_UNITS} units' markets ({len(over)} units matched). With each market's spread "
          f"refitted so the two agree (ask held at RM {ASK / 1e6:.1f} m; refitted ask would be RM {ask_a / 1e6:.1f} m):", "",
          "| Case | Multiple on RM 20 m (notebook 03) | Refitted | Runs that lose (notebook 03) | Refitted | Gate passes, refitted |",
          "|---|---|---|---|---|---|"]
lines += [f"| {c} | {B[c]['mult20_p50']:.2f}x | {RA[c]['mult20_p50']:.2f}x | {B[c]['loss_share']:.0%} | {RA[c]['loss_share']:.0%} | "
          f"{RA[c]['gate_pass']:.0%} |" for c in CASES]

# ------------------------------------------------------------------ B. top quarter with every unit at its 75th percentile
set_sigma(lambda k, a: 0.0)
res_b = gated_run(SEED + SCALE_UNITS + 1, cases={"high": CASES["high"]})
set_sigma(lambda k, a: SIGMA0[k])
RB = summ(res_b)["high"]
shared = json.loads((ROOT / "reports" / "money_shared_draw.json").read_text())
sh_high = shared.get("shared", {}).get("high", {}).get("mult20_p50") if isinstance(shared, dict) else None
out["top_quarter_p75"] = dict(mult20=RB["mult20_p50"], lose=RB["loss_share"], shared_draw_high=sh_high)
lines += ["", "## B. Top quarter with every unit at its 75th percentile (no spread)", "",
          f"High case {RB['mult20_p50']:.2f}x on RM 20 m (notebook 03, with the full spread around p75: "
          f"{B['high']['mult20_p50']:.2f}x). For comparison, notebook 16's shared-draw high case: "
          + (f"{sh_high:.2f}x." if sh_high else "see reports/money_shared_draw.md.")]

# ------------------------------------------------------------------ C. ban at month 18
SH, SH_LOW = 0.85, 0.70
res_c = gated_run(SEED + 18, cases={"base": CASES["base"], "low": CASES["low"]},
                  shock={"base": (18, SH), "low": (18, SH_LOW)})
need_c = q([x["open"]["need"] for x in res_c["low"]], 90)
res_c_late = M["shock"]["reserve"]
reserve_18 = max(r100k(need_c * (1 + ASSUME["seed_buffer"]) - ASK), 0.0)
unalloc = M["raise"]["unallocated"] if "raise" in M and "unallocated" in M["raise"] else None
out["ban_m18"] = dict(need_p90_low=float(need_c), reserve=reserve_18, reserve_in_plan=res_c_late,
                      unallocated_after=(unalloc - (reserve_18 - res_c_late)) if unalloc is not None else None,
                      base_end_p50=float(q([x["open"]["end"] for x in res_c["base"]], 50)),
                      low_end_p50=float(q([x["open"]["end"] for x in res_c["low"]], 50)))
lines += ["", "## C. Short-stay ban at month 18 (instead of month 20)", "",
          f"Low-case 90th-percentile need RM {need_c / 1e6:.2f} m; with +20% minus the ask: reserve RM {reserve_18 / 1e6:.1f} m "
          f"(plan: RM {res_c_late / 1e6:.1f} m, sized on month 20)."
          + (f" Unallocated money would fall from RM {unalloc / 1e6:.1f} m to RM {out['ban_m18']['unallocated_after'] / 1e6:.1f} m."
             if unalloc is not None else "")
          + f" Cash at month 24, median: base RM {out['ban_m18']['base_end_p50'] / 1e6:.2f} m, low RM {out['ban_m18']['low_end_p50'] / 1e6:.2f} m."]

# ------------------------------------------------------------------ D. 8% service tax, base case
TAX, THRESH = 0.08, 500_000
tax, m20t = [], []
for x in base_res["base"]:
    g = x["gated"]["gross"]
    t = sum(TAX * g[y * 12:(y + 1) * 12].sum() for y in range(2) if g[y * 12:(y + 1) * 12].sum() > THRESH)
    tax.append(t)
    m20t.append((RAISE + x["gated"]["end"] - t) / RAISE)
out["service_tax"] = dict(tax_p50=float(np.median(tax)), base_mult20_after=float(np.median(m20t)),
                          base_mult20_before=B["base"]["mult20_p50"])
lines += ["", "## D. 8% service tax (base case)", "",
          f"Tax by month 24, median RM {np.median(tax) / 1e6:.2f} m; base multiple on RM 20 m {B['base']['mult20_p50']:.2f}x before, "
          f"{np.median(m20t):.2f}x after. Corporate tax is not modelled."]

# ------------------------------------------------------------------ E. our own supply in each market
cnt = POOL.groupby(["market", "region"]).size().sort_values(ascending=False)
top = [(m, int(n), float(mrow(m, reg).active_listings)) for (m, reg), n in cnt.head(5).items() if mrow(m, reg) is not None]
out["own_supply"] = [dict(market=m, our_units=n, airroi_active=a, added=n / a) for m, n, a in top]
lines += ["", "## E. Our units against each market's active listings (best 300)", "",
          "| Market | Our units | AirROI active listings | Added |", "|---|---|---|---|"]
lines += [f"| {m} | {n} | {a:,.0f} | {n / a:.0%} |" for m, n, a in top]
lines += ["", "Limits: these are one-change sensitivities on notebook 03's model; they inherit its other assumptions "
          "(no month-to-month noise, 2023 listings, area-level income)."]

if not FAST:
    (ROOT / "reports" / "review_estimates.json").write_text(json.dumps(out, indent=1))
    (ROOT / "reports" / "review_estimates.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
