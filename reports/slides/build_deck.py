"""Build reports/slides/deck.html from deck_src.html. Every number on the slides is read from the analysis outputs:
tool/sewatepat_params.json and reports/sewatepat_owner_units.csv (notebooks/09_sewatepat.py), reports/pnl.csv
(notebooks/03_money.py). Also embeds the tool demo video and its poster frame (tool_demo_steps.json holds the step times).
Run from repo root:  python reports/slides/build_deck.py"""
import base64
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "reports" / "slides"
P = json.loads((ROOT / "tool" / "sewatepat_params.json").read_text())
U = pd.read_csv(ROOT / "reports" / "sewatepat_owner_units.csv")
PL = pd.read_csv(ROOT / "reports" / "pnl.csv").set_index("case")
new, seen = P["test"]["New building (sealed 20% of buildings)"], P["test"]["Building seen (random 20% of listings)"]
u1 = U.iloc[0]

money = lambda v: f"RM {v:,.0f}"
signed = lambda v: ("+" if v >= 0 else "−") + money(abs(v))


def card(i, u):
    pays = u.net_base > 0 and u.payback <= 48
    col = "var(--green)" if pays else "var(--amber)"
    head = u.unit.split(", ")[1]
    return f'''  <div class="card fade d{i + 1}"><div class="t" style="margin:0 0 12px">{head}</div>
   <div class="n" style="font-size:64px">{money(u["empty"])} <span style="color:var(--ink2);font-size:40px">empty</span></div>
   <div class="n" style="font-size:64px;color:{col}">{money(u["empty"] + u.prem)} <span style="color:var(--ink2);font-size:40px">furnished</span></div>
   <div class="t">pays back in <b>{u.payback:.0f} months</b><br>net, 24 months: <b>{signed(u.net_low)}</b> / <b>{signed(u.net_base)}</b> / <b>{signed(u.net_high)}</b><br><span style="font-size:24px">low / base / high case</span></div></div>'''


steps = json.loads((D / "tool_demo_steps.json").read_text())
fill = {
    "__OVER__": f"{P['over_ask_share_ck'] * 100:.0f}",
    "__WEEK__": f"{u1.week:,.0f}", "__WKS__": f"{u1.weeks_over:.1f}",
    "__SEEN__": f"{seen['err_ck']:.0f}", "__SEENRULE__": f"{seen['rule_ck']:.0f}",
    "__COVN__": f"{new['inside_ck'] * 100:.0f}", "__COVK__": f"{seen['inside_ck'] * 100:.0f}",
    "__WIDN__": f"{new['width_ck']:,.0f}", "__WIDK__": f"{seen['width_ck']:,.0f}",
    "__UNITS__": "\n".join(card(i, u) for i, u in U.iterrows()),
    "__REVLO__": f"{PL.loc['low', 'revenue'] / 1000:.0f}", "__REVHI__": f"{PL.loc['high', 'revenue'] / 1000:,.0f}",
    "__PLO__": f"{-PL.loc['low', 'profit'] / 1000:.0f}", "__PHI__": f"{PL.loc['high', 'profit'] / 1000:.0f}",
    "__PAYBACK__": f"{PL.loc['high', 'payback_month']:.0f}",
    "__STEPS__": "\n".join(f'    <li data-t="{s["t"]}"><b>{i + 1}</b>{s["label"]}</li>' for i, s in enumerate(steps)),
}
b64 = lambda p: base64.b64encode((D / p).read_bytes()).decode()
html = (D / "deck_src.html").read_text()
for k, v in fill.items():
    assert k in html, k
    html = html.replace(k, v)
html = (html.replace("__VIDEO__", "data:video/mp4;base64," + b64("tool_demo.mp4"))
        .replace("__POSTER__", "data:image/jpeg;base64," + b64("tool_demo_poster.jpg")))
assert "__" not in html.replace("__proto__", ""), "unfilled placeholder"
(D / "deck.html").write_text(html)
print(f"wrote deck.html ({len(html) / 1024:.0f} KB)")
