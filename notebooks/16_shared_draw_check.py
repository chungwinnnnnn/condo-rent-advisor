"""Shared-draw check of the 300-unit scale run (review round 1, 12 Dec 2026).

Run from repo root after notebooks/03_money.py:
    python notebooks/16_shared_draw_check.py  -> reports/money_shared_draw.json, reports/money_shared_draw.md

Why: in notebook 03 every unit gets its own income draw ("which listing it turns out to be"), so in a 300-unit run good
and bad units average out and the portfolio earns close to the average unit. If instead the thing that sets income is
shared by every unit (our hosting quality, a weak year for KL Airbnb), all units move together. This notebook reruns
the scale run with ONE income draw per run, used by all 300 units, and compares it with the independent draws.

How: it loads notebook 03's own functions (draw_unit, run_unit, company_gated, gated_summary, payback_month) from its
source, so both runs use one model. Since review round 5 (12 Dec) the scale run is staged: Stage 1 (10 units) signs at
month 0 and the other 290 sign from month 7 only if Stage 1's months 4-6 reach the base case (notebook 03). Mode "independent" repeats notebook 03's scale run with the same seed and must reproduce its numbers
(checked below against reports/money_summary.json). Mode "shared" uses the same seed; each run draws its 300 units,
then one standard-normal income draw that every unit (Stage 1 included) uses in place of its own. All else is unchanged (lease, cost and
stop-rule draws per unit). A reviewer's scratch script gave the same shared-draw numbers (base 0.63x on RM 12.5 m,
61% of runs losing). Multiples are shown on the RM 20 m raise, as on the deck: (RAISE + cash at month 24) / RAISE;
money not drawn stays in the account and counts as returned.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAISE = 20_000_000          # team decision (10 Dec), as in reports/slides/build_deck_v3.py
FAST = "--fast" in sys.argv  # smoke test only; never quote its numbers

# ------------------------------------------------------------------ notebook 03's model, loaded from its source
src = (ROOT / "notebooks" / "03_money.py").read_text()


def cut(start, end):
    i = src.index(start)
    j = src.index(end, i)
    return src[i:j]


head = src[:src.index("rng = np.random.default_rng(SEED)")]          # imports, ASSUME, cases, pool, unit model
defs = "\n".join([
    cut("def q(x, p):", "\n\nsay("),
    cut("best = Y.sort_values(", "\n\n\ndef company("),               # CURVE_CASES (needs best, SIZES)
    cut("def company(", '\n\nsay("", f"## Sizing'),                  # also stage_one ... gated_summary, payback_month
])
ns = {"__file__": str(ROOT / "notebooks" / "03_money.py"), "__name__": "nb03"}
argv, sys.argv = sys.argv, ["03_money.py"]                          # notebook 03 reads --fast from argv
exec(compile(head + "\n" + defs, "03_money.py", "exec"), ns)
sys.argv = argv
Y, company_gated, gated_summary, CURVE_CASES, ASSUME, SEED, q = (ns[k] for k in (
    "Y", "company_gated", "gated_summary", "CURVE_CASES", "ASSUME", "SEED", "q"))
draw_unit = ns["draw_unit"]
SCALE_UNITS, SCALE_PACE, N_SCALE = 300, 24, (30 if FAST else 300)   # as in notebook 03's scale run
POOL = Y.sort_values("profit_shrunk", ascending=False).head(SCALE_UNITS).reset_index(drop=True)   # as in notebook 03 (12 Dec)
S1, REST = ns["stage_one"](POOL)                                   # Stage 1 and the rest, as in notebook 03 (review round 5)
GATE_TARGET = ns["gate_target"](S1)
M = json.loads((ROOT / "reports" / "money_summary.json").read_text())["scale"]
S1_ASK = M["stage1"]["ask"]                                        # Stage 1 money, from notebook 03


class SharedZ:
    """Wraps a generator: standard_normal() returns the run's shared income draw; every other call passes through."""
    def __init__(self, rng, z):
        self.rng, self.z = rng, z

    def standard_normal(self, *a):
        return self.z

    def __getattr__(self, k):
        return getattr(self.rng, k)


state = {"z": None}


def draw_unit_mode(u, case, rng):
    return draw_unit(u, case, rng if state["z"] is None else SharedZ(rng, state["z"]))


ns["draw_unit"] = draw_unit_mode                                    # company_gated() looks draw_unit up in ns


def scale_run(mode):
    rng = np.random.default_rng(SEED + SCALE_UNITS + 1)             # notebook 03's gated scale-run seed
    res = {}
    for c, case in CURVE_CASES.items():
        out = []
        for _ in range(N_SCALE):
            rest = REST.iloc[rng.permutation(len(REST))].reset_index(drop=True)
            state["z"] = float(rng.standard_normal()) if mode == "shared" else None
            out.append(company_gated(S1, rest, case, rng, GATE_TARGET, pace=SCALE_PACE, mkt=ASSUME["marketing_share"]))
        res[c] = out
    state["z"] = None
    need90 = q([x["open"]["need"] for x in res["low"]], 90)        # sized with the gate forced open, as in notebook 03
    ask = float(np.ceil(need90 * (1 + ASSUME["seed_buffer"]) / 100_000) * 100_000)
    summ = {"ask": ask, "low_need_p90": float(need90), "stage1_ask": S1_ASK}
    for c, r in res.items():
        g = gated_summary(r, ask, S1_ASK, RAISE)
        summ[c] = dict(
            gate_pass=g["gate_pass"],
            mult20_p10=g["mult20_p10"], mult20_p50=g["mult20_p50"], mult20_p90=g["mult20_p90"],
            mult_on_need_p50=g["mult_ask_p50"], mult_called_p50=g["mult_called_p50"], called_p50=g["called_p50"],
            end_p50=g["end_p50"], loss_share=g["loss_share"],
            exits_p50=g["exits_p50"], live_m24_p50=g["live_m24_p50"], live_m24_p50_all=g["live_m24_p50_all"],
            payback_p50=g["payback_p50"], payback_never=g["payback_never"], payback_by_36=g["payback_by_36"])
    return summ


R = {m: scale_run(m) for m in ("independent", "shared")}

# reproduction check: the independent mode must give notebook 03's scale-run numbers
if not FAST:
    assert R["independent"]["ask"] == M["ask"], (R["independent"]["ask"], M["ask"])
    for c in CURVE_CASES:
        assert abs(R["independent"][c]["end_p50"] - M[f"{c}_end_p50"]) < 1, c
        assert abs(R["independent"][c]["gate_pass"] - M["gate"]["pass_share"][c]) < 1e-12, c
        assert abs(R["independent"][c]["exits_p50"] - M["exits_p50"][c]) < 1e-9, c
        assert R["independent"][c]["payback_p50"] == M["payback"][c]["p50"], c

lines = [f"# Shared-draw check of the {SCALE_UNITS}-unit scale run (notebook 16)", "",
         f"{N_SCALE} runs per case; the best {SCALE_UNITS} of today's {len(Y)} YES units, in a random signing order; "
         f"{SCALE_PACE} leases a month. Multiples on the RM {RAISE / 1e6:,.0f} m raise, median (10th-90th). "
         "Independent = notebook 03 (each unit its own income draw; reproduces reports/money_summary.json). "
         "Shared = one income draw per run, used by every unit.", "",
         "| Case | Mode | Gate passes | Multiple on RM 20 m | Multiple on money called | Runs that lose money | Cash at month 24 (RM) | "
         "Units ended by stop rule | Still running at month 24 | Payback month (median) |", "|---|---|---|---|---|---|---|---|---|---|"]
for c in CURVE_CASES:
    for m in R:
        s = R[m][c]
        lines.append(f"| {c} | {m} | {s['gate_pass']:.0%} | {s['mult20_p50']:.2f}x ({s['mult20_p10']:.2f}-{s['mult20_p90']:.2f}) | "
                     f"{s['mult_called_p50']:.2f}x | {s['loss_share']:.0%} | "
                     f"{s['end_p50']:,.0f} | {s['exits_p50']:.0f} | {s['live_m24_p50']:.0f} | "
                     + ("never" if np.isinf(s["payback_p50"]) else f"{s['payback_p50']:.0f}") + " |")
lines += ["", f"Funding need (low case, 90th percentile + 20%): independent RM {R['independent']['ask']:,.0f}; "
          f"shared RM {R['shared']['ask']:,.0f}; the raise is RM {RAISE:,.0f}.", "",
          "Read: with independent draws the portfolio earns near the average YES unit. If one income level applies to "
          "every unit, the median run sits near the median unit, so the spread of outcomes is far wider. The Stage 1 gate "
          "now reads that shared level from the first 10 units: in the shared base case it passes in "
          f"{R['shared']['base']['gate_pass']:.0%} of runs (independent {R['independent']['base']['gate_pass']:.0%}), and a run "
          "that fails stops at 10 units, which caps the loss. The headline cases stay on independent draws; this result is "
          "disclosed next to them."]
print("\n".join(lines))
if not FAST:
    out = {"raise": RAISE, "runs": N_SCALE, "units": SCALE_UNITS, "pace": SCALE_PACE, "pool_yes": len(Y), **R}
    (ROOT / "reports" / "money_shared_draw.json").write_text(json.dumps(out, indent=1))
    (ROOT / "reports" / "money_shared_draw.md").write_text("\n".join(lines) + "\n")
