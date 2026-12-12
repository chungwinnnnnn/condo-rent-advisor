"""Build reports/slides/deck_v4.html: the 8-minute version of deck v3 (review round 2, 12 Dec).

deck_v4_src.html holds only the slides. The head, CSS, skyline, navigation script and the references slide are taken
from deck_v3_src.html, and every number comes from build_deck_v3.py's fill (the same analysis outputs as deck v3),
so the two decks cannot disagree. The few v4-only values (policy bars, stop-rule exits) are read here from the same files.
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

# policy comparison (notebook 14, G1): expected year-1 total of the units each policy picks (build_deck_v3's G1R)
G = {k: (f"{u:,.0f}", B.G1T[k]) for k, (u, t, a) in B.G1R.items()}
SC = B.SC
# slide 11: the low and base multiples in RM on the RM 20 m raise (multiple - 1) x raise, from the unrounded multiples
_m = {k: (B.RAISE_RM + SC[f"{k}_end_p50"]) / B.RAISE_RM for k in ("low", "base")}
assert 1 < _m["base"], _m
assert f'{_m["low"]:.2f}×' == B.fill["M_LOW"] and f'{_m["base"]:.2f}×' == B.fill["M_BASE"]
_lw = (1 - _m["low"]) * B.RAISE_RM / 1e6
rm_line = (f'On RM {B.RAISE_RM / 1e6:,.0f} m: low case {"loses" if _lw > 0 else "makes"} about RM {abs(_lw):,.1f} m; '
           f'base case makes about RM {(_m["base"] - 1) * B.RAISE_RM / 1e6:,.1f} m.')
# "our plan" case as defined in notebook 03 (12 Dec): the base case plus plan_occ_points of occupancy
_nb03 = (B.ROOT / "notebooks" / "03_money.py").read_text()
_po = int(re.search(r'"plan_occ_points": (\d+),', _nb03).group(1))
plan_def = f'+{_po} points of occupancy (untested)'
fill = dict(B.fill)
v4 = {
    "G_SCREEN_N": f'{max(G["Screen: YES"][1], 0) / 1e5:.0f}', "G_RULE3_N": f'{max(G["Rule: income ≥ 3 × lease"][1], 0) / 1e5:.0f}',
    "G_ALL_N": f'{max(G["Lease every listing"][1], 0) / 1e5:.0f}', "G_MAX": f'{max(v for _, v in G.values()) / 1e5:.0f}',
    "G_RULE3_UNITS": G["Rule: income ≥ 3 × lease"][0], "G_ALL_UNITS": G["Lease every listing"][0],
    "EXITS": f'{SC["exits_p50"]["base"]:.0f}',
    "RM_LINE": rm_line, "PLAN_DEF": plan_def,
    "REFERENCES": refs,
}
assert int(v4["EXITS"]) + int(B.fill["LIVE24"]) == SC["units"], "exits + still running must equal the units signed"
assert G["Screen: YES"][0] == B.fill["YES"]
fill.update(v4)
text = head + "\n" + (D / "deck_v4_src.html").read_text() + "\n" + tail
html = B.render(None, D / "deck_v4.html", fill, unused_ok=set(B.fill), text=text)
print(f"wrote deck_v4.html ({len(html) / 1024:.0f} KB); v4-only values: { {k: v for k, v in v4.items() if k != 'REFERENCES'} }")
