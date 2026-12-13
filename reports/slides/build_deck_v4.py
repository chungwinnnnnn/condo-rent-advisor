"""Build reports/slides/deck_v4.html: the 8-minute version of deck v3 (review round 2, 12 Dec).

deck_v4_src.html holds only the slides. The head, CSS, skyline, navigation script and the references slide are taken
from deck_v3_src.html, and every number comes from build_deck_v3.py's fill (the same analysis outputs as deck v3),
so the two decks cannot disagree. The few v4-only values (stop-rule exits, the split use of funds on the Ask slide) are read here
from the same files (review round 5: the Ask slide shows money called for KL and money committed on a trigger).
Run from repo root, after the tool and deck v3 build:  python reports/slides/build_deck_v4.py"""
import importlib.util
import re
from pathlib import Path

D = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("build_deck_v3", D / "build_deck_v3.py")
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)  # computes B.fill from the analysis outputs; writes nothing

v3 = (D / "deck_v3_src.html").read_text()
head = v3[:v3.index('<div class="top" id="top"></div>') + len('<div class="top" id="top"></div>')]
head = head.replace("<title>ZZKS: pitch deck</title>", "<title>ZZKS: pitch deck (8 minutes)</title>")
tail = v3[v3.index('<div class="nav">'):]
m = re.search(r'<section class="s" data-sec="" id="ai">.*?</section>', v3, re.S)
assert m, "references slide not found in deck_v3_src.html"
refs = m.group(0)
# deck v4 no longer shows the visitors figure, so it does not cite SAYS (deck v3 slide 9 still does)
assert "; SAYS (visitors)" in refs
refs = refs.replace("; SAYS (visitors)", "")
for _k in re.findall(r"__([A-Z0-9_]+)__", refs):  # values inside the references slide (agent-mistake count)
    refs = refs.replace(f"__{_k}__", B.fill[_k])

SC = B.SC
# "our plan" case as defined in notebook 03 (12 Dec): the base case plus plan_occ_points of occupancy
_nb03 = (B.ROOT / "notebooks" / "03_money.py").read_text()
_po = int(re.search(r'"plan_occ_points": (\d+),', _nb03).group(1))
plan_def = f'+{_po} points of occupancy (untested)'

# slide 12: the RM 20 m by purpose (13 Dec, team: not by stage). Furniture is shown on its own; deposits, staff, setup,
# marketing and the cash buffer are one line net of guest income, so every slice is positive and the slices add up to the raise.
RS, UF = SC["raise"], B.UF
run_net = sum(v for k, v in UF.items() if k != "furniture")
SL = [("#2563eb", f"Furniture (RM {B.furn_unit:,.0f} a unit, low-case sizing)", UF["furniture"]),
      ("#0891b2", "Deposits, staff, marketing and cash buffer, net of guest income", run_net),
      ("#be123c", "Risk reserves", RS["contingency"] + RS["reserve"]),  # 13 Dec (team): stress contingency + regulation reserve, one line
      ("#64748b", "Direct booking, pricing, data", RS["capability"]),
      ("#94a3b8", "Johor Bahru option (unallocated)", RS["unallocated"])]
assert run_net > 0 and abs(sum(v for _, _, v in SL) - B.RAISE_RM) < 1, SL
# printed lines are rounded to RM 0.1 m; furniture is printed as the raise less the other printed lines, so the printed
# lines add up to RM 20 m (the slide says lines are rounded)
_r1 = lambda v: float(f"{v / 1e6:.1f}")
SHOW = {lab: _r1(v) for _, lab, v in SL}
SHOW[SL[0][1]] = round(B.RAISE_RM / 1e6 - sum(SHOW[l] for _, l, _ in SL[1:]), 1)
assert abs(SHOW[SL[0][1]] - UF["furniture"] / 1e6) < 0.1, SHOW
_m1 = lambda lab: f"RM {SHOW[lab]:,.1f} m"
arcs, leg, at = [], [], 0.0
for col, lab, v in SL:
    pct = v / B.RAISE_RM * 100
    arcs.append(f'<circle r="15.915" cx="21" cy="21" pathLength="100" stroke="{col}" style="--p:{max(pct - .6, .3):.2f};'
                f'stroke-dashoffset:{-at:.2f}"><title>{lab}: RM {v:,.0f} ({pct:.0f}%)</title></circle>')
    leg.append(f'<li><i style="background:{col}"></i><span>{lab}</span><b>{_m1(lab)}</b></li>')
    at += pct
funds_v4 = (f'<div class="pie-wrap"><svg class="pie" viewBox="0 0 42 42" role="img" aria-label="Use of the RM {B.RAISE_RM / 1e6:,.0f} m raise">'
            + "".join(arcs) + f'<text x="21" y="20.2" text-anchor="middle" class="pie-n">RM {B.RAISE_RM / 1e6:,.0f} m</text>'
            f'<text x="21" y="25" text-anchor="middle" class="pie-l">committed</text></svg>'
            f'<ul class="pie-leg">{"".join(leg)}</ul></div>')
fill = dict(B.fill)
v4 = {
    "EXITS": f'{SC["exits_p50"]["base"]:.0f}',
    "PLAN_DEF": plan_def, "FUNDS_V4": funds_v4,
    "REFERENCES": refs,
}
assert int(v4["EXITS"]) + int(B.fill["LIVE24"]) == SC["units"], "exits + still running must equal the units signed"
fill.update(v4)
text = head + "\n" + (D / "deck_v4_src.html").read_text() + "\n" + tail
html = B.render(None, D / "deck_v4.html", fill, unused_ok=set(B.fill), text=text)
print(f"wrote deck_v4.html ({len(html) / 1024:.0f} KB); v4-only values: { {k: v for k, v in v4.items() if k not in ('REFERENCES', 'FUNDS_V4')} }")
