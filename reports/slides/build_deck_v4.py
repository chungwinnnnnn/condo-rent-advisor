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

# policy comparison (notebook 14, G1): units picked and typical first year a unit
g1 = B.ana_txt.split("### G1")[1].split("### G2")[0]
G = {k: (u, v.lstrip("-")) for k, u, v in re.findall(
    r"^\| (Screen: YES|Rule: income ≥ 3 × lease|Lease every listing) \| ([\d,]+) \| \d+% \| (-[\d,]+) \|", g1, re.M)}
assert len(G) == 3 and G["Screen: YES"][1] == B.fill["G_SCREEN"], G
SC = B.SC
# slide 11: the low and base multiples in RM on the RM 20 m raise (multiple - 1) x raise, from the unrounded multiples
_m = {k: (B.RAISE_RM + SC[f"{k}_end_p50"]) / B.RAISE_RM for k in ("low", "base")}
assert _m["low"] < 1 < _m["base"], _m
assert f'{_m["low"]:.2f}×' == B.fill["M_LOW"] and f'{_m["base"]:.2f}×' == B.fill["M_BASE"]
rm_line = (f'On RM {B.RAISE_RM / 1e6:,.0f} m: low case loses about RM {(1 - _m["low"]) * B.RAISE_RM / 1e6:,.1f} m; '
           f'base case makes about RM {(_m["base"] - 1) * B.RAISE_RM / 1e6:,.1f} m.')
# "our plan" case as defined in notebook 03: lease at plan_lease of asking, furnishing at the low end of notebook 14's range
_nb03 = (B.ROOT / "notebooks" / "03_money.py").read_text()
_pl = float(re.search(r'"plan_lease": ([\d.]+),', _nb03).group(1))
assert 'furn = ASSUME["plan_cleaning"], C["utilities"][1], C["internet"][1], C["furnishing"][0]' in _nb03, "plan furnishing changed in notebook 03"
plan_def = f'lease {(1 - _pl) * 100:.0f}% below asking, RM {B.A["cost"]["furnishing"][0]:,} furniture'
fill = dict(B.fill)
v4 = {
    "G_SCREEN_N": f'{B.num(G["Screen: YES"][1]):.0f}', "G_RULE3_N": f'{B.num(G["Rule: income ≥ 3 × lease"][1]):.0f}',
    "G_ALL_N": f'{B.num(G["Lease every listing"][1]):.0f}',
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
