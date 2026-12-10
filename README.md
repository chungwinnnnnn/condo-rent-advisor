# Condo Rent Advisor

**ASB · Data, Models and Decisions · Final Project 3: "What rent can I ask for my condo?"**

**Current pitch (since 9 Dec): ZZKS, a selective Airbnb rental arbitrage company.** ZZKS leases condos long-term,
furnishes them and lets them on Airbnb. The one decision per listing: *lease this unit at RM X: YES, close call or NO,
and what is the most rent we would pay?* The deal screen combines a lease-rent model (~20,000 mudah.my listings),
Airbnb income by market (AirROI) and cited costs. It says NO to about 98 in 100 listings. The ask is RM 140,000 for a
2-unit pilot with a gate at month 7. Plan and history: `docs/ideation/arbitrage/plan.md`, `docs/decisions.md`.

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
  proposal/     # proposal drafts and final PDF
  slides/       # pitch deck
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
python notebooks/03_money.py               # money case: 2-tranche pilot, low/base/high
python tool/build_arbitrage.py             # writes tool/arbitrage.html (open in any browser, works offline)
python reports/slides/build_deck.py        # fills the deck from the outputs above
node tests/test_arbitrage_tool.cjs         # tool vs deal screen: 200 listings, same verdicts
```
Notebooks 01-09 build the cleaned data and the lease-rent model that the steps above reuse.
Rerun them only if `src/condo_rent/clean.py` or the rent model changes.

Start here: `reports/slides/outline.md` (pitch flow and Q&A routing), `tool/arbitrage.html`, `docs/qa_prep.md`.

## Hosted pages (private to Sean until shared)
- Report (Google Doc, **still the Rent & Furnish Check version of 2 Dec**): https://docs.google.com/document/d/1WYqIVqp2bQChcjwnPe7elBQLtbuCMiGaAX-AXsL6WKg/edit
- Old deck and owner tool (retired framing): https://claude.ai/artifact/XsYKXvmqVQvgSCTXuTCqgT · https://claude.ai/artifact/FL6KwjBXtj6emcLqsGFrKo

## Team
| Member | Role |
|---|---|
| TBD | |
