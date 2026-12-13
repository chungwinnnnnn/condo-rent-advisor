"""Build reports/slides/deck_v3.html (ZZKS angel pitch, outline v3) from deck_v3_src.html.

Every number is read from analysis outputs, as in the old build_deck.py (now in reports/archive/slides/):
- tool/arbitrage_params.json, reports/arbitrage_analysis.md (notebooks/14_arbitrage_screen.py): deal screen
- tool/sewatepat_params.json, reports/sealed_test.md, reports/price_edge.md, reports/airbnb_demand.md: model tests
- reports/money_summary.json (notebooks/03_money.py): pricing plan case, the sizing curve for the ask and its use of funds
- reports/listing_checks.json (notebooks/15_listing_checks.py): cleaned count, Cheras/Kajang counts
- reports/money_shared_draw.json (notebooks/16_shared_draw_check.py): the scale run with one income draw for every unit
- tool/arbitrage.html via tool/eval_tool.cjs (node): the Deal Desk's "offer up to" for the slide 8 example, so the deck
  shows the tool's own figure. Build the tool first (python tool/build_arbitrage.py).
Market and competitor figures are fixed text with the source on the slide (docs/ideation/arbitrage/market_and_competitors.md).
A value that only exists after the rerun of notebooks 14 and 03 is shown as an amber "after rerun" box, never guessed.
ASK_UNITS: set it after the rerun to the size the team picks from the sizing curve in reports/money_summary.txt.
Run from repo root:  python reports/slides/build_deck_v3.py"""
import base64
import csv
import json
import re
import subprocess
from pathlib import Path

RAISE_RM = 20_000_000  # team decision (10 Dec): raise RM 20 m. Units, use of funds and returns come from notebook 03's scale run
ASK_UNITS = 10  # notebook 03's own rule: the size where the plan and base multiples stop rising (5→10 +0.41/+0.30, 10→20 +0.13/+0.14)

ROOT = Path(__file__).resolve().parents[2]
D, R = ROOT / "reports" / "slides", ROOT / "reports"
A = json.loads((ROOT / "tool" / "arbitrage_params.json").read_text())
S = json.loads((ROOT / "tool" / "sewatepat_params.json").read_text())
M = json.loads((R / "money_summary.json").read_text())
LC = json.loads((R / "listing_checks.json").read_text())
SD = json.loads((R / "money_shared_draw.json").read_text())
RV = json.loads((R / "review_estimates.json").read_text())   # notebook 17: review-round-6 estimates, reproduced (12 Dec)
_sup = {o["market"]: o for o in RV["own_supply"]}
# Airbtics 2025: listings +24.8%, revenue per listing +2.05%, typed on slide 2 as raw figures (review round 5, B2: the old
# "income per listing -18%" divided one by the other and double-counted supply; docs/agent_mistakes_log.md #45)


def tool_eval(queries):
    """Run the built Deal Desk's decide() and maxYesLease() in node (tool/eval_tool.cjs)."""
    out = subprocess.run(["node", str(ROOT / "tool" / "eval_tool.cjs"), str(ROOT / "tool" / "arbitrage.html"), json.dumps(queries)],
                         check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def grab(file, pattern, flags=0):
    m = re.search(pattern, (R / file).read_text(), flags)
    assert m, f"{pattern!r} not found in {file}"
    return m.group(1)


num = lambda s: float(s.replace(",", ""))
c = lambda v: f"{v:,.0f}"
PEND = '<span class="pend">after rerun</span>'
ana = "arbitrage_analysis.md"
ana_txt = (R / ana).read_text()
rerun = "## F Pipeline fixes" in ana_txt

cnt = A["counts"]["All listings"]
new = S["test"]["New building (sealed 20% of buildings)"]
raw = num(grab("prelim_findings.md", r"([\d,]+) listings → "))
steps = json.loads((D / "tool_demo_steps.json").read_text())

# Stage A ladder: cross-validation table in sealed_test.md (error learned / hidden)
lad = re.findall(r"^\| ([^|]+?) \| RM ([\d,]+) \| RM ([\d,]+) \| \d+ \| [+-]\d+% \| RM [\d,]+ \|$", (R / "sealed_test.md").read_text(), re.M)
assert len(lad) == 9, lad
short = {"Rule: area x furnishing median": "Rule: area median", "Rule: building RM/sqft x size": "Rule: building RM/sq ft",
         "Extra trees (bagging, more random)": "Extra trees", "Random forest (bagging)": "Random forest",
         "LightGBM (boosting)": "LightGBM (chosen)", "XGBoost (boosting + row/column sampling)": "XGBoost",
         "Multiple linear (log rent)": "Multiple linear", "Simple linear (size only)": "Simple linear"}
lad_max = max(num(h) for _, _, h in lad)
rows = []
for name, learned, hidden in lad:
    col = "var(--green)" if "LightGBM" in name else "var(--amber)" if name.startswith("Rule") else "var(--blue)"
    rows.append(f'    <div class="br pair" style="grid-template-columns:270px minmax(0,1fr) 110px;font-size:24px;gap:14px"><div>{short.get(name, name)}</div>'
                f'<div><div class="tr" style="height:22px"><i style="background:{col}" data-w="{num(hidden):.0f}"></i></div>'
                f'<div class="tr" style="height:8px"><i class="ghost" data-w="{num(learned):.0f}"></i></div></div><div class="v" style="font-size:28px">{hidden}</div></div>')

# policy comparison (notebook 14, G1): units picked, typical and average year-1 result a unit; total = units x average
G1R = {k: (num(u), num(t), num(a)) for k, u, t, a in re.findall(
    r"^\| (Screen: YES|Rule: income ≥ 3 × lease|Lease every listing) \| ([\d,]+) \| \d+% \| (-?[\d,]+) \| (-?[\d,]+) \|",
    ana_txt.split("### G1")[1].split("### G2")[0], re.M)}
assert len(G1R) == 3, G1R
G1T = {k: u * a for k, (u, t, a) in G1R.items()}   # expected year-1 total of the units each policy picks (RM)
assert G1T["Screen: YES"] > G1T["Rule: income ≥ 3 × lease"] > G1T["Lease every listing"], G1T
G1 = {k: (f"+RM {v / 1e6:,.1f} m" if v >= 0 else f"−RM {-v / 1e6:,.1f} m") for k, v in G1T.items()}
seal = re.search(r"Development data: ([\d,]+) listings in ([\d,]+) buildings\. \*\*Sealed: ([\d,]+) listings in ([\d,]+) buildings",
                 (R / "sealed_test.md").read_text())
w200 = lambda name: grab("sealed_test.md", rf"\| {re.escape(name)} \| RM [\d,]+ \| RM [\d,]+ \| (\d+)% \|")

# max lease example: Cheras KL 3-room, median demand (E2 table)
ml = re.search(r"\| Cheras \(Kuala Lumpur\) \| 3BR \| [\d,]+ \| ([\d,]+) \| (-?[\d,]+) \|", ana_txt)
# the Deal Desk's "offer up to" (highest lease that still gets YES) for the same unit at its median asking rent
ml_tool = tool_eval([{"area": "Cheras", "region": "Kuala Lumpur", "rooms": 3, "lease": num(ml.group(1))}])[0]
ML_PAY = ml_tool["maxYesLease"] * sum(A["neg"]) / 2   # the tool's offer: highest asking rent that stays YES x what we pay (12 Dec)
assert ml_tool["own_page"] and ml_tool["verdict"] == "NO" and 0 < ML_PAY <= num(ml.group(2)), ml_tool
# review round 5 (B4): like with like on the slide, rent paid against rent paid: our most (break-even) vs the asking rent
# less the base-case 10% discount, and what that lease loses a month at the base case (the tool's own figure)
ML_PAID = num(ml.group(1)) * sum(A["neg"]) / 2
assert ml_tool["base_profit"] < 0 and ML_PAID > ML_PAY, ml_tool

# review round 5 (B3): policy comparison, notebook 14 G3 (tool/arbitrage_params.json policy_comparison). Shown honestly:
# units picked, typical (median) year-1 result a unit, total (units x average), share of picks that lose at typical income.
PC = A["policy_comparison"]
assert PC["screen"]["units"] == A["counts"]["All listings"]["YES"] and PC["screen"]["loss_share_median_income"] == 0
sgn = lambda v, d=0: (f"+RM {v:,.{d}f}" if v >= 0 else f"−RM {-v:,.{d}f}")
pc_m = lambda v: sgn(v / 1e6, 1) + " m"
HL = ' class="hl"'
POL_SHOW = [("screen", "Screen"), ("rule_3x", "3× rule"), ("rule_2x", "2× rule"), ("lease_all", "Lease all")]
# review round 6 (B4): the chance that a pick's first year loses money (notebook 14, G1 "Loses money in year 1 (avg chance)"),
# shown beside the share that loses at typical income, so the slide does not imply the screen's picks never lose
_g1 = ana_txt.split("### G1")[1].split("### G2")[0]
_ly = {lab: (num(u), int(v)) for lab, u, v in re.findall(r"^\| ([^|]+?) \| ([\d,]+) \| (\d+)% \|", _g1, re.M)}
assert all(_ly[PC[k]["name"]][0] == PC[k]["units"] for k in PC), _ly  # same policies, same unit counts as G3
LOSE_Y1 = {k: _ly[PC[k]["name"]][1] / 100 for k in PC}
assert (LOSE_Y1["screen"], LOSE_Y1["rule_3x"], LOSE_Y1["rule_2x"]) == (0.47, 0.42, 0.50), LOSE_Y1
# the means behind the totals are pulled up by the income tail: summing each unit's median year instead (screen csv, med12),
# leasing every listing the council allows loses about RM 147 m
_scr_all = list(csv.DictReader(open(R / "arbitrage_screen.csv")))
_la = [r for r in _scr_all if r["council_bar"] != "True"]
assert len(_la) == PC["lease_all"]["units"], len(_la)
LEASE_ALL_MED = sum(float(r["med12"]) for r in _la)
assert abs(sum(float(r["m12"]) for r in _la) - PC["lease_all"]["total"]) < 1 and -150e6 < LEASE_ALL_MED < -140e6, LEASE_ALL_MED
pol_rows = "\n".join(
    f'    <tr{HL if k == "screen" else ""}><td>{lab}</td><td class="r">{PC[k]["units"]:,}</td>'
    f'<td class="r">{sgn(PC[k]["typical"])}</td><td class="r">{pc_m(PC[k]["total"])}</td>'
    f'<td class="r">{PC[k]["loss_share_median_income"]:.0%}</td><td class="r">{LOSE_Y1[k]:.0%}</td></tr>' for k, lab in POL_SHOW)

# money: plan case and sizing curve exist only after the rerun of notebook 03
curve = M.get("curve")
_yes_area = {}
_yes_bld = 0
for _d in A["deals"]:  # deal_cols: prop_name, area, region, n, yes, ...
    _yes_area[_d[1]] = _yes_area.get(_d[1], 0) + _d[4]
    _yes_bld += _d[4] > 0
assert sum(_yes_area.values()) == A["yes_units"]["n"], "YES units by area must add up to the YES count"
assert A["counts"]["All listings"]["YES"] == A["yes_units"]["n"]
print("YES buildings in the deal list:", _yes_bld, "| yes_units.buildings:", A["yes_units"]["buildings"])
pick = curve.get(str(ASK_UNITS)) if (curve and ASK_UNITS) else None
SC = M.get("scale")  # notebook 03's scale run (430 units); returns are restated on the RAISE_RM raised
assert SC is None or "stress" in SC, "rerun notebook 03: the scale run has no stress test"
mult = lambda case: f'{(RAISE_RM + SC[f"{case}_end_p50"]) / RAISE_RM:.2f}×' if SC else PEND
RAISE_UNITS = SC["units"] if SC else None
for _c in ("low", "base", "plan", "high"):  # notebook 16's independent mode reproduces notebook 03 (same seed)
    assert abs(SD["independent"][_c]["end_p50"] - SC[f"{_c}_end_p50"]) < 1 and SD["raise"] == RAISE_RM, _c
plan_unit = (f'+RM {c(pick["plan_run_rate_p50"] / ASK_UNITS)}' if pick else PEND)

# 12 Dec: the scale run takes the best RAISE_UNITS YES units by shrunk profit (notebook 03's POOL); GTM areas and the
# ROI walk-through (deck v4 backup) are read from the same rows
_scr = [r for r in csv.DictReader(open(R / "arbitrage_screen.csv")) if r["verdict"] == "YES"]
assert len(_scr) == cnt["YES"]
POOL = sorted(_scr, key=lambda r: -float(r["profit_shrunk"]))[:RAISE_UNITS]
_mk = {}
for r in POOL:
    _mk[r["market"]] = _mk.get(r["market"], 0) + 1
GTM = sorted(_mk.items(), key=lambda kv: -kv[1])[:2]
_pb = {}
for r in POOL:
    _pb[r["prop_name"]] = _pb.get(r["prop_name"], 0) + 1
assert (len(_pb), max(_pb.values())) == (153, 15), (len(_pb), max(_pb.values()))  # review round 6 (B5)
LK, WEAR = sum(A["neg"]) / 2, 1 - A["resale"]
_cost = {k: v[1] for k, v in A["cost"].items()}
_fix = _cost["utilities"] + _cost["internet"] + _cost["furnishing"] * WEAR / 36
_u = sorted(POOL, key=lambda r: float(r["base_profit"]))[len(POOL) // 2]   # the median unit of the pool
_ls, _bp, _be = float(_u["lease"]) * LK, float(_u["base_profit"]), float(_u["be_gross"])
_cc = _ls + _fix
_g = _be * (_bp + _cc) / _cc
_K = 1 - A["fee"] - A["maint"]
_clean = _g * _K - _cc - _bp
_rows = [("Guest income (market median, %d bedrooms)" % int(float(_u["rooms"])), _g), ("Airbnb host fee (15.5%)", -_g * A["fee"]),
         ("Maintenance (3%)", -_g * A["maint"]), (f"Cleaning (RM {_cost['cleaning']} a stay, {A['stay']:.0f} nights a stay)", -_clean),
         ("Utilities", -_cost["utilities"]), ("Internet", -_cost["internet"]),
         (f"Furniture used up (RM {_cost['furnishing']:,}, 36 months, 30% sold)", -_cost["furnishing"] * WEAR / 36),
         # review round 5 (B10): the 2023 asking rent, raised by the rent index to 2026, then what we pay
         (f"Lease (2023 asking RM {float(_u['rent']):,.0f}, +{(float(_u['lease']) / float(_u['rent']) - 1) * 100:.1f}% to RM {float(_u['lease']):,.0f}; we pay {LK:.0%})", -_ls)]
assert abs(sum(v for _, v in _rows) - _bp) < 0.5, (sum(v for _, v in _rows), _bp)
_tr = lambda lab, v, cls="": f'    <tr{cls}><td>{lab}</td><td class="r">{"−" if v < 0 else ""}RM {abs(v):,.0f}</td></tr>'
roi_rows = "\n".join(_tr(l, v) for l, v in _rows) + "\n" + _tr("Profit a month", _bp, ' class="tot"')
_dep, _setup = 3.5 * _ls, 500
_in = _cost["furnishing"] + _dep + _setup
roi_money = "\n".join([_tr("Furniture", _cost["furnishing"]), _tr("Deposits and advance rent (3.5 months)", _dep), _tr("Setup", _setup),
                       _tr("Money in", _in, ' class="tot"'),
                       f'    <tr><td>Return a year (12 × profit ÷ money in)</td><td class="r">{12 * _bp / _in:.0%}</td></tr>',
                       f'    <tr><td>Furniture repaid from cash</td><td class="r">{_cost["furnishing"] / (_bp + _cost["furnishing"] * WEAR / 36):.0f} months</td></tr>'])
roi_co = "\n".join([_tr("Money called (low-case need + 20%)", SC["ask"]), _tr("Guest income, year 2", SC["gross_y2_p50"]["base"]),
                    _tr("Operating cash a month, months 22-24", SC["run_rate_p50"]["base"]),
                    f'    <tr><td>Units running at month 24 (stop rule ended the rest)</td><td class="r">{SC["live_m24_p50"]["base"]:.0f} of {RAISE_UNITS}</td></tr>',
                    _tr("Cash gain at month 24 (deposits and furniture counted)", SC["base_end_p50"], ' class="tot"'),
                    f'    <tr><td>Multiple on money called · on RM {RAISE_RM / 1e6:.0f} m · cash-positive by</td><td class="r">{SC["mult_called_p50"]["base"]:.2f}× · {mult("base")} · month {SC["payback"]["base"]["p50"]:.0f}</td></tr>'])
assert abs(SC["mult_called_p50"]["base"] - (SC["ask"] + SC["base_end_p50"]) / SC["ask"]) < 0.01  # median called = the ask here

FUND_ROWS = [("deposits", "Deposits and advance rent"), ("furniture", "Furniture"), ("setup", "Setup and stamping"),
             ("overheads", "Staff, software, insurance"), ("marketing", "Marketing"),
             ("operations", "Rent and running costs, less guest income"), ("buffer", "Buffer (20% + rounding)")]
# Use of funds as a donut. A pie cannot show a negative part, so the slices are the gross uses of cash and the
# guest income that offsets rent and running costs is shown under the chart, down to the raise.
# the furniture label gets the per-unit figure below
PIE = [("furniture", "Furniture", "#2563eb"), ("marketing", "Marketing", "#0a9a5c"), ("buffer", "Buffer (20% + rounding)", "#7c3aed"),
       ("overheads", "Staff, setup, software, insurance", "#c27c00"), ("deposits", "Deposits and advance rent", "#0891b2")]
PIE_MERGE = {"overheads": ("overheads", "setup")}  # setup (1%) shown with staff and software, so the legend is shorter  # colour order checked with the dataviz validator (light, CVD)
if SC:
    f = SC["funds"]
    assert abs(sum(f[k] for k, _ in FUND_ROWS) - SC["ask"]) < 1, "use of funds must add up to the model's ask"
    cont = SC["stress"]["contingency"]
    held = RAISE_RM - SC["ask"] - cont
    assert held >= -1, "the raise must cover the model's need plus the stress contingency"
    RS = SC["raise"]  # notebook 03 (12 Dec): what the money above the need and contingency is for
    assert abs(RS["kl_ops"] - SC["ask"]) < 1 and abs(RS["reserve"] + RS["capability"] + RS.get("extension", 0) + RS["jb_option"] - held) < 1, RS
    S1N = SC["stage1"]["n"] if "stage1" in SC else 0
    # Stage 1 (notebook 03, review round 5): serviced residences / studios first, then the best other buildings
    S1_SR = sum(u["property_type"] in SC["stage1"]["types"] for u in SC["stage1"]["units"])
    assert len(SC["stage1"]["units"]) == S1N == 10 and 0 < S1_SR <= S1N, S1_SR
    assert abs(RS["called_for_kl"] + RS["committed_on_trigger"] - RAISE_RM) < 1 and abs(RS["unallocated"] - RS["jb_option"]) < 1, RS
    assert abs(RS["contingency"] + RS["reserve"] + RS["capability"] + RS["extension"] + RS["unallocated"] - RS["committed_on_trigger"]) < 1, RS
    # review round 6 (B1): best first at SC["pace"] a month after the gate, units 301-430 sign in months 19-24 (1-based); so the
    # extension lowers month-24 cash in every case (outputs stop at month 24)
    EXT_M = (SC["gate"]["month"] + 1 + (SC["units"] - S1N) // SC["pace"], SC["gate"]["month"] + 1 + (SC["extension"]["units"] - S1N - 1) // SC["pace"])
    assert EXT_M == (19, 24), EXT_M
    EXT_LAB = f"Extension to {SC['extension']['units']} units, gated, signs months {EXT_M[0]}–{EXT_M[1]}"
    assert all(SC["extension"][f"{k}_gain"] < 0 for k in ("low", "base", "plan", "high")), SC["extension"]
    # review round 6 (B2): "cash-positive by month N" = notebook 03's payback_month (cumulative cash, after all money spent so far,
    # turns positive and stays). In the top quarter that happens before the gate, so the scale-up pays for itself
    assert SC["payback"]["high"]["p50"] <= SC["gate"]["month"] < SC["payback"]["base"]["p50"], SC["payback"]
    assert SC["shock"]["reserve_m12"] == 0 and SC["shock"]["reserve"] == SC["shock"]["reserve_late"], SC["shock"]
    SC_LAST = (SC["gate"]["month"] + -(-(SC["units"] - S1N) // SC["pace"])) if "gate" in SC else -(-SC["units"] // SC["pace"])
    furn_unit = f["furniture"] / f.get("units_by_peak", SC["units"])  # staged plan: units signed by the month of peak need
    # low case furniture a unit: notebook 14's high furnishing cost, an assumption (Airbtics gives RM 6,697-11,894 by size)
    assert abs(furn_unit - A["cost"]["furnishing"][2]) < 1, furn_unit
    # 13 Dec (team): use of funds by purpose, not by stage. The extension money (units 301-430, gated) is split by notebook 03
    # into the same parts as the 300-unit ask and added to them (UF = by-purpose totals; adds up to the raise with RISK, capability, JB)
    XF = SC["extension"]["funds"]
    assert abs(sum(XF.values()) - RS["extension"]) < 1, XF
    UF = {k: f[k] + XF[k] for k in XF}
    EXT_N = SC["extension"]["units"]
    assert abs(UF["furniture"] - furn_unit * SC["extension"]["units_by_peak"]) < 1, UF
    lab_of = {"furniture": f"Furniture (RM {furn_unit:,.0f} a unit, low-case sizing)"}  # review round 5 (B8): base case uses RM 15,000
    lab_of["buffer"] = "Cash buffer (20% + rounding)"
    parts = ([(sum(UF.get(j, 0.0) for j in PIE_MERGE.get(k, (k,))), lab_of.get(k, lab), col) for k, lab, col in PIE] + [(cont + RS["reserve"], "Risk reserves", "#be123c")]  # 13 Dec (team): contingency and regulation reserve as one line
             + [(RS["capability"], "Direct booking, pricing, data", "#64748b")]
             + [(RS["unallocated"], "Johor Bahru option (unallocated)", "#94a3b8")])  # review round 5 (A3/B6): the residual of the raise
    gross = sum(v for v, _, _ in parts)
    assert abs(gross + UF["operations"] - RAISE_RM) < 1
    arcs, legend, at = [], [], 0.0
    # printed lines are rounded to RM 0.1 m; furniture is printed as the rounded gross less the other printed lines,
    # so the printed lines add up to the printed gross and match the report (RM 7.4 m)
    shown = [float(f"{v / 1e6:.1f}") for v, _, _ in parts]
    _fi = [i for i, (_, lab, _) in enumerate(parts) if lab.startswith("Furniture")][0]
    shown[_fi] = round(float(f"{gross / 1e6:.1f}") - sum(x for i, x in enumerate(shown) if i != _fi), 1)
    assert abs(shown[_fi] - parts[_fi][0] / 1e6) < 0.1, shown
    for (v, lab, col), v_show in zip(parts, shown):
        p = v / gross * 100
        arcs.append(f'<circle r="15.915" cx="21" cy="21" pathLength="100" stroke="{col}" style="--p:{max(p - .6, .3):.2f};'
                    f'stroke-dashoffset:{-at:.2f}"><title>{lab}: RM {v:,.0f} ({p:.0f}%)</title></circle>')
        legend.append(f'<li><i style="background:{col}"></i><span>{lab}</span><b>RM {v_show:,.1f} m</b></li>')  # shares are in the slice tooltips
        at += p
    net = UF["operations"]
    funds = (f'<div class="pie-wrap"><svg class="pie" viewBox="0 0 42 42" role="img" aria-label="Use of funds, RM {c(gross)} gross">'
             + "".join(arcs) + f'<text x="21" y="20.2" text-anchor="middle" class="pie-n">RM {gross / 1e6:,.1f} m</text>'
             f'<text x="21" y="25" text-anchor="middle" class="pie-l">gross uses</text></svg>'
             f'<ul class="pie-leg">{"".join(legend)}</ul></div>'
             f'<div class="pie-net"><span>Less net guest income</span>'
             f'<b>{"−" if net < 0 else "+"}RM {abs(net) / 1e6:,.1f} m</b></div>'
             f'<div class="pie-net tot"><span>= Total raise</span><b>RM {RAISE_RM / 1e6:,.0f} m</b></div>')
else:
    funds = f'<div class="pie-net tot"><span>Use of funds</span><b>{PEND}</b></div>'

fill = {
    "RV_BASE": f"{RV['refit']['base']['mult20']:.2f}×", "RV_LOSE": f"{RV['refit']['base']['lose'] * 100:.0f}",
    "RV_RES18": f"{RV['ban_m18']['reserve'] / 1e6:.1f}", "RV_TAX": f"{RV['service_tax']['tax_p50'] / 1e6:.1f}",
    "RV_SK_N": str(_sup["Seri Kembangan"]["our_units"]), "RV_SK_ADD": f"{_sup['Seri Kembangan']['added'] * 100:.0f}",
    "RV_SK_L": f"{_sup['Seri Kembangan']['airroi_active']:.0f}", "RV_RW_N": str(_sup["Rawang"]["our_units"]),
    "RV_RW_ADD": f"{_sup['Rawang']['added'] * 100:.0f}", "RV_RW_L": f"{_sup['Rawang']['airroi_active']:.0f}",
    "NO_PER100": f'{cnt["NO"] / cnt["n"] * 100:.1f}',
    "N_S": c(cnt["n"]), "RAW": f"{raw:.0f}", "RAW_S": c(raw),
    "CK_ALL": str(LC["ck_listings"]), "CK_ALL_S": c(LC["ck_listings"]),
    # one Cheras + Kajang figure (12 Dec): every cleaned listing whose area name has Cheras or Kajang, Bandar Mahkota
    # Cheras included (the set the rent tests use); docs/decisions.md
    "CK_BLD_ALL": c(LC["ck_buildings_all"]),
    "CLEAN": str(LC["clean"]), "CLEAN_S": c(LC["clean"]),
    "MED_F": grab("prelim_findings.md", r"RM ([\d,]+) fully furnished"),
    "MED_E": grab("prelim_findings.md", r"RM ([\d,]+) not furnished"),
    "DEV_N": seal.group(1), "DEV_B": seal.group(2), "SEAL_N": seal.group(3), "SEAL_B": seal.group(4),
    "LADDER": "\n".join(rows), "LAD_MAX": f"{lad_max:.0f}",
    "A_M": c(new["err_ck"]), "A_R": c(new["rule_ck"]),
    "A_W200": w200("LightGBM (boosting)"), "A_RW200": w200("Rule: building RM/sqft x size"),
    "B_M": f'{num(grab("price_edge.md", r"AUC ([\d.]+) vs area base rate")):.2f}',
    "B_R": f'{num(grab("price_edge.md", r"vs area base rate ([\d.]+)")):.2f}',
    "C_M": grab("airbnb_demand.md", r"best model RM (\d+)"),
    "C_R": grab("airbnb_demand.md", r"leave-one-out MAE RM (\d+)"),
    "DRAWS": c(A["n_draws"]),
    "ML_ASK": ml.group(1), "ML_MAX": ml.group(2), "ML_YES": c(ML_PAY),
    "FURN_B": grab(ana, r"Months to repay furnishing \(RM ([\d,]+)\) at base"),
    "YP": c(A["yes_units"]["profit"]),
    "PB": grab(ana, r"Months to repay furnishing \(RM [\d,]+\) at base: median (\d+)"),
    "PLAN_UNIT": plan_unit,
    "YES": c(cnt["YES"]), "YES_B": str(A["yes_units"]["buildings"]),
    # TAM RM 2.2 bn and 71,101 homes, SAM 34,576 homes in KL + Selangor + Johor (DOSM; 13 Dec: Johor added, whole state); SAM revenue pro rata by homes
    "SAM_RM": f"{2.2e9 * (19095 + 8207 + 7274) / 71101 / 1e9:.2f} bn",  # DOSM count: Selangor 19,095 + KL 8,207 + Johor 7,274 = 34,576 homes
    # SOM (12 Dec): guest income of the 430-unit plan in months 13-24, base case, median run (notebook 03)
    "SOM_RM": f'RM {SC["gross_y2_p50"]["base"] / 1e6:,.1f} m',
    "CPI": grab(ana, r"Rents paid \(CPI 04110\) since March 2023: \+([\d.]+)%"),
    "ASK_H": (f'We raise RM {RAISE_RM / 1e6:,.0f} million to lease and run {RAISE_UNITS} condo-type units.' if pick
              else f'RM {PEND} buys {PEND} units and the first building-level data in Cheras and Kajang.'),
    "FUNDS": funds,
    "ASK_UNITS": str(ASK_UNITS) if pick else PEND,
    "RAISE_M": f"{RAISE_RM / 1e6:,.0f}", "RAISE_UNITS": str(RAISE_UNITS) if pick else PEND,
    "LISTINGS_NEED": (f"{RAISE_UNITS / (cnt['YES'] / cnt['n']) / 1000:,.0f},000" if SC else PEND),
    "SC_ASK": (f"{SC['ask'] / 1e6:,.1f}" if SC else PEND), "SC_CONT": (f"{SC['stress']['contingency'] / 1e6:,.1f}" if SC else PEND),
    "SC_PACE": str(SC["pace"]) if SC else PEND, "SC_RUNS": str(SC["runs"]) if SC else PEND,
    # staged plan (notebook 03, review round 5): Stage 1 at month 0, the rest from the gate month at SC_PACE a month
    "SC_LIVE": str(SC_LAST) if SC else PEND, "SC_LIVE1": str(SC_LAST + 1) if SC else PEND,
    "SC_LOWLOSS": (f"{SC['low_loss_share'] * 100:.0f}" if SC else PEND),
    "SC_XLOSS": f"{SC['stress']['loss_share'] * 100:.0f}",
    "LIVE24": f"{SC['live_m24_p50']['base']:.0f}",
    "UNDRAWN": f"{(RAISE_RM - SC['ask']) / 1e6:,.1f}",
    **{f"PB_{k.upper()}": f"{SC['payback'][k]['p50']:.0f}" for k in ("low", "base", "plan", "high")},
    "SD_BASE": f"{SD['shared']['base']['mult20_p50']:.2f}×", "SD_ASK": f"{SD['shared']['ask'] / 1e6:,.1f}",
    "HELD": f"{held / 1e6:,.1f}", "ASK10": f"{(SC['stage1']['ask'] if SC and 'stage1' in SC else curve['10']['ask']) / 1e6:,.2f}",
    # policy comparison, typical first year a unit (notebook 14, section G1)
    "G_SCREEN": G1["Screen: YES"], "G_RULE3": G1["Rule: income ≥ 3 × lease"], "G_ALL": G1["Lease every listing"], "SD_BASE_LOSS": f"{SD['shared']['base']['loss_share'] * 100:.0f}",
    "Y_PUCHONG": str(_yes_area.get("Puchong", 0)), "Y_RAWANG": str(_yes_area.get("Rawang", 0)),
    "GTM_1": GTM[0][0], "GTM_1N": str(GTM[0][1]), "GTM_2": GTM[1][0], "GTM_2N": str(GTM[1][1]),
    "SC_JB": f'{SC["raise"]["unallocated"] / 1e6:,.1f}', "SC_EXT": f'{SC["raise"].get("extension", 0) / 1e6:,.1f}', "EXT_UNITS": str(SC.get("extension", {}).get("units", "")), "SC_CAP": f'{SC["raise"]["capability"] / 1e6:,.1f}', "SC_RES": f'{SC["raise"]["reserve"] / 1e6:,.1f}',
    "SHOCK_BASE": (("a loss of" if SC["shock"]["base_end_p50"] < 0 else "a gain of") + f' RM {abs(SC["shock"]["base_end_p50"]) / 1e6:,.1f}'),
    "ROI_UNIT": f'{_u["prop_name"]}, {_u["area"]}', "ROI_ROWS": roi_rows, "ROI_MONEY": roi_money, "ROI_CO": roi_co,
    "Y_CK": str(sum(v for a, v in _yes_area.items() if re.search("cheras|kajang", a, re.I))),
    "M_LOW": mult("low"), "M_BASE": mult("base"), "M_PLAN": mult("plan"), "M_HIGH": mult("high"),
    "STEPS": "\n".join(f'    <li data-t="{s["t"]}"><b>{i + 1}</b>{s["label"]}</li>' for i, s in enumerate(steps)),
    # review round 5 (B3-B10): values added for the gated run and the honest comparisons
    "ML_PAID": c(ML_PAID), "ML_LOSS": c(-ml_tool["base_profit"]),
    "FIRST_LEASE": c(A["unit_economics"]["first_lease_profit_p50"]),
    "POL_ROWS": pol_rows,
    **{f"POL_{k.upper()}_{x}": v for k in PC for x, v in (("U", f'{PC[k]["units"]:,}'), ("T", sgn(PC[k]["typical"])),
                                                         ("TOT", pc_m(PC[k]["total"])), ("L", f'{PC[k]["loss_share_median_income"]:.0%}'))},
    "S1_SR": str(S1_SR), "GATE_BASE": f'{SC["gate"]["pass_share"]["base"] * 100:.0f}', "GATE_START": str(SC["gate"]["month"] + 1),
    "GATE_M": str(SC["gate"]["month"]), "GATE_TGT": c(SC["gate"]["target"]),
    **{f"MC_{k.upper()}": f'{SC["mult_called_p50"][k]:.2f}×' for k in ("low", "base", "plan", "high")},
    "LOSS_BASE": f'{SC["base_loss_share"] * 100:.0f}', "PB_LOW_NEVER": f'{SC["payback"]["low"]["never"] * 100:.0f}',
    "SC_CALLED": f'{RS["called_for_kl"] / 1e6:,.1f}', "SC_TRIG": f'{RS["committed_on_trigger"] / 1e6:,.1f}',
    "RES_M": str(SC["shock"]["late"]["month"]), "SC_RISK": f'{(SC["raise"]["contingency"] + SC["raise"]["reserve"]) / 1e6:,.1f}',  # 13 Dec: stress contingency + regulation reserve, shown as one line
    "RES_M12_UNITS": str(S1N + (SC["shock"]["month"] - SC["gate"]["month"]) * SC["pace"]),
    "SD_GATE": f'{SD["shared"]["base"]["gate_pass"] * 100:.0f}',
    # review round 6 (B4, B5, B10, B1)
    **{f"POL_{k.upper()}_LY": f"{LOSE_Y1[k]:.0%}" for k in PC},
    "LEASE_ALL_MED": pc_m(LEASE_ALL_MED),
    "POOL_B": str(len(_pb)), "POOL_BMAX": str(max(_pb.values())),
    "ROOM_BED": f'{A["room_ratio_bed"]:.0%}', "ROOM_PERBED": f'{A["room_ratio_perbed"]:.0%}',
    "EXT_M0": str(EXT_M[0]), "EXT_M1": str(EXT_M[1]),
    # AI disclosure: the agent-mistake count is the last row of the log (review round 5, B9)
    "N_MISTAKES": str(max(int(n) for n in re.findall(r"^\| *(\d+) *\|", (ROOT / "docs" / "agent_mistakes_log.md").read_text(), re.M))),
}

b64 = lambda p: base64.b64encode(p.read_bytes()).decode()


def render(src, out, fill, unused_ok=(), text=None):
    """Fill src's __PLACEHOLDERS__ (or text, if given) from fill, embed media, check nothing is left, write out.
    Deck v4 reuses this."""
    html = text if text is not None else src.read_text()
    for key, v in fill.items():
        tok = f"__{key}__"
        assert tok in html or key in unused_ok, tok
        html = html.replace(tok, v)
    if "__VIDEO__" in html:
        html = (html.replace("__VIDEO__", "data:video/mp4;base64," + b64(D / "tool_demo.mp4"))
                .replace("__POSTER__", "data:image/jpeg;base64," + b64(D / "tool_demo_poster.jpg")))
    for k in ("zane", "kaiden", "sean", "zakri"):  # photos from the class biotable, cropped to head and shoulders
        html = html.replace(f"__PH_{k.upper()}__", "data:image/jpeg;base64," + b64(D / "team" / f"{k}.jpg"))
    html = html.replace("__LOGO__", "data:image/png;base64," + b64(ROOT / "tool" / "zzks_logo.png"))
    left = re.findall(r"__[A-Z0-9_]+__", html)
    assert not left, f"unfilled placeholders: {left}"
    out.write_text(html)
    return html


if __name__ == "__main__":
    # CK_BLD_ALL (395 buildings) and LISTINGS_NEED (listings to screen) moved to the pitch script (review round 2)
    html = render(D / "deck_v3_src.html", D / "deck_v3.html", fill, unused_ok={"RES_M", "SC_CALLED", "SC_TRIG", "CK_BLD_ALL", "LISTINGS_NEED", "UNDRAWN", "HELD", "Y_PUCHONG", "Y_RAWANG", "ROI_UNIT", "ROI_ROWS", "ROI_MONEY", "ROI_CO", "SC_CAP",
                    # review round 5: v3 shows the honest policy line and the split ask instead of these
                    "G_SCREEN", "G_RULE3", "G_ALL", "PLAN_UNIT", "ML_MAX", "SC_ASK", "SC_EXT", "EXT_UNITS", "SC_CONT", "SC_LOWLOSS",
                    "SC_XLOSS", "SHOCK_BASE", "SD_BASE_LOSS", "SD_GATE", "RES_M12_UNITS", "POL_ROWS", "EXT_M0", "EXT_M1", "YES_B",
                    *[k for k in fill if k.startswith("POL_")]})
    print(f"wrote deck_v3.html ({len(html) / 1024:.0f} KB); rerun outputs present: {rerun}; ask picked: {bool(pick)}")
    print({k: v for k, v in fill.items() if k not in ("STEPS", "LADDER")})
