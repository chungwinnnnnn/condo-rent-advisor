# Checkpoint 4 brief: money case and deck story (9 Dec 2026)

**Question for the agents:** decide the money case (pilot size, stop rule, low/high assumptions, overheads, seed size, the ask) and the 8-minute deck story (slide order, demo, what each slide proves).

## Facts so far

Read reports/arbitrage_analysis.md, tool/arbitrage.html, the screenshots in reports/figures/arbitrage_tool_*.png, and docs/decisions.md.

### Deal screen (13,592 listings)

| Case | YES | Close call | NO |
|---|---|---|---|
| Base: average host | 2.1 | 39.7 | 58.3 |

Figures are per 100 listings.

- **YES units:** 279, in 110 buildings.
  - Median base profit RM 159 a month (10th–90th percentile: RM 9 to RM 1,196).
  - Furnishing repaid in about 26 months.
  - Median chance of payback within 12 months: 34%.
  - Median loss if wrong: about RM 13,000.
- **Typical unit:** about −RM 1,200 a month. Break-even needs a unit that earns more than about 75% of local Airbnbs.

**YES per 100 under other assumptions:**

| Case | YES per 100 |
|---|---|
| Top-quarter host | 23.5 |
| Lease 15% below asking | 3.0 |
| Lease 15% above asking | 1.1 |
| Slow start (60% for 3 months) | 2.0 |
| Must also profit at the 25th percentile | 0.1 |

### Our areas
- Cheras KL: 4 YES in 1,011 listings.
- Cheras Selangor: 0 YES.
- Kajang: 0 YES.

### Risk
- Listings matched by the same-council rule (mostly PJ suburbs) get 15 YES per 100, vs 2 per 100 for exact-name matches.

### Open rule question
- Today a unit with a negative base profit can still be a close call. Example: Cheras KL 3-bedroom at RM 1,500, base profit −RM 1,026, chance 16% vs 26% needed.
- Proposal: a negative base profit is always NO.
- If adopted, we rerun notebook 14 and the tool test.

## Brief requirements
- **Proposal:** at most 5 pages, plus an 8-minute pitch.
- **Grading:** business case 25%, analysis 25%, judgement 20%.
- **Money:** low and high cases, with the assumptions stated.
- **The pitch:** classmates act as PE/VC partners, each with RM 1M of play money to split across groups.

## Constraints
- **Deadlines:** upload by Sun 13 Dec, 11:59 pm; pitch Mon 14 Dec.
- **Framing (Sean, 9 Dec):** selective arbitrage. The tool's job is saying NO and setting the maximum lease. The ask is a small pilot (about 5 units) with a stop rule.
- **Reproducibility:** every number must come from code. The money notebook reads `reports/arbitrage_screen.csv` (built by notebook 14).
- **The existing deck** (`reports/slides/deck_src.html`, `build_deck.py`, `outline.md`, `tool_demo.mp4`) is for the old SewaTepat idea and will be rebuilt.
