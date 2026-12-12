"""The money case for our arbitrage company: a 5-unit pilot in two tranches (checkpoint 4: G4 + 7 improvements).

Run from repo root after notebooks/14_arbitrage_screen.py:
    python notebooks/03_money.py  -> reports/money_summary.txt, reports/pnl.csv, reports/figures/pilot_cumulative_cash.png

How it works (every assumption is in ASSUME with its source or the word "assumption"):
- Pilot units are drawn from the deal screen's YES units (reports/arbitrage_screen.csv) by a fixed rule:
  5 units in 5 different buildings, >= 2 from markets with their own page (exact name), at most 1 same-council
  unit in tranche 1. Tranche 1 = 2 units from month 1; tranche 2 = 3 units from month 7, only if tranche 1 passes the gate.
- Each unit's income uses the same model as the screen (tool/arbitrage_params.json): market median x bedroom factor
  x month-of-year factor x which listing we turn out to be (lognormal from the market's 25th-75th).
- Gate for tranche 2 (months 4-6 of tranche 1): both units at or above break-even gross AND revenue within +/-20% of the
  tool's forecast (median). Stop rule per unit: 3 months in a row below break-even gross after the 3-month start
  -> exit: deposit back, furniture resold at 30%, 2 months' lease to leave.
- 10,000 pilots per case (seed 42); we report the 10th / 50th / 90th percentile.

Added 10 Dec (Sean: keep case A, maximise profit with levers we control; a simple ask with no gate). Run AFTER the
existing simulations with the same random stream, so every earlier number is unchanged:
- "Our plan" case (changed 12 Dec): the base case plus 5 points of occupancy above the market median (untested).
- Sizing curve, no gate: N = 5, 10, 20, 40 units taken best-first, one per building. Each unit's base profit is shrunk
  toward the YES median by its building's listing count (w = n / (n + 3), assumption; computed in notebook 14), because ranking by an estimate
  favours estimates that are too high. Building names are matched ignoring case, punctuation, word order and the
  spelling "apartmen"; place-name "buildings" are never YES (both from notebook 14, F3-F4). Units start 2 a month
  (assumption); one coordinator (RM 3k) per 25 units (vendor heuristic: 20-35 units per coordinator).
- `--fast` runs 300 pilots per case for a smoke test only; never quote its numbers.
"""
import json
import sys
from pathlib import Path

try:  # the chart is optional: without matplotlib the numbers and JSON are still written (12 Dec)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: E402
except ModuleNotFoundError:
    plt = None
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FAST = "--fast" in sys.argv
SEED, N_PILOT, H = 42, (300 if FAST else 10_000), 24
N_CURVE = 300 if FAST else 2_000                 # sizing curve: pilots per case and size (40 units each is slow)
A = json.loads((ROOT / "tool" / "arbitrage_params.json").read_text())
S = pd.read_csv(ROOT / "reports" / "arbitrage_screen.csv")
AREA = {(a["area"], a["region"]): a for a in A["areas"]}
FEE, MAINT, STAY = A["fee"], A["maint"], A["stay"]
C = A["cost"]   # base costs from notebook 14 (12 Dec: cleaning 69, utilities 300, internet 89, 4 nights a stay)
# Low case keeps the cautious costs from before 12 Dec (the old high ends), so the ask is sized on the old worst case.
LOWC = dict(cleaning=250, utilities=450, internet=139, furnishing=25000)
OCC = pd.read_csv(ROOT / "data" / "external" / "airbnb_markets.csv").drop_duplicates("market").set_index("market").occupancy_pct.to_dict()

ASSUME = {
    "deposit_months": 3.5,                     # costs.md: 2 + 0.5 utility + 1 advance, as usual in KL/Selangor
    "setup_per_unit": 500,                     # assumption: house-rules check and tenancy stamping per unit
    "staff_per_month": 3000,                   # assumption: part-time operations lead (base and high)
    "founders_time_low": 5000,                 # assumption: founders' time at a market wage, low case only
    "software_insurance_per_month": 300,       # assumption: channel manager + insurance for the pilot
    "furniture_resale": 0.30,                  # costs.md: 30% back on resale (loss if wrong uses 70%)
    "exit_lease_months": 2,                    # costs.md: 2 months' lease to leave early
    "ramp": (0.6, 3),                          # low case: 60% of gross in the first 3 months
    "gate_band": 0.20,                         # tranche-2 gate: revenue within +/-20% of the tool's forecast
    "seed_buffer": 0.20,                       # seed = 90th-percentile maximum cash need (low case) + 20%
    "plan_occ_points": 5,                      # our plan (12 Dec): 5 points of occupancy above the market median (untested; the pilot measures it)
    "sign_per_month": 2,                       # assumption: units signed and live per month
    "units_per_coordinator": 25,               # vendor heuristic: 20-35 units per coordinator (Smoobu, Hostfully)
    "marketing_share": 0.07,                   # scale run: marketing at 7% of guest income (SBA 7-8% for firms under $5m, via Buildium)
    "marketing_share_stress": 0.10,            # stress: 10% of revenue, "best practice" for a short-term rental company (The Lodge newsletter)
    "demand_stress": 1.0205 / 1.248,           # stress: income per listing if supply +24.8% and revenue +2.05% repeat (Airbtics 2025)
    "pace_stress": 18,                         # stress: leases signed a month, all units live by month 24 (assumption)
}
PLAN = dict(demand="p50", lease=tuple(A["neg"]), costs="plan", ramp=False, founders=False, occ=ASSUME["plan_occ_points"])
CASES = {
    # demand multiple on the median, lease multiple on asking, costs (cleaning, utilities, internet, furnishing), ramp
    "low":  dict(demand="p50", lease=(1.00, 1.00), costs="high", ramp=True,  founders=True),
    "base": dict(demand="p50", lease=tuple(A["neg"]), costs="draw", ramp=False, founders=False),
    "high": dict(demand="p75", lease=(0.85, 0.85), costs="low",  ramp=False, founders=False),
}
out = []


def say(*a):
    s = "\n".join(str(x) for x in a); print(s, flush=True); out.append(s)


# ------------------------------------------------------------------ the pool: YES units from the deal screen
Y = S[S.verdict == "YES"].reset_index(drop=True)
Y["exact"] = Y.rule.eq("1 exact name")
Y["council"] = Y.rule.str.startswith("1b")
say("# Money case: a 5-unit pilot in two tranches", "",
    f"Pool: {len(Y):,} YES listings in {Y.prop_name.nunique()} buildings (deal screen, rule: a loss at the base case is "
    f"always NO). Exact-name market: {Y.exact.sum()}; same council: {Y.council.sum()}; nearest town: "
    f"{(~Y.exact & ~Y.council).sum()}.")


def pick(rng):
    """5 units by the fixed rule: different buildings; >=2 exact-name; tranche 1 (first 2) has <=1 same-council."""
    while True:
        idx = rng.choice(len(Y), 5, replace=False)
        u = Y.iloc[idx]
        if u.prop_name.nunique() == 5 and u.exact.sum() >= 2 and u.council.iloc[:2].sum() <= 1:
            return u


def draw_unit(u, case, rng):
    """One unit's draws: which listing it turns out to be, the agreed lease and its costs."""
    a = AREA[(u.area, u.region)]
    bf = a["bed"][min(max(int(u.rooms), 1), 4) - 1]
    med = a["p50"] * (a["p75"] / a["p50"] if case["demand"] == "p75" else 1.0) * bf
    if case.get("occ"):                                        # plan: income x (occupancy + points) / occupancy
        med = med * (OCC[u.market] + case["occ"]) / OCC[u.market]
    k = rng.standard_normal()
    lease = u.lease * rng.uniform(*case["lease"])
    if case["costs"] == "plan":
        clean, util, net, furn = (C[c][1] for c in ["cleaning", "utilities", "internet", "furnishing"])
    elif case["costs"] == "draw":
        clean, util, net, furn = (rng.triangular(*C[c]) for c in ["cleaning", "utilities", "internet", "furnishing"])
    else:
        src = LOWC if case["costs"] == "high" else {c: C[c][0] for c in C}
        clean, util, net, furn = (src[c] for c in ["cleaning", "utilities", "internet", "furnishing"])
    season = np.array(a["season"])
    be = (lease + C["utilities"][1] + C["internet"][1] + C["furnishing"][1] * (1 - A["resale"]) / 36) / (
        1 - FEE - MAINT - C["cleaning"][1] / a["adr"] / STAY)  # the tool's break-even gross (base costs), a month
    return dict(ask=u.lease, a=a, season=season, gross=med * np.exp(a["sigma"] * k) * season, forecast=a["p50"] * bf * season,
                lo=a["p25"] * bf * season, hi=a["p75"] * bf * season, lease=lease, clean=clean, util=util, net=net,
                furn=furn, be=be, ramp=case["ramp"])


def run_unit(x, start, stop_at=None, shock=None):
    """Cash a month for one unit from `start`. Stop rule: 3 months in a row below break-even after the first 3
    months, on season-adjusted revenue (a slow April is not a failure). `stop_at`: forced exit (the gate failed).
    `shock` = (month, share of asking rent): from that month short stays are banned; the owner holds us to the lease,
    so we re-let the unit furnished by the month for that share of the asking rent (tenant pays utilities) to month 24."""
    cash = np.zeros(H)
    cash[start] -= x["furn"] + ASSUME["deposit_months"] * x["lease"] + ASSUME["setup_per_unit"]
    below, exit_m, adj, raw, fc, lo, hi = 0, None, [], [], [], [], []
    for t in range(H - start):
        m = (start + t) % 12                                   # pilot starts in January (season index 0)
        if shock is not None and start + t >= shock[0]:       # regulation shock: monthly let, no stop rule
            cash[start + t] += shock[1] * x["ask"] - x["net"] - x["lease"]
            continue
        g = x["gross"][m] * (ASSUME["ramp"][0] if x["ramp"] and t < ASSUME["ramp"][1] else 1.0)
        cash[start + t] += g * (1 - FEE - MAINT) - x["clean"] * g / x["a"]["adr"] / STAY - x["util"] - x["net"] - x["lease"]
        adj.append(g / x["season"][m]); raw.append(g); fc.append(x["forecast"][m]); lo.append(x["lo"][m]); hi.append(x["hi"][m])
        if t >= 3:
            below = below + 1 if adj[-1] < x["be"] else 0
        if below == 3 or (stop_at is not None and start + t == stop_at):
            exit_m = start + t
            cash[exit_m] += (ASSUME["deposit_months"] - ASSUME["exit_lease_months"]) * x["lease"] \
                + ASSUME["furniture_resale"] * x["furn"]
            break
    tied = 0.0 if exit_m is not None else ASSUME["deposit_months"] * x["lease"] + ASSUME["furniture_resale"] * x["furn"]
    up = dict(deposits=ASSUME["deposit_months"] * x["lease"], furniture=x["furn"], setup=ASSUME["setup_per_unit"])
    gross_m = np.zeros(H); gross_m[start:start + len(raw)] = raw
    return dict(cash=cash, gross_m=gross_m, tied=tied, exit=exit_m, start=start, up=up, adj=np.array(adj), raw=np.array(raw), fc=np.array(fc),
                lo=np.array(lo), hi=np.array(hi))


def pilot(case, rng, staff=ASSUME["staff_per_month"]):
    u = pick(rng)
    xs = [draw_unit(u.iloc[i], case, rng) for i in range(5)]
    t1 = [run_unit(x, 0) for x in xs[:2]]
    # Gate (months 4-6 of tranche 1): both units at or above break-even on season-adjusted revenue
    go = all(r["exit"] is None or r["exit"] >= 6 for r in t1) and all(r["adj"][3:6].mean() >= x["be"] for r, x in zip(t1, xs))
    acc = [abs(r["raw"][3:6].sum() / r["fc"][3:6].sum() - 1) <= ASSUME["gate_band"] for r in t1]
    inrange = [(r["lo"][3:6].sum() <= r["raw"][3:6].sum() <= r["hi"][3:6].sum()) for r in t1]
    if go:
        runs = t1 + [run_unit(x, 6) for x in xs[2:]]
        months = H
    else:                                                      # gate failed: wind down at month 7
        runs = [run_unit(x, 0, stop_at=6) if (r["exit"] is None or r["exit"] > 6) else r for x, r in zip(xs[:2], t1)]
        months = 7
    cash = sum(r["cash"] for r in runs)
    over = staff + ASSUME["software_insurance_per_month"] + (ASSUME["founders_time_low"] if case["founders"] else 0)
    cash[:months] -= over
    cum = np.cumsum(cash)
    return dict(cum=cum, end=cum[-1] + sum(r["tied"] for r in runs), need=-cum.min(), go=go,
                exits=sum(r["exit"] is not None and (go or r["exit"] < 6) for r in runs), acc=np.mean(acc), inrange=np.mean(inrange))


def pilot_t1(case, rng, staff=ASSUME["staff_per_month"]):
    """What the RM 140k round buys (Sean, 9 Dec): tranche 1 only, valued at the month-7 decision as if wound down
    (deposits back, furniture sold at 30%, 2 months' lease to leave), whatever the gate says."""
    u = pick(rng)
    xs = [draw_unit(u.iloc[i], case, rng) for i in range(2)]
    full = [run_unit(x, 0) for x in xs]
    go = all(r["exit"] is None or r["exit"] >= 6 for r in full) and all(r["adj"][3:6].mean() >= x["be"] for r, x in zip(full, xs))
    runs = [run_unit(x, 0, stop_at=6) for x in xs]
    cash = sum(r["cash"] for r in runs)
    cash[:7] -= staff + ASSUME["software_insurance_per_month"] + (ASSUME["founders_time_low"] if case["founders"] else 0)
    cum = np.cumsum(cash)
    return dict(end=cum[-1], need=-cum.min(), go=go)


rng = np.random.default_rng(SEED)
R = {}
for name, case in CASES.items():
    R[name] = [pilot(case, rng) for _ in range(N_PILOT)]
staff0 = [pilot(CASES["base"], rng, staff=0) for _ in range(N_PILOT)]
T1 = {name: [pilot_t1(case, rng) for _ in range(N_PILOT)] for name, case in CASES.items()}


def q(x, p):
    return np.percentile(x, p)


say("", "## Results over 24 months (10,000 pilots per case; 10th / 50th / 90th percentile)", "",
    "| Case | What it assumes | Tranche 2 goes ahead | Units that hit the stop rule (avg) | Maximum cash needed (RM) | "
    "Cash at month 24, incl. deposits and furniture at 30% (RM) |", "|---|---|---|---|---|---|")
desc = {"low": "average host; lease at asking; high costs (cleaning RM 250, furnishing RM 25k); slow start; founders' time costed",
        "base": "average host; lease 10% below asking; costs drawn low-high around the 12 Dec base; staff RM 3k a month",
        "high": "top-quarter host; lease 15% below asking; low costs (furnishing RM 9k)"}
for name in CASES:
    r = R[name]
    need = [x["need"] for x in r]; end = [x["end"] for x in r]
    say(f"| {name.title()} | {desc[name]} | {np.mean([x['go'] for x in r]):.0%} | {np.mean([x['exits'] for x in r]):.1f} | "
        f"{q(need, 10):,.0f} / {q(need, 50):,.0f} / {q(need, 90):,.0f} | {q(end, 10):,.0f} / {q(end, 50):,.0f} / {q(end, 90):,.0f} |")
e0 = [x["end"] for x in staff0]
say("", "Tool forecast check on tranche-1 units, months 4-6 (reported, not a gate): "
    + "; ".join(f"{n} case: {np.mean([x['acc'] for x in R[n]]):.0%} within ±20% of the tool's median forecast, "
                f"{np.mean([x['inrange'] for x in R[n]]):.0%} inside its 25th-75th range" for n in CASES) + ".",
    "The ±20% test was planned as a gate (checkpoint 4, improvement 2). It cannot be one: the tool forecasts the market's "
    "median unit, and the market's own spread (25th-75th = 0.45x-1.94x the median) puts most units outside ±20% even when "
    "the tool is right. The pilot reports both measures; the gate uses break-even only.")
say("", f"Sensitivity, base case with no paid staff (founders unpaid): cash at month 24 "
    f"{q(e0, 10):,.0f} / {q(e0, 50):,.0f} / {q(e0, 90):,.0f}. Overheads decide the case at 5 units.")

seed = q([x["need"] for x in R["low"]], 90) * (1 + ASSUME["seed_buffer"])
seed = float(np.ceil(seed / 10_000) * 10_000)
t1 = [x for x in R["low"] if not x["go"]]
tranche1 = float(np.ceil(q([x["need"] for x in t1], 90) * (1 + ASSUME["seed_buffer"]) / 10_000) * 10_000)
loss_all = -q([x["end"] for x in R["low"]], 1)
loss_t1 = -q([x["end"] for x in T1["low"]], 1)
say("", "## The ask (Sean, 9 Dec): the first 2 units only", "",
    f"- **We ask for RM {tranche1:,.0f}**: 2 units + 7 months of overheads = the low case's 90th-percentile cash need "
    f"for tranche 1 + 20%, rounded up to RM 10,000.",
    f"- **At month 7 we decide.** Gate: both units at or above break-even on season-adjusted revenue in months 4-6. "
    f"Chance it passes: low {np.mean([x['go'] for x in T1['low']]):.0%} / base {np.mean([x['go'] for x in T1['base']]):.0%} / "
    f"high {np.mean([x['go'] for x in T1['high']]):.0%}. If it passes we raise a later round "
    f"(RM {seed - tranche1:,.0f} for 3 more units); if not, we wind down.",
    "- **Value of the RM {0:,.0f} at month 7**, as if wound down (deposits back, furniture at 30%), 10th / 50th / 90th: ".format(tranche1)
    + "; ".join(f"{n} {q([x['end'] for x in T1[n]], 10):,.0f} / {q([x['end'] for x in T1[n]], 50):,.0f} / "
                f"{q([x['end'] for x in T1[n]], 90):,.0f}" for n in CASES) + ".",
    f"- **Maximum loss** (worst 1 in 100 low-case pilots): **RM {max(loss_t1, 0):,.0f}** of the RM {tranche1:,.0f}.",
    f"- For reference, the full 5-unit plan over 24 months (both rounds, RM {seed:,.0f}): table above; worst 1 in 100 "
    f"low-case loss RM {max(loss_all, 0):,.0f}.",
    "- What investors buy: proof of whether we can run like a top-quarter host, and the data no portal has: actual "
    "nightly rates, occupancy, cleaning cost and agreed leases per building, plus a live test of the tool's forecast.")

# ------------------------------------------------------------------ added 10 Dec: our-plan case and sizing curve
# Runs after every simulation above with the same generator, so the numbers above do not change.
R_plan = [pilot(PLAN, rng) for _ in range(N_PILOT)]
T1_plan = [pilot_t1(PLAN, rng) for _ in range(N_PILOT)]
ep = [x["end"] for x in R_plan]
say("", "## Our plan: average demand, our cost levers (added 10 Dec)", "",
    f"Base costs and lease (10% below asking), plus {ASSUME['plan_occ_points']} points of occupancy above the market median "
    f"(untested; the pilot measures it).",
    f"- 5-unit plan with the gate, cash at month 24 incl. deposits and furniture at 30%: {q(ep, 10):,.0f} / "
    f"{q(ep, 50):,.0f} / {q(ep, 90):,.0f}; gate passes {np.mean([x['go'] for x in R_plan]):.0%}.",
    f"- First 2 units, value at month 7: {q([x['end'] for x in T1_plan], 10):,.0f} / {q([x['end'] for x in T1_plan], 50):,.0f} / "
    f"{q([x['end'] for x in T1_plan], 90):,.0f}.")


# Building key, place-name flag and shrunk profit come from the screen (notebook 14, F3-F4), so both notebooks use
# one definition. YES units with a place name as building are already CLOSE CALL there, so none is in Y.
best = Y.sort_values("profit_shrunk", ascending=False).drop_duplicates("bkey")
SIZES = [n for n in (5, 10, 20, 40) if n <= len(best)]
CURVE_CASES = {"low": CASES["low"], "base": CASES["base"], "plan": PLAN, "high": CASES["high"]}


def company(units, case, rng, pace=None, mkt=0.0, dm=1.0, shock=None):
    """No gate: units start 2 a month (or `pace`), in the order given; stop rule per unit; overheads for the whole 24 months.
    `mkt`: marketing as a share of guest income (scale run only); `dm`: demand multiple on every unit (stress only)."""
    runs = []
    for i in range(len(units)):
        start = i // (pace or ASSUME["sign_per_month"])
        if start < H:
            x = draw_unit(units.iloc[i], case, rng)
            if dm != 1.0:
                x["gross"] = x["gross"] * dm
            if shock is not None and start >= shock[0]:       # no new leases once short stays are banned
                continue
            runs.append(run_unit(x, start, shock=shock))
    cash = sum(r["cash"] for r in runs)
    staff = ASSUME["staff_per_month"] * int(np.ceil(len(units) / ASSUME["units_per_coordinator"]))
    over = staff + ASSUME["software_insurance_per_month"] + (ASSUME["founders_time_low"] if case["founders"] else 0)
    mk = mkt * sum(r["gross_m"] for r in runs) if mkt else np.zeros(H)
    cash = cash - over - mk
    cum = np.cumsum(cash)
    # Use of funds: what the cash need at its lowest month (k) was spent on. The lines add up to the need exactly.
    k = int(np.argmin(cum))
    parts = {c: sum(r["up"][c] for r in runs if r["start"] <= k) for c in ("deposits", "furniture", "setup")}
    parts["overheads"] = over * (k + 1)
    parts["marketing"] = float(mk[:k + 1].sum())
    parts["operations"] = -cum[k] - sum(parts.values())   # rent and running costs minus guest income, exits, to month k
    return dict(end=cum[-1] + sum(r["tied"] for r in runs), need=-cum.min(), run_rate=float(cash[-3:].mean()),
                exits=sum(r["exit"] is not None for r in runs), parts=parts, peak_month=k + 1, cum=cum,
                started=len(runs), gross=sum(r["gross_m"] for r in runs))


say("", f"## Sizing without a gate: best units first (added 10 Dec; {N_CURVE:,} runs per case and size)", "",
    f"Shortlist: {len(best):,} buildings after one-per-building matching and dropping area-only names "
    f"(from {Y.prop_name.nunique():,} YES building names; key and shrinkage from notebook 14). Shrunk base profit of the n-th best unit: "
    + ", ".join(f"n={n}: RM {best.profit_shrunk.iloc[n - 1]:,.0f}" for n in SIZES) + ".", "",
    "Ask = 90th-percentile cash need in the low case + 20%, rounded up to RM 10,000. Multiple = (ask + cash at month 24 "
    "incl. deposits and furniture at 30%) / ask, median.", "",
    "| Units | Ask (RM) | " + " | ".join(f"{c.title()}: multiple (10th-90th)" for c in CURVE_CASES)
    + " | Plan: profit a month by months 22-24, median (RM) |", "|---" * (3 + len(CURVE_CASES)) + "|")
curve = {}
for n in SIZES:
    units = best.head(n)
    res = {c: [company(units, case, rng) for _ in range(N_CURVE)] for c, case in CURVE_CASES.items()}
    ask = float(np.ceil(q([x["need"] for x in res["low"]], 90) * (1 + ASSUME["seed_buffer"]) / 10_000) * 10_000)
    mult = {c: [(ask + x["end"]) / ask for x in r] for c, r in res.items()}
    need90 = q([x["need"] for x in res["low"]], 90)
    rep = min(res["low"], key=lambda x: abs(x["need"] - need90))   # the low-case run at the 90th-percentile need
    funds = {c: float(v) for c, v in rep["parts"].items()} | {"buffer": ask - float(rep["need"]), "peak_month": rep["peak_month"]}
    curve[n] = dict(ask=ask, funds=funds, **{f"{c}_mult_p{p}": float(q(mult[c], p)) for c in CURVE_CASES for p in (10, 50, 90)},
                    plan_run_rate_p50=float(q([x["run_rate"] for x in res["plan"]], 50)),
                    base_run_rate_p50=float(q([x["run_rate"] for x in res["base"]], 50)))
    say(f"| {n} | {ask:,.0f} | " + " | ".join(f"{q(mult[c], 50):.2f}x ({q(mult[c], 10):.2f}-{q(mult[c], 90):.2f})"
                                               for c in CURVE_CASES) + f" | {curve[n]['plan_run_rate_p50']:,.0f} |")
say("", "Use of funds (the low-case run at the 90th-percentile need; lines add up to the ask): deposits, furniture and "
    "setup for units started by the month of peak need; staff, software and insurance (and founders' time, low case) "
    "to that month; unit operations = rent and running costs minus guest income and exit refunds to that month; "
    "buffer = ask minus that need.", "",
    "| Units | Deposits | Furniture | Setup | Overheads | Unit operations | Buffer | Peak month |", "|---" * 8 + "|")
for n, v in curve.items():
    f = v["funds"]
    say(f"| {n} | " + " | ".join(f"{f[c]:,.0f}" for c in ("deposits", "furniture", "setup", "overheads", "operations", "buffer"))
        + f" | {f['peak_month']} |")
say("", "Read: pick the size where the plan and base multiples stop rising. Limits: the best units are ranked on area-level "
    "demand; the top-20 hand check (docs/ideation/arbitrage/hand_check_top20.csv) must clear them first; owners must "
    "accept the lease offer; signing 2 units a month is an assumption.")

say("", "## Assumptions", "")
for k, v in ASSUME.items():
    say(f"- {k}: {v}")
say("- Each unit's demand is fixed for the pilot (which listing it turns out to be) times the month-of-year pattern; "
    "month-to-month noise beyond seasonality is not modelled. The gate and the stop rule use season-adjusted revenue.",
    "- If the gate fails, tranche 1 is wound down at month 7 (deposits back, furniture sold, 2 months' lease to leave) and overheads stop.",
    "- Pilot starts in January; tranche 2 starts in July. Asking rents are March 2023 raised by the CPI to Oct 2026.")

# pnl.csv and the chart
rows = []
for name in CASES:
    M = np.array([x["cum"] for x in R[name]])
    for m in range(H):
        rows.append(dict(case=name, month=m + 1, p10=q(M[:, m], 10), p50=q(M[:, m], 50), p90=q(M[:, m], 90)))
pnl = pd.DataFrame(rows).round(0)
if FAST:                                               # smoke test: print only, never overwrite the real outputs
    sys.exit(0)
pnl.to_csv(ROOT / "reports" / "pnl.csv", index=False)
if plt is None:
    print("matplotlib not installed: reports/figures/pilot_cumulative_cash.png left as it was")
else:
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=150)
    col = {"low": "#e6261f", "base": "#121417", "high": "#00a05a"}
    for name in CASES:
        p = pnl[pnl.case == name]
        ax.fill_between(p.month, p.p10 / 1e3, p.p90 / 1e3, color=col[name], alpha=0.12, lw=0)
        ax.plot(p.month, p.p50 / 1e3, color=col[name], lw=2, label=f"{name} case (median, band = 10th-90th)")
    ax.axhline(0, color="#5d636c", lw=0.8)
    ax.axvline(6.5, color="#5d636c", lw=0.8, ls="--")
    ax.text(6.7, ax.get_ylim()[1] * 0.9, "gate: tranche 2", fontsize=8, color="#5d636c")
    ax.set_xlabel("Month of the pilot"); ax.set_ylabel("Cumulative cash, RM thousand")
    ax.set_title("Pilot cash: 5 units in two tranches (excludes deposits and furniture coming back)", fontsize=10)
    ax.legend(fontsize=8, frameon=False); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(ROOT / "reports" / "figures" / "pilot_cumulative_cash.png")
# ------------------------------------------------------------------ scale run: SCALE_UNITS units (added 10 Dec; 300 from 12 Dec)
# The team raises RM 20 m, about 430 units at the 10-unit model's cash per unit. Today's screen has only 37 YES units, so
# each run draws 430 units WITH REPLACEMENT from them: it assumes that the YES units found in future listing files look
# like today's YES units (all 37, not only the best). Units sign at SCALE_PACE a month (assumption), so all are live by
# month 18. Staff grow with units (1 coordinator per 25). Own generator, so every number above stays the same.
SCALE_UNITS, SCALE_PACE = 300, 24   # 12 Dec (Sean: agent's judgement): profit at month 24 peaks near 300; 301-430 are a gated extension (below)
EXT_UNITS = 430
N_SCALE = 30 if FAST else 300
rng_s = np.random.default_rng(SEED + SCALE_UNITS)
say("", f"## Scale run: {SCALE_UNITS} units (added 10 Dec; {N_SCALE:,} runs per case)", "",
    f"The best {SCALE_UNITS} of the {len(Y)} YES units by shrunk profit, each once, in a random signing order; "
    f"{SCALE_PACE} signed a month, all live by month {int(np.ceil(SCALE_UNITS / SCALE_PACE))}; 1 coordinator per "
    f"{ASSUME['units_per_coordinator']} units; marketing {ASSUME['marketing_share']:.0%} of guest income. Ask = 90th-percentile cash need in the low case + 20%, rounded up to RM 100,000.", "")
# 12 Dec: the screen now finds 722 YES units, so the run takes the best 430 by shrunk profit (each listing once), in a
# random signing order; before, with 37 YES units, it drew 430 with repeats.
POOL = Y.sort_values("profit_shrunk", ascending=False).head(SCALE_UNITS).reset_index(drop=True)
res_s = {c: [company(POOL.iloc[rng_s.permutation(len(POOL))].reset_index(drop=True), case, rng_s, pace=SCALE_PACE,
                     mkt=ASSUME["marketing_share"])
             for _ in range(N_SCALE)] for c, case in CURVE_CASES.items()}
ask_s = float(np.ceil(q([x["need"] for x in res_s["low"]], 90) * (1 + ASSUME["seed_buffer"]) / 100_000) * 100_000)
mult_s = {c: [(ask_s + x["end"]) / ask_s for x in r] for c, r in res_s.items()}
need90_s = q([x["need"] for x in res_s["low"]], 90)
rep_s = min(res_s["low"], key=lambda x: abs(x["need"] - need90_s))
# Stress (real-estate and market risk): low case, plus income per listing down as in 2025 (supply +24.8%, revenue
# +2.05%), marketing at 10%, slower signing, and units drawn only from the weaker half of today's YES units.
weak = POOL.sort_values("profit_shrunk").head(len(POOL) // 2).reset_index(drop=True)
res_x = [company(weak.iloc[rng_s.integers(0, len(weak), SCALE_UNITS)].reset_index(drop=True), CURVE_CASES["low"], rng_s,
                 pace=ASSUME["pace_stress"], mkt=ASSUME["marketing_share_stress"], dm=ASSUME["demand_stress"]) for _ in range(N_SCALE)]
need_x90 = q([x["need"] for x in res_x], 90)
ask_x = float(np.ceil(need_x90 * (1 + ASSUME["seed_buffer"]) / 100_000) * 100_000)
stress_out = dict(ask=ask_x, need_p90=float(need_x90), contingency=max(ask_x - ask_s, 0.0),
                  end_p50=float(q([x["end"] for x in res_x], 50)), loss_share=float(np.mean([x["end"] < 0 for x in res_x])),
                  weak_units=len(weak))
scale_out = dict(units=SCALE_UNITS, pace=SCALE_PACE, runs=N_SCALE, ask=ask_s,
                 funds={c: float(v) for c, v in rep_s["parts"].items()} | {"buffer": ask_s - float(rep_s["need"]), "peak_month": rep_s["peak_month"]},
                 **{f"{c}_mult_p{p}": float(q(mult_s[c], p)) for c in CURVE_CASES for p in (10, 50, 90)},
                 **{f"{c}_end_p50": float(q([x["end"] for x in res_s[c]], 50)) for c in CURVE_CASES},
                 **{f"{c}_loss_share": float(np.mean([x["end"] < 0 for x in res_s[c]])) for c in CURVE_CASES},
                 plan_run_rate_p50=float(q([x["run_rate"] for x in res_s["plan"]], 50)),
                 base_run_rate_p50=float(q([x["run_rate"] for x in res_s["base"]], 50)),
                 marketing_share=ASSUME["marketing_share"], stress=stress_out)

# Extension (added 12 Dec): units 301-430 are funded but called only if the first SCALE_UNITS run above plan. Same
# model on the best EXT_UNITS; extension money = its ask minus the 300-unit ask; its value in each case = median cash
# at month 24 with EXT_UNITS minus with SCALE_UNITS. Own generator, so every number above stays the same.
POOL_X = Y.sort_values("profit_shrunk", ascending=False).head(EXT_UNITS).reset_index(drop=True)
rng_e = np.random.default_rng(SEED + EXT_UNITS)
res_e = {c: [company(POOL_X.iloc[rng_e.permutation(len(POOL_X))].reset_index(drop=True), case, rng_e, pace=SCALE_PACE,
                     mkt=ASSUME["marketing_share"]) for _ in range(N_SCALE)] for c, case in CURVE_CASES.items()}
ask_e = float(np.ceil(q([x["need"] for x in res_e["low"]], 90) * (1 + ASSUME["seed_buffer"]) / 100_000) * 100_000)
scale_out["extension"] = dict(units=EXT_UNITS, ask=ask_e, extra=ask_e - ask_s,
                              **{f"{c}_end_p50": float(q([x["end"] for x in res_e[c]], 50)) for c in CURVE_CASES},
                              **{f"{c}_gain": float(q([x["end"] for x in res_e[c]], 50) - scale_out[f"{c}_end_p50"]) for c in CURVE_CASES},
                              **{f"{c}_mult_on_ask": float(q([(ask_e + x["end"]) / ask_e for x in res_e[c]], 50)) for c in CURVE_CASES})
say("", f"## Extension to {EXT_UNITS} units (added 12 Dec; {N_SCALE} runs a case)", "",
    f"Ask for the best {EXT_UNITS}: RM {ask_e:,.0f} (RM {ask_e - ask_s:,.0f} more than for {SCALE_UNITS}). Change in median cash "
    f"at month 24 from units {SCALE_UNITS + 1}-{EXT_UNITS}: " + "; ".join(f"{c} RM {scale_out['extension'][c + '_gain']:+,.0f}" for c in CURVE_CASES)
    + ". The extension is called only if the first units run above the plan case.")

# Regulation shock (added 12 Dec, Sean: size a lease reserve, not a guess). At month SHOCK_M short stays are banned in
# every unit (e.g. a state cap or building bans; costs.md regulation list). Owners hold us to the 24-month leases, so
# each live unit is re-let furnished by the month at a share of its asking rent until month 24, and no new leases are
# signed. Reserve = 90th-percentile cash need in the low case under the shock + 20%, minus the ask (rounded up to
# RM 100,000; never below zero). Own generator, so every number above stays the same.
SHOCK_M, SHOCK_SHARE, SHOCK_SHARE_LOW = 12, 0.85, 0.70   # assumptions: monthly lets at 85% (70% in the bad case) of asking
rng_r = np.random.default_rng(SEED + 12)
res_r = {k: [company(POOL.iloc[rng_r.permutation(len(POOL))].reset_index(drop=True), CURVE_CASES[c], rng_r,
                     pace=SCALE_PACE, mkt=ASSUME["marketing_share"], shock=(SHOCK_M, sh)) for _ in range(N_SCALE)]
         for k, c, sh in [("base", "base", SHOCK_SHARE), ("low", "low", SHOCK_SHARE_LOW)]}
need_r90 = q([x["need"] for x in res_r["low"]], 90)
reserve = max(float(np.ceil((need_r90 * (1 + ASSUME["seed_buffer"]) - ask_s) / 100_000) * 100_000), 0.0)
# The RM 20 m raise (team decision): what each part of it is for (12 Dec structure)
RAISE, CAPABILITY = 20_000_000, 1_000_000   # capability: direct-booking site, pricing and data (assumption, costed list)
EXT = scale_out["extension"]["extra"]
jb = RAISE - ask_s - stress_out["contingency"] - reserve - CAPABILITY - EXT
scale_out["shock"] = dict(month=SHOCK_M, share=SHOCK_SHARE, share_low=SHOCK_SHARE_LOW, need_p90_low=float(need_r90),
                          reserve=reserve, **{f"{k}_end_p50": float(q([x["end"] for x in r], 50)) for k, r in res_r.items()},
                          **{f"{k}_loss_share": float(np.mean([x["end"] < 0 for x in r])) for k, r in res_r.items()},
                          **{f"{k}_need_p50": float(q([x["need"] for x in r], 50)) for k, r in res_r.items()})
scale_out["raise"] = dict(total=RAISE, kl_ops=ask_s, contingency=stress_out["contingency"], reserve=reserve,
                          capability=CAPABILITY, extension=EXT, jb_option=jb)
say("", f"## Regulation shock and the RM {RAISE / 1e6:.0f} m structure (added 12 Dec; {N_SCALE} runs a case)", "",
    f"Short stays banned in every unit at month {SHOCK_M}; leases run to month 24; units re-let by the month at "
    f"{SHOCK_SHARE:.0%} of asking (base) or {SHOCK_SHARE_LOW:.0%} (low case). Cash at month 24, median: base RM "
    f"{scale_out['shock']['base_end_p50']:,.0f} ({scale_out['shock']['base_loss_share']:.0%} of runs lose), low RM "
    f"{scale_out['shock']['low_end_p50']:,.0f} ({scale_out['shock']['low_loss_share']:.0%} lose). Low-case 90th-percentile need "
    f"RM {need_r90:,.0f}; with +20% minus the ask: reserve RM {reserve:,.0f}.", "",
    f"Raise RM {RAISE:,.0f} = KL operations (the ask) RM {ask_s:,.0f} + stress contingency RM {stress_out['contingency']:,.0f} "
    f"+ regulation reserve RM {reserve:,.0f} + capability RM {CAPABILITY:,.0f} + extension to {EXT_UNITS} units (gated) RM {EXT:,.0f} + Johor Bahru option (year 2, gated) RM {jb:,.0f}. "
    "Only the ask is expected to be drawn; the rest is called only if its trigger happens, and is otherwise returned.")


def payback_month(x):
    """Month when cumulative operating cash (deposits and furniture still held) is back to zero after its low point.
    Past month 24, extrapolated at the run rate of months 22-24 (assumption: leases renew on the same terms)."""
    k = int(np.argmin(x["cum"]))
    hit = np.where(x["cum"][k:] >= 0)[0]
    if len(hit):
        return float(k + hit[0] + 1)
    return float(H + -x["cum"][-1] / x["run_rate"]) if x["run_rate"] > 0 else float("inf")


pb = {c: [payback_month(x) for x in r] for c, r in res_s.items()}
scale_out["payback"] = {c: dict(p50=float(np.median(v)), share_by_36=float(np.mean(np.array(v) <= 36)),
                                share_by_48=float(np.mean(np.array(v) <= 48)), never=float(np.mean(np.isinf(v))))
                        for c, v in pb.items()}
scale_out["run_rate_p50"] = {c: float(q([x["run_rate"] for x in r], 50)) for c, r in res_s.items()}
# Added 12 Dec (review round 1): how many units the stop rule has ended by month 24, how many are still running, and
# the guest income the run earns in its second year (months 13-24). Read from the runs above; no new random draws.
scale_out["exits_p50"] = {c: float(q([x["exits"] for x in r], 50)) for c, r in res_s.items()}
scale_out["live_m24_p50"] = {c: float(q([x["started"] - x["exits"] for x in r], 50)) for c, r in res_s.items()}
scale_out["gross_y2_p50"] = {c: float(q([x["gross"][12:24].sum() for x in r], 50)) for c, r in res_s.items()}
say("", "Units at month 24 (median of runs): " + "; ".join(
    f"{c}: {scale_out['exits_p50'][c]:.0f} of {SCALE_UNITS} ended by the stop rule, {scale_out['live_m24_p50'][c]:.0f} still running, "
    f"guest income in year 2 RM {scale_out['gross_y2_p50'][c]:,.0f}" for c in CURVE_CASES) + ".")
say("", "Payback of the money drawn from operating cash (month cumulative cash returns to zero; after month 24, extrapolated "
    "at the months 22-24 run rate, leases assumed to renew on the same terms):", "",
    "| Case | Median month | Paid back by month 36 | By month 48 | Never (run rate <= 0) | Run rate, months 22-24 (RM a month) |",
    "|---|---|---|---|---|---|")
for c in CURVE_CASES:
    b = scale_out["payback"][c]
    say(f"| {c} | {b['p50']:.0f} | {b['share_by_36']:.0%} | {b['share_by_48']:.0%} | {b['never']:.0%} | "
        f"{scale_out['run_rate_p50'][c]:,.0f} |")
say(f"Ask: RM {ask_s:,.0f}.", "", "| Case | Multiple at month 24, median (10th-90th) | Cash at month 24, median (RM) | Runs that lose money |",
    "|---|---|---|---|")
for c in CURVE_CASES:
    say(f"| {c} | {q(mult_s[c], 50):.2f}x ({q(mult_s[c], 10):.2f}-{q(mult_s[c], 90):.2f}) | "
        f"{scale_out[f'{c}_end_p50']:,.0f} | {scale_out[f'{c}_loss_share']:.0%} |")
say("", f"Stress (low case; income per listing x{ASSUME['demand_stress']:.3f}; marketing {ASSUME['marketing_share_stress']:.0%}; "
    f"{ASSUME['pace_stress']} leases a month; units from the weaker {len(weak)} of {len(Y)} YES): 90th-percentile need RM {need_x90:,.0f}; "
    f"with +20%: RM {ask_x:,.0f}. Contingency over the scale ask: RM {stress_out['contingency']:,.0f}. "
    f"Cash at month 24, median: RM {stress_out['end_p50']:,.0f}; runs that lose money: {stress_out['loss_share']:.0%}.")
say("", "Use of funds (low-case run at the 90th-percentile need): " + ", ".join(
    f"{k} {v:,.0f}" for k, v in scale_out["funds"].items()) + ".",
    f"Limits: the {SCALE_UNITS} units are the best of today's {len(Y)} YES listings (one 2023 snapshot); owners must agree to sign; "
    "24 leases signed a month is untested; one market's demand is assumed "
    "not to fall when ZZKS adds its listings to it.")

summary = {"seed_rm": seed, "tranche1_rm": tranche1, "max_loss_rm": max(loss_all, 0), "max_loss_t1_rm": max(loss_t1, 0),
           "pool_yes": len(Y), "pool_buildings": int(Y.prop_name.nunique())} | {
    f"{n}_end_p{p}": float(q([x["end"] for x in R[n]], p)) for n in CASES for p in (10, 50, 90)} | {
    f"{n}_gate": float(np.mean([x["go"] for x in R[n]])) for n in CASES} | {
    f"t1_{n}_p{p}": float(q([x["end"] for x in T1[n]], p)) for n in CASES for p in (10, 50, 90)} | {
    f"t1_{n}_gate": float(np.mean([x["go"] for x in T1[n]])) for n in CASES} | {
    "ask_rm": tranche1, "later_round_rm": seed - tranche1,
    "base_staff0_p50": float(q(e0, 50))} | {
    f"plan_end_p{p}": float(q(ep, p)) for p in (10, 50, 90)} | {
    f"t1_plan_p{p}": float(q([x["end"] for x in T1_plan], p)) for p in (10, 50, 90)} | {
    "plan_gate": float(np.mean([x["go"] for x in R_plan])),
    "curve": {str(n): v for n, v in curve.items()}, "scale": scale_out, "fast_run": FAST}
(ROOT / "reports" / "money_summary.json").write_text(json.dumps(summary, indent=1))
(ROOT / "reports" / "money_summary.txt").write_text("\n".join(out) + "\n")
