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
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SEED, N_PILOT, H = 42, 10_000, 24
A = json.loads((ROOT / "tool" / "arbitrage_params.json").read_text())
S = pd.read_csv(ROOT / "reports" / "arbitrage_screen.csv")
AREA = {(a["area"], a["region"]): a for a in A["areas"]}
FEE, MAINT, STAY = A["fee"], A["maint"], A["stay"]
C = A["cost"]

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
}
CASES = {
    # demand multiple on the median, lease multiple on asking, costs (cleaning, utilities, internet, furnishing), ramp
    "low":  dict(demand="p50", lease=(1.00, 1.00), costs="high", ramp=True,  founders=True),
    "base": dict(demand="p50", lease=tuple(A["neg"]), costs="draw", ramp=False, founders=False),
    "high": dict(demand="p75", lease=(0.85, 0.85), costs="low",  ramp=False, founders=False),
}
out = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.append(s)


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


def unit_months(u, start, case, rng):
    """Cash a month for one unit over the horizon, its setup cash, and what it returns at exit or the end."""
    a = AREA[(u.area, u.region)]
    bf = a["bed"][min(max(int(u.rooms), 1), 4) - 1]
    med = a["p50"] * (a["p75"] / a["p50"] if case["demand"] == "p75" else 1.0) * bf
    k = rng.standard_normal()
    lease = u.lease * rng.uniform(*case["lease"])
    if case["costs"] == "draw":
        clean, util, net, furn = (rng.triangular(*C[c]) for c in ["cleaning", "utilities", "internet", "furnishing"])
    else:
        j = 2 if case["costs"] == "high" else 0
        clean, util, net, furn = (C[c][j] for c in ["cleaning", "utilities", "internet", "furnishing"])
    forecast = a["p50"] * bf * np.array(a["season"])          # the tool's forecast: the median unit
    gross = med * np.exp(a["sigma"] * k) * np.array(a["season"])
    be = (lease + C["utilities"][1] + C["internet"][1] + C["furnishing"][1] / 36) / (
        1 - FEE - MAINT - C["cleaning"][1] / a["adr"] / STAY)  # the tool's break-even gross (base costs)
    cash = np.zeros(H)
    setup = furn + ASSUME["deposit_months"] * lease + ASSUME["setup_per_unit"]
    cash[start] -= setup
    below, exit_m, g_log, f_log = 0, None, [], []
    for t in range(H - start):
        m = (start + t) % 12                                   # pilot starts in January (season index 0)
        g = gross[m] * (ASSUME["ramp"][0] if case["ramp"] and t < ASSUME["ramp"][1] else 1.0)
        cash[start + t] += g * (1 - FEE - MAINT) - clean * g / a["adr"] / STAY - util - net - lease
        g_log.append(g); f_log.append(forecast[m])
        if t >= 3:
            below = below + 1 if g < be else 0
            if below == 3:                                     # stop rule: exit this month
                exit_m = start + t
                cash[exit_m] += ASSUME["deposit_months"] * lease + ASSUME["furniture_resale"] * furn \
                    - ASSUME["exit_lease_months"] * lease
                break
    tied = 0.0 if exit_m is not None else ASSUME["deposit_months"] * lease + ASSUME["furniture_resale"] * furn
    return cash, tied, exit_m, np.array(g_log), np.array(f_log), be


def pilot(case, rng, staff=ASSUME["staff_per_month"]):
    u = pick(rng)
    cash = np.zeros(H); tied = 0.0; exits = 0; gate = []
    for i in range(2):                                         # tranche 1, from month 0
        c, t, e, g, f, be = unit_months(u.iloc[i], 0, case, rng)
        cash += c; tied += t; exits += e is not None
        gate.append((g[3:6].mean() >= be) and abs(g[3:6].sum() / f[3:6].sum() - 1) <= ASSUME["gate_band"]
                    if len(g) >= 6 else False)
    go = all(gate)
    if go:                                                     # tranche 2, from month 6
        for i in range(2, 5):
            c, t, e, *_ = unit_months(u.iloc[i], 6, case, rng)
            cash += c; tied += t; exits += e is not None
    over = staff + ASSUME["software_insurance_per_month"] + (ASSUME["founders_time_low"] if case["founders"] else 0)
    cash -= over
    cum = np.cumsum(cash)
    return dict(cum=cum, end=cum[-1] + tied, need=-cum.min(), go=go, exits=exits, units=5 if go else 2)


rng = np.random.default_rng(SEED)
R = {}
for name, case in CASES.items():
    R[name] = [pilot(case, rng) for _ in range(N_PILOT)]
staff0 = [pilot(CASES["base"], rng, staff=0) for _ in range(N_PILOT)]


def q(x, p):
    return np.percentile(x, p)


say("", "## Results over 24 months (10,000 pilots per case; 10th / 50th / 90th percentile)", "",
    "| Case | What it assumes | Tranche 2 goes ahead | Units that hit the stop rule (avg) | Maximum cash needed (RM) | "
    "Cash at month 24, incl. deposits and furniture at 30% (RM) |", "|---|---|---|---|---|---|")
desc = {"low": "average host; lease at asking; high costs (cleaning RM 250, furnishing RM 25k); slow start; founders' time costed",
        "base": "average host; lease 0-5% below asking; costs drawn low-high; staff RM 3k a month",
        "high": "top-quarter host; lease 15% below asking; low costs (furnishing RM 9k)"}
for name in CASES:
    r = R[name]
    need = [x["need"] for x in r]; end = [x["end"] for x in r]
    say(f"| {name.title()} | {desc[name]} | {np.mean([x['go'] for x in r]):.0%} | {np.mean([x['exits'] for x in r]):.1f} | "
        f"{q(need, 10):,.0f} / {q(need, 50):,.0f} / {q(need, 90):,.0f} | {q(end, 10):,.0f} / {q(end, 50):,.0f} / {q(end, 90):,.0f} |")
e0 = [x["end"] for x in staff0]
say("", f"Sensitivity, base case with no paid staff (founders unpaid): cash at month 24 "
    f"{q(e0, 10):,.0f} / {q(e0, 50):,.0f} / {q(e0, 90):,.0f}. Overheads decide the case at 5 units.")

seed = q([x["need"] for x in R["low"]], 90) * (1 + ASSUME["seed_buffer"])
seed = float(np.ceil(seed / 10_000) * 10_000)
t1 = [x for x in R["low"] if not x["go"]]
loss_all = -q([x["end"] for x in R["low"]], 1)
loss_t1 = -q([x["end"] for x in t1], 1) if t1 else float("nan")
say("", "## The ask", "",
    f"- **Seed: RM {seed:,.0f}** = the low case's 90th-percentile maximum cash need + 20%, rounded up to RM 10,000.",
    f"- Tranche 1 (2 units + overheads) is released first; tranche 2 (3 units) only if the gate passes "
    f"(base case: {np.mean([x['go'] for x in R['base']]):.0%} of pilots).",
    f"- **Maximum loss** (worst 1 in 100 low-case pilots, after deposits back and furniture sold at 30%): "
    f"RM {max(loss_all, 0):,.0f} if both tranches run; RM {max(loss_t1, 0):,.0f} if the gate stops it after tranche 1.",
    "- What investors buy: the data no portal has: actual nightly rates, occupancy, cleaning cost and agreed leases "
    "per building, and a live test of the tool's forecast.")

say("", "## Assumptions", "")
for k, v in ASSUME.items():
    say(f"- {k}: {v}")
say("- Each unit's demand is fixed for the pilot (which listing it turns out to be) times the month-of-year pattern; "
    "month-to-month noise beyond seasonality is not modelled, so the stop rule fires only for units that are "
    "below break-even most of the year.",
    "- Pilot starts in January; tranche 2 starts in July. Asking rents are March 2023 raised by the CPI to Oct 2026.")

# pnl.csv and the chart
rows = []
for name in CASES:
    M = np.array([x["cum"] for x in R[name]])
    for m in range(H):
        rows.append(dict(case=name, month=m + 1, p10=q(M[:, m], 10), p50=q(M[:, m], 50), p90=q(M[:, m], 90)))
pnl = pd.DataFrame(rows).round(0)
pnl.to_csv(ROOT / "reports" / "pnl.csv", index=False)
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
summary = {"seed_rm": seed, "max_loss_rm": max(loss_all, 0), "max_loss_t1_rm": max(loss_t1, 0),
           "pool_yes": len(Y), "pool_buildings": int(Y.prop_name.nunique())} | {
    f"{n}_end_p{p}": float(q([x["end"] for x in R[n]], p)) for n in CASES for p in (10, 50, 90)} | {
    f"{n}_gate": float(np.mean([x["go"] for x in R[n]])) for n in CASES}
(ROOT / "reports" / "money_summary.json").write_text(json.dumps(summary, indent=1))
(ROOT / "reports" / "money_summary.txt").write_text("\n".join(out) + "\n")
