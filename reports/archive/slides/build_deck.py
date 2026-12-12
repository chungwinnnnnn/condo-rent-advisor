"""Build reports/slides/deck.html from deck_src.html. Every number on the slides is read from analysis outputs:
- tool/arbitrage_params.json and reports/arbitrage_analysis.md (notebooks/14_arbitrage_screen.py): deal screen
- tool/sewatepat_params.json (notebooks/09_sewatepat.py): lease-rent sealed test
- reports/price_edge.md (notebooks/12), reports/airbnb_demand.md (notebooks/13): the other two tests
- reports/money_summary.json + reports/figures/pilot_cumulative_cash.png (notebooks/03_money.py): money
- reports/prelim_findings.md (notebooks/01), reports/secondary_data.md: data counts
Also embeds the tool demo (record_demo.cjs writes tool_demo.mp4, its poster and tool_demo_steps.json).
Run from repo root:  python reports/slides/build_deck.py"""
import base64
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "reports" / "slides"
R = ROOT / "reports"
A = json.loads((ROOT / "tool" / "arbitrage_params.json").read_text())
S = json.loads((ROOT / "tool" / "sewatepat_params.json").read_text())
M = json.loads((R / "money_summary.json").read_text())


def grab(file, pattern):
    """First regex group in a report; fails loudly if the report changed shape."""
    m = re.search(pattern, (R / file).read_text())
    assert m, f"{pattern!r} not found in {file}"
    return m.group(1)


num = lambda s: float(s.replace(",", ""))
c = lambda v: f"{v:,.0f}"
k = lambda v: ("+" if v >= 0 else "−") + f"RM {abs(v) / 1000:,.0f}k"
pct = lambda v: f"{v * 100:.0f}"

ana = "arbitrage_analysis.md"
cnt = A["counts"]
ck = [cnt[g] for g in ("Cheras (KL)", "Cheras (Selangor)", "Kajang")]
ck_n, ck_yes = sum(g["n"] for g in ck), sum(g["YES"] for g in ck)
new = S["test"]["New building (sealed 20% of buildings)"]
raw = num(grab("prelim_findings.md", r"([\d,]+) listings → "))
steps = json.loads((D / "tool_demo_steps.json").read_text())

fill = {
    # hook: notebook 14's hand check (D4) and the Cheras break-even percentile (E1)
    "HC_LOSS": c(-num(grab(ana, r"Formula here: RM (-[\d,]+) a month"))),
    "HC_BE": grab(ana, r"Break-even gross RM ([\d,]+)"),
    "HC_LEASE": grab(ana, r"lease RM ([\d,]+), median gross"),
    "HC_GROSS": grab(ana, r"median gross RM ([\d,]*\d)"),
    "CK_PCT": grab(ana, r"\| Cheras \(KL\) \|[^\n]*\| (\d+)% \|"),
    # data
    "RAW": f"{raw:.0f}", "RAW_S": c(raw),
    "N": str(cnt["All listings"]["n"]), "N_S": c(cnt["All listings"]["n"]),
    "CK_N": str(ck_n), "CK_N_S": c(ck_n),
    "MED_F": grab("prelim_findings.md", r"RM ([\d,]+) fully furnished"),
    "MED_E": grab("prelim_findings.md", r"RM ([\d,]+) not furnished"),
    "MARKETS": grab("airbnb_demand.md", r"Data: (\d+) AirROI markets"),
    "CPI": grab(ana, r"Rents paid \(CPI 04110\) since March 2023: \+([\d.]+)%"),
    # tests vs simple rules
    "A_M": c(new["err_ck"]), "A_R": c(new["rule_ck"]),
    "B_M": f'{num(grab("price_edge.md", r"AUC ([\d.]+) vs area base rate")):.2f}',
    "B_R": f'{num(grab("price_edge.md", r"vs area base rate ([\d.]+)")):.2f}',
    "B_CM": grab("price_edge.md", r"Cost per 100: RM ([\d,]+) vs"),
    "B_CR": grab("price_edge.md", r"better simple policy RM ([\d,]+) \(passes"),
    "C_M": grab("airbnb_demand.md", r"best model RM (\d+)"),
    "C_R": grab("airbnb_demand.md", r"leave-one-out MAE RM (\d+)"),
    # deal screen
    "YES": c(cnt["All listings"]["YES"]), "BLD": c(A["yes_units"]["buildings"]),
    "YES_PM": f'{cnt["All listings"]["YES"] / cnt["All listings"]["n"] * 1000:.0f}',
    "YP": c(A["yes_units"]["profit"]),
    "PB": grab(ana, r"Months to repay furnishing \(RM [\d,]+\) at base: median (\d+)"),
    "CK_YES": str(ck_yes),
    "TOP_PCT": f'{num(grab(ana, r"Top-quarter host \(p75 demand\) \| ([\d.]+)")):.0f}',
    "R3_REJ": c(A["rule_3x"]["rejected"]), "R3_LOSS": pct(A["rule_3x"]["loss_share"]),
    # money
    "ASK": f'{M["ask_rm"] / 1000:.0f}', "LATER": f'{M["later_round_rm"] / 1000:.0f}',
    "T1_LOW": k(M["t1_low_p50"]), "T1_BASE": k(M["t1_base_p50"]), "T1_HIGH": k(M["t1_high_p50"]),
    "G_LOW": pct(M["t1_low_gate"]), "G_BASE": pct(M["t1_base_gate"]), "G_HIGH": pct(M["t1_high_gate"]),
    "MAXLOSS": f'{M["max_loss_t1_rm"] / 1000:.0f}',
    "HIGH24": f'{M["high_end_p50"] / 1000:,.0f}', "BASE24": k(M["base_end_p50"]),
    "STEPS": "\n".join(f'    <li data-t="{s["t"]}"><b>{i + 1}</b>{s["label"]}</li>' for i, s in enumerate(steps)),
}
# the hook slide tells the hand-check unit; fail if notebook 14 changed it
assert fill["HC_LEASE"] == "1,341", fill["HC_LEASE"]

b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
html = (D / "deck_src.html").read_text()
for key, v in fill.items():
    tok = f"__{key}__"
    assert tok in html, tok
    html = html.replace(tok, v)
html = (html.replace("__VIDEO__", "data:video/mp4;base64," + b64(D / "tool_demo.mp4"))
        .replace("__POSTER__", "data:image/jpeg;base64," + b64(D / "tool_demo_poster.jpg"))
        .replace("__CHART__", "data:image/png;base64," + b64(R / "figures" / "pilot_cumulative_cash.png")))
left = re.findall(r"__[A-Z0-9_]+__", html)
assert not left, f"unfilled placeholders: {left}"
assert "googleapis" not in html, "deck must work offline"
(D / "deck.html").write_text(html)
print(f"wrote deck.html ({len(html) / 1024:.0f} KB)")
print({k_: v for k_, v in fill.items() if k_ != "STEPS"})
