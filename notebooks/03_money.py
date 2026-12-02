"""The money: owner's three units (low/base/high), value of a better rent, and the business case.

Run from repo root:  python notebooks/03_money.py   -> reports/money_summary.txt, reports/figures/
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.decision import LABEL, OPTIONS, Unit, empty_rent_2023, evaluate  # noqa: E402

lines = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); lines.append(s)


# Assumed profiles (the brief gives none) -- replace with the owner's real units
UNITS = [
    Unit("Unit 1, Cheras 3-room", "Cheras", size_sqft=900, rooms=3, bathroom=2),
    Unit("Unit 2, Cheras 2-room", "Cheras", size_sqft=750, rooms=2, bathroom=2),
    Unit("Unit 3, Kajang 3-room", "Kajang", size_sqft=1000, rooms=3, bathroom=2),
]

say("OWNER: best listing per unit over 24 months (RM, 2026 rents)")
rows = []
for u in UNITS:
    for case in ["low", "base", "high"]:
        r = evaluate(u, case)
        rows.append({"unit": u.name, "case": case, "best": LABEL[r["best"]],
                     **{f"rent_{o}": round(r[o]["rent"]) for o in OPTIONS},
                     **{f"net24_{o}": round(r[o]["net"]) for o in OPTIONS},
                     "payback_full_m": round(r["full"]["payback_m"]), "payback_partial_m": round(r["partial_aircon"]["payback_m"]),
                     "gain_vs_full": round(r["gain_vs_full"]), "gain_vs_empty": round(r["gain_vs_empty"])})
t = pd.DataFrame(rows)
say(t[["unit", "case", "best", "rent_empty", "rent_full", "payback_full_m", "payback_partial_m", "gain_vs_full"]].to_string(index=False))
base = t[t.case == "base"]
base = t[t.case == "base"]
say("\nHEADLINE KPI: break-even furniture budget (full furnishing beats leaving it empty only if it costs less)")
for u in UNITS:
    be = {c: evaluate(u, c)["full"]["breakeven_cost"] for c in ["low", "base", "high"]}
    say(f"  {u.name:<24} low RM {be['low']:,.0f} | base RM {be['base']:,.0f} | high RM {be['high']:,.0f}"
        f"   (quoted full package RM 10,000-20,000)")
gain = sum(evaluate(u, "base")[evaluate(u, "base")["best"]]["net"] - evaluate(u, "base")["empty"]["net"] for u in UNITS)
say(f"  Portfolio, base case: best option vs leaving all 3 empty = RM {gain:,.0f} over 24 months; "
    f"low case RM {sum(evaluate(u,'low')[evaluate(u,'low')['best']]['net']-evaluate(u,'low')['empty']['net'] for u in UNITS):,.0f}")
t.to_csv(ROOT / "reports" / "owner_units.csv", index=False)

# Value of a better rent estimate: error reduction x months (from model comparison)
mc = pd.read_csv(ROOT / "reports" / "model_comparison.csv")
g = lambda s, m, sc="Cheras+Kajang": mc[(mc.split == s) & (mc.model == m) & (mc.scope == sc)].MAE_RM.iloc[0]
say("\nPRICING ERROR in owner's units (Cheras+Kajang test listings)")
for s, lab in [("A_building_seen", "building has listings"), ("B_new_building", "new building")]:
    rule, mlr, gb = g(s, "0b Rule: building RM/sqft x size"), g(s, "2 Multiple linear (log rent)"), g(s, "4 Gradient boosting")
    say(f"  {lab:<22}: rule RM {rule:.0f}/month, multiple linear RM {mlr:.0f}, boosting RM {gb:.0f} "
        f"-> rule error over a 24-month tenancy RM {rule*24:,.0f}; "
        + (f"best model saves RM {(rule-min(mlr,gb))*24:,.0f}" if min(mlr, gb) < rule else "the simple rule is better here"))

# Business: list-ready check sold to agents / property managers (assumptions, to be validated)
say("\nBUSINESS CASE (assumptions labelled; low / high)")
snapshot = 13_626                    # unique KL+Selangor listings on mudah at one time (this data)
turns = (4, 6)                       # listing snapshots per year (avg 2-3 months listed) -- assumption
share = (0.02, 0.08)                 # share of listings checked by our customers -- assumption
price = (30, 60)                     # RM per check to agents/managers -- assumption
rs = pd.read_csv(ROOT / "reports" / "resampling_results.csv")  # repeated grouped CV (notebooks/05_resampling.py)
rb = rs[(rs.design == "B_grouped_kfold_by_building") & (rs.scope == "Cheras+Kajang")].groupby("method").MAE.mean()
saved_m = rb["Rule: building RM/sqft x size"] - rb["Multiple linear (log rent)"]  # the tool's model vs the owner's rule
value = (saved_m * 24, saved_m * 24)  # RM of pricing error avoided per 24-month tenancy, new or thinly listed building
for i, case in enumerate(["low", "high"]):
    checks = snapshot * turns[i] * share[i]
    rev = checks * price[i]
    say(f"  {case}: {checks:,.0f} checks/yr x RM {price[i]} = revenue RM {rev:,.0f}/yr; "
        f"value to customer per check ~RM {value[i]:,.0f} -> {value[i]/price[i]:.0f}x the price")
say("  Note: checks on buildings that already have listings save little (rule ~ model), so the product must sell the"
    " furnishing answer and new-building pricing, not rent alone.")

# Figure: 24-month net by option, base case
fig, ax = plt.subplots(figsize=(8, 4))
pv = base.set_index("unit")[[f"net24_{o}" for o in OPTIONS]]
pv.columns = [LABEL[o] for o in OPTIONS]
pv.plot.bar(ax=ax, color=["#9D9D9D", "#72B7B2", "#E45756"], rot=0)
ax.set_ylabel("Net income over 24 months, RM"); ax.set_xlabel("")
ax.set_title("Base case: rent minus empty months minus furniture used up")
fig.tight_layout(); fig.savefig(ROOT / "reports" / "figures" / "owner_net24_by_option.png", dpi=150); plt.close(fig)
(ROOT / "reports" / "money_summary.txt").write_text("\n".join(lines))

# ---------------------------------------------------------------- Simple P&L (all assumptions; to validate with our real-estate teammate)
say("\nP&L (RM; assumptions labelled)")
PILOT = {"product build (part-time developer, 6 months)": 25_000, "data refresh and hosting": 5_000,
         "sales to 5 agencies": 20_000, "contingency": 10_000}
RUN = {"low": {"developer": 36_000, "sales": 36_000, "data and hosting": 10_000, "other": 8_000},
       "high": {"developer": 60_000, "sales": 90_000, "data and hosting": 20_000, "other": 10_000}}
say(f"  Pilot, 6 months: RM {sum(PILOT.values()):,} = " + "; ".join(f"{k} {v:,}" for k, v in PILOT.items()))
pl_rows = []
for i, case in enumerate(["low", "high"]):
    checks = snapshot * turns[i] * share[i]
    rev = checks * price[i]
    cost = sum(RUN[case].values())
    profit = rev - cost
    payback = (sum(PILOT.values()) + 60_000) / profit * 12 if profit > 0 else None
    pl_rows.append(dict(case=case, revenue=round(rev), running_cost=cost, profit=round(profit),
                        payback_months=round(payback) if payback else None))
    say(f"  Year 1 after pilot, {case}: revenue RM {rev:,.0f} - running cost RM {cost:,} = RM {profit:,.0f}; "
        + (f"investors' RM 120k back in about {payback:.0f} months" if payback else "no payback: stop after the pilot (RM 60k at risk)"))
pd.DataFrame(pl_rows).to_csv(ROOT / "reports" / "pnl.csv", index=False)
(ROOT / "reports" / "money_summary.txt").write_text("\n".join(lines))
