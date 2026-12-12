# Condo Rent Advisor

**ASB · Data, Models and Decisions · Final Project 3: "What rent can I ask for my condo?"**

**Current pitch (since 9 Dec): ZZKS, a selective Airbnb rental arbitrage company.** ZZKS leases condos long-term,
furnishes them and lets them on Airbnb. The one decision per listing: *lease this unit at RM X: YES, close call or NO,
and what is the most rent we would pay?* The deal screen combines a lease-rent model (~20,000 mudah.my listings),
Airbnb income by market (AirROI) and cited costs. It says NO to 99.5 in 100 condo listings (37 YES of 13,534). The ask
is RM 20 million to lease and run 430 units, drawn in stages as units are signed (deck v3). Plan and history: `docs/ideation/arbitrage/plan.md`, `docs/decisions.md`.

Earlier framings (Rent & Furnish Check for a Cheras/Kajang landlord; SewaTepat) are kept in the repo for the record.

## Deadlines
| Date | Deliverable |
|---|---|
| Sat 5 Dec 2026 | Group + project sent to Academic Manager |
| Sun 13 Dec 2026, 11:59 pm | Proposal PDF (≤5 pages + appendix) and slides uploaded |
| Mon 14 Dec 2026 | 8-min pitch + 4-min Q&A |

## Repository layout
```
data/
  raw/          # downloaded Kaggle CSV (not committed)
  processed/    # cleaned data (not committed, rebuilt by code)
notebooks/      # numbered exploration and analysis notebooks (01_, 02_, ...)
src/condo_rent/ # reusable code: cleaning, features, baselines, models, evaluation
reports/
  figures/      # charts used in the proposal and slides
  slides/       # pitch deck v3 (deck_v3_src.html + build_deck_v3.py -> deck_v3.html), its 8-minute version v4 (deck_v4_src.html + build_deck_v4.py -> deck_v4.html) and pitch scripts
  archive/      # superseded proposal drafts, PDFs and the old deck (see reports/archive/README.md)
docs/
  assignment_brief.pdf   # the course brief
  decisions.md           # analysis decisions and why
  agent_mistakes_log.md  # AI-agent mistakes we caught (graded, goes in appendix)
  prompts_log.md         # main prompts (goes in appendix)
CLAUDE.md       # context and rules for Claude Code sessions
```

## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
Then download the data as described in [data/README.md](data/README.md).

## Run the arbitrage pipeline (after the data steps in data/README.md)
```bash
python notebooks/10_secondary_data.py      # AirROI markets, CPI, area-to-market map (needs data/external/)
python notebooks/11_rent_tuning.py         # Stage A: lease-rent tuning (slow; run in the background)
python notebooks/12_price_edge_classifier.py  # Stage B: where to hunt
python notebooks/13_airbnb_demand.py       # Stage C: Airbnb income by market
python notebooks/14_arbitrage_screen.py    # Stages D-E: deal screen, writes tool/arbitrage_params.json
python notebooks/03_money.py               # money case: pilot, sizing curve, 430-unit scale run (low/base/plan/high, payback)
python notebooks/16_shared_draw_check.py   # scale run with one income draw for every unit (risk disclosure)
python tool/build_arbitrage.py             # writes tool/arbitrage.html (open in any browser, works offline)
python reports/slides/build_deck_v3.py     # fills deck v3 from the outputs above (needs node; reads the built tool)
python reports/slides/build_deck_v4.py     # the 8-minute deck; same numbers as deck v3
node tests/test_arbitrage_tool.cjs         # tool vs deal screen: 200 listings, same verdicts
```
Notebooks 01-09 build the cleaned data and the lease-rent model that the steps above reuse.
Rerun them only if `src/condo_rent/clean.py` or the rent model changes.

Start here: `reports/slides/outline_v4.md` (8-minute pitch script), `reports/slides/outline_v3_draft.md` (full deck, Q&A lines), `tool/arbitrage.html`, `docs/qa_prep.md`.

## Hosted pages (private to Sean until shared)
- Report (Google Doc, **still the Rent & Furnish Check version of 2 Dec**): https://docs.google.com/document/d/1WYqIVqp2bQChcjwnPe7elBQLtbuCMiGaAX-AXsL6WKg/edit
- Old deck and owner tool (retired framing): https://claude.ai/artifact/XsYKXvmqVQvgSCTXuTCqgT · https://claude.ai/artifact/FL6KwjBXtj6emcLqsGFrKo

## Team
| Member | Role |
|---|---|
| TBD | |
