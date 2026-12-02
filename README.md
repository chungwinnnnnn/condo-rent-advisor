# Condo Rent Advisor

**ASB · Data, Models and Decisions · Final Project 3: "What rent can I ask for my condo?"**

A landlord owns three condo units in Cheras and Kajang. Agents quote different rents for the same unit.
This project estimates a fair asking rent (with a range) from ~20,000 mudah.my rental listings, tests it
against a simple rule the owner can use today, and answers whether furnishing a unit pays for itself.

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

## Draft v1 for the team (2 Dec 2026)
- Report (Google Doc): https://docs.google.com/document/d/1WYqIVqp2bQChcjwnPe7elBQLtbuCMiGaAX-AXsL6WKg/edit
- Pitch deck (HTML, hosted): https://claude.ai/artifact/XsYKXvmqVQvgSCTXuTCqgT · source `reports/slides/deck_src.html`, built file `reports/slides/deck.html`
- Owner tool (hosted): https://claude.ai/artifact/FL6KwjBXtj6emcLqsGFrKo
Hosted pages are private to Sean until shared from their page.

## Run everything
```bash
python notebooks/02_models.py          # simple -> complex models, furnishing premium, tool parameters
python notebooks/03_money.py           # owner's 3 units (low/base/high), break-even KPI, business case
python notebooks/04_seeded_error_test.py
python tool/build_tool.py              # writes tool/owner_tool.html (open in any browser)
```
Start with `reports/proposal/draft_proposal.md` and the owner tool: online at https://claude.ai/artifact/FL6KwjBXtj6emcLqsGFrKo (private until shared from that page), or open `tool/owner_tool.html` locally. It is self-contained: no map tiles or scripts from other sites.

## Team
| Member | Role |
|---|---|
| TBD | |
