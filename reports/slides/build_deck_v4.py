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

# slide 12 (review round 5, B8): the RM 20 m split into money called for KL and money committed on a trigger. KL money is
# shown as furniture plus the rest net of guest income, so every slice is positive and the slices add up to the raise.
RS, F = SC["raise"], SC["funds"]
kl_other = RS["called_for_kl"] - F["furniture"]
SL = [("grp", "Called for KL", RS["called_for_kl"]),
      ("#2563eb", f"Furniture (RM {F['furniture'] / F['units_by_peak']:,.0f} a unit, low-case sizing)", F["furniture"]),
      ("#0891b2", "Other KL costs, net of guest income", kl_other),
      ("grp", "Committed on a trigger", RS["committed_on_trigger"]),
      ("#334155", "Stress-test contingency", RS["contingency"]),
      ("#be123c", f"Regulation reserve (ban at month {SC['shock']['late']['month']})", RS["reserve"]),
      ("#64748b", "Direct booking, pricing, data", RS["capability"]),
      ("#0f766e", B.EXT_LAB, RS["extension"]),  # review round 6 (B1): signs months 19-24, as modelled
      ("#94a3b8", "Unallocated: Johor Bahru option", RS["unallocated"])]
_sl = [x for x in SL if x[0] != "grp"]
assert kl_other > 0 and abs(sum(v for _, _, v in _sl) - B.RAISE_RM) < 1, _sl
_m1 = lambda v: f"RM {v / 1e6:,.1f} m"
# printed lines are rounded to RM 0.1 m; the KL remainder line is printed as the KL total less the printed furniture
# line, so the printed lines add up to their group (largest-remainder rounding; the slide says lines are rounded)
_r1 = lambda v: float(f"{v / 1e6:.1f}")
SHOW = {lab: _r1(v) for _, lab, v in SL}
# furniture is the line printed as the KL total less the printed remainder, so it matches the report's RM 7.4 m line
SHOW[SL[1][1]] = round(_r1(RS["called_for_kl"]) - _r1(kl_other), 1)
assert abs(SHOW[SL[1][1]] - F["furniture"] / 1e6) < 0.1
assert abs(sum(SHOW[l] for _, l, _ in SL[1:3]) - SHOW[SL[0][1]]) < 1e-9 and abs(sum(SHOW[l] for _, l, _ in SL[4:]) - SHOW[SL[3][1]]) < 1e-9 \
    and abs(SHOW[SL[0][1]] + SHOW[SL[3][1]] - B.RAISE_RM / 1e6) < 1e-9, SHOW
_m1 = lambda lab: f"RM {SHOW[lab]:,.1f} m"
arcs, leg, at = [], [], 0.0
for col, lab, v in SL:
    if col == "grp":
        leg.append(f'<li class="grp"><span>{lab}</span><b>{_m1(lab)}</b></li>')
        continue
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
    # Questions slide: QR to the Deal Desk artifact (reports/slides/make_tool_qr.py writes the svg)
    "TOOL_QR": re.sub(r"^<\?xml[^>]*>\s*", "", (D / "tool_qr.svg").read_text()),
}
assert int(v4["EXITS"]) + int(B.fill["LIVE24"]) == SC["units"], "exits + still running must equal the units signed"
fill.update(v4)
text = head + "\n" + (D / "deck_v4_src.html").read_text() + "\n" + tail
html = B.render(None, D / "deck_v4.html", fill, unused_ok=set(B.fill), text=text)
print(f"wrote deck_v4.html ({len(html) / 1024:.0f} KB); v4-only values: { {k: v for k, v in v4.items() if k not in ('REFERENCES', 'FUNDS_V4', 'TOOL_QR')} }")
