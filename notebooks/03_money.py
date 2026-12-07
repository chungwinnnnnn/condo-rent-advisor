"""The money for SewaTepat: value of one brief to an owner, and the business case (low / high).

Run from repo root after notebooks/09_sewatepat.py:
    python notebooks/03_money.py   -> reports/money_summary.txt, reports/pnl.csv, reports/figures/sewatepat_cumulative_cash.png
Every assumption is in ASSUME with its source or the word "assumption". Owner-unit numbers come from 09.
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from condo_rent.clean import clean, load_raw  # noqa: E402

lines = []


def say(*a):
    s = " ".join(str(x) for x in a); print(s); lines.append(s)


d, _ = clean(load_raw())
P = json.loads((ROOT / "tool" / "sewatepat_params.json").read_text())
units = pd.read_csv(ROOT / "reports" / "sewatepat_owner_units.csv")

ASSUME = {
    # market size: unique KL+Selangor listings on mudah.my at one time (this data, after cleaning) is a floor:
    # agencies also list on other portals, and some units never reach a portal.
    "listings_at_one_time": len(d),
    "vacancies_per_listing_per_year": {"low": 4, "high": 6},   # assumption: a listing stays up 2-3 months
    "share_briefed": {"low": 0.02, "high": 0.20},              # assumption: share of vacancies our paying agencies brief
    "price_full": 79, "price_reported": 49,                    # RM per vacancy brief (iteration 4 vote, P1)
    "share_reporting_back": {"low": 0.3, "high": 0.7},         # assumption: agencies that report agreed rent + days empty
    "running_cost": {"low": {"developer": 60_000, "sales": 50_000, "data licence and hosting": 20_000, "other": 20_000},
                     "high": {"developers": 180_000, "sales team": 180_000, "data licence and hosting": 50_000, "other": 40_000}},
    "pilot": {"build (part-time developer, 6 months)": 25_000, "data and hosting": 5_000,
              "sales to 5 agencies": 20_000, "contingency": 10_000},
    "seed_total": 250_000,
    "ramp": [1 / 3, 2 / 3, 1.0],                                # assumption: years 1-3 after the pilot reach 1/3, 2/3, all of steady state
}

say("VALUE OF ONE BRIEF TO AN OWNER (the owner's three units; 09_sewatepat.py, rents raised to Oct 2026)")
for _, u in units.iterrows():
    say(f"  {u['unit']:<24} one empty week = RM {u['week']:,.0f}  -> {u['week'] / ASSUME['price_full']:.1f}x the RM 79 price;"
        f" furnishing when it does not pay (low case) loses RM {-u['net_low']:,.0f} over 24 months")
ck = P.get("over_ask_share_ck", None)
if ck is not None:
    say(f"  In Cheras+Kajang {ck:.0%} of listings ask RM 200+ more than similar units in the same building (asking rents, 2023).")
say("  The brief pays for itself if it saves one empty week every 3-4 briefs. Our data has no days-on-market,"
    " so whether a price inside the range lets faster is the pilot's first test.")

say("\nBUSINESS CASE (RM per year at steady state; assumptions labelled in notebooks/03_money.py)")
pilot = sum(ASSUME["pilot"].values())
say(f"  Pilot, 6 months, 5 agencies: RM {pilot:,} = " + "; ".join(f"{k} {v:,}" for k, v in ASSUME["pilot"].items()))
say(f"  Seed RM {ASSUME['seed_total']:,}: RM {pilot:,} pilot, then RM {ASSUME['seed_total'] - pilot:,} only if 10+ agencies pay"
    " and 60%+ come back within 3 months.")
rows = []
for case in ["low", "high"]:
    vac = ASSUME["listings_at_one_time"] * ASSUME["vacancies_per_listing_per_year"][case]
    briefs = vac * ASSUME["share_briefed"][case]
    r = ASSUME["share_reporting_back"][case]
    avg_price = r * ASSUME["price_reported"] + (1 - r) * ASSUME["price_full"]
    rev = briefs * avg_price
    cost = sum(ASSUME["running_cost"][case].values())
    rows.append(dict(case=case, vacancies_per_year=round(vac), briefs_per_year=round(briefs), avg_price=round(avg_price, 1),
                     revenue=round(rev), running_cost=cost, profit=round(rev - cost)))
    say(f"  {case:<4}: {vac:,.0f} vacancies/yr x {ASSUME['share_briefed'][case]:.0%} briefed = {briefs:,.0f} briefs"
        f" x RM {avg_price:.0f} average = revenue RM {rev:,.0f}; running cost RM {cost:,}; profit RM {rev - cost:,.0f}")
pnl = pd.DataFrame(rows)

# Cumulative cash for investors, month by month: pilot spend in months 1-6, then the ramp.
cum = {}
for case in ["low", "high"]:
    r = pnl.set_index("case").loc[case]
    cash, path = 0.0, []
    for m in range(1, 61):
        if m <= 6:
            cash -= pilot / 6
        elif case == "low":
            pass                                 # low case: the stop rule fails, the RM 190k is never drawn
        else:
            year = min((m - 7) // 12, len(ASSUME["ramp"]) - 1)
            cash += (r.revenue * ASSUME["ramp"][year] - r.running_cost) / 12
        path.append(cash)
    cum[case] = path
low_loss = -min(cum["low"])
hi = cum["high"]
trough = -min(hi)
payback = next((m + 1 for m, c in enumerate(hi) if m > 6 and c >= 0), None)
say(f"  Low case: the stop rule fails after the pilot; investors lose at most RM {low_loss:,.0f}.")
say(f"  High case: deepest cash need RM {trough:,.0f} (inside the RM {ASSUME['seed_total']:,} seed); investors are paid back"
    + (f" in month {payback} from the start of the pilot." if payback else " after month 60."))
pnl["max_cash_need"] = [round(low_loss), round(trough)]
pnl["payback_month"] = [None, payback]
pnl.to_csv(ROOT / "reports" / "pnl.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(range(1, 61), [c / 1000 for c in cum["high"]], color="#0a9a5c", lw=2.5, label="High case")
ax.plot(range(1, 61), [c / 1000 for c in cum["low"]], color="#d63a3a", lw=2.5, label="Low case (stop after pilot)")
ax.axhline(0, color="#5a6476", lw=1); ax.axhline(-ASSUME["seed_total"] / 1000, color="#5a6476", lw=1, ls="--")
ax.text(1, -ASSUME["seed_total"] / 1000 + 8, "Seed RM 250k", color="#5a6476", fontsize=9)
ax.set_xlabel("Months from start of pilot"); ax.set_ylabel("Investors' cumulative cash, RM thousand")
ax.set_title("SewaTepat: investors' cash, low and high case"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(ROOT / "reports" / "figures" / "sewatepat_cumulative_cash.png", dpi=150); plt.close(fig)
(ROOT / "reports" / "money_summary.txt").write_text("\n".join(lines) + "\n")
