# Full project review, 10 Dec 2026 (data processing, analysis, money, tool, slides)

Method: read the code from cleaning to deck. Notebook 14 (with the F1–F6 fixes) and notebook 03 were rerun in a scratch
copy of the repo (seed 42), so the committed outputs are unchanged. Nothing below has been applied yet.

## A. Findings that change the story

| # | Finding | Evidence | Recommendation |
|---|---|---|---|
| A1 | **Committed numbers are stale.** The F1–F6 fixes were never run. After the rerun: **215 YES (1.6 in 100) in 74 buildings**, not 279 in 110. A YES unit makes a median **RM 106** a month (was 159), and the furniture is repaid in **29 months** (was 26). Money (RM 140k ask): the gate passes **29% / 29% / 61%** (low / base / high). Median value at month 7: **−RM 98.5k / −RM 37.4k / +RM 18.1k**. Maximum loss: **RM 115k**. The later round is now **RM 180k** (full plan RM 320k) | Rerun logs; notebook 14 section F, notebook 03 | Commit the rerun. Then rebuild the tool, deck, outline, qa_prep, checks_for_group and README from it |
| A2 | **The YES list is mostly "cheapest flats in Petaling Jaya".** 176 of 215 YES units use PJ's Airbnb figures; 118 of them through the borrowed same-council rule. YES leases are a median **62%** of their market's median rent for the same bedrooms (median RM 796). The screen assumes a RM 700 low-cost flat earns the area's median Airbnb income. If income rises even weakly with rent (income ∝ rent^0.25), YES falls to **44**. At ^0.5 it falls to **15** | Scratch calculation on the rerun screen CSV | State this as the main limit and add it as a sensitivity in notebook 14. Fill in the top-20 hand-check sheet (still empty) before the pitch: real Airbnb listings, nightly rates and short-stay bans in those buildings. Prefer YES units that are also cheap **against their own building** (Stage B / N3 edge), not just cheap for the area |
| A3 | **No unit makes money at the market's 25th percentile** ("low-case gate": 0.0 per 100). Every YES needs at least median Airbnb performance | Notebook 14 D5 | Say it plainly. It is the reason the pilot and its gate exist |
| A4 | **Slide 6 still uses the "1.5 × lease" comparison** (3,477 losing units). Mistakes log #36 and outline v2 removed it: no published guide uses 1.5×. Rerun: the published 3× rule picks 361 units, and 40% of them lose money at our costs; **196 of our 215 YES also pass 3×** | Notebook 14 D4 (F5) | Replace with: "our screen agrees with the strict 3× guide, then adds the most rent to pay, and drops 144 units the 3× rule would still take" |
| A5 | **The new sizing curve contradicts the gated pilot.** Base case at 5–20 units: 1.26–1.77× money back, positive. The gated 5-unit plan: base median −RM 38k. The curve takes the best-ranked units first, and those are exactly the cheap PJ flats in A2. Shrinking estimates toward the YES median (n/(n+3)) only partly corrects for ranking by an estimate that is too high (winner's curse) | Notebook 03, sizing section | Do not pitch the curve until the hand check clears the top units. If it is used, show it beside A2's sensitivity |

## B. Modelling issues (moderate)

| # | Finding | Recommendation |
|---|---|---|
| B1 | **Furnished listings pay for furniture twice.** The lease is the furnished asking rent (median RM 1,911 vs RM 1,062 empty), and the screen still adds RM 15k of furnishing. This affects 41% of listings. It is conservative: it pushes them toward NO | Use the empty-equivalent lease (within-building premium, notebook 09 N2) or a top-up furnishing cost for furnished listings. At minimum, state it |
| B2 | Top-quarter case: p75 demand is used as the centre, and the full market spread is still drawn around it, so the upper tails are inflated (high case p90 RM 1.09M) | Quote medians only (already the rule) |
| B3 | Ranking uses market-level income, so every unit of the same size in a market has the same income; ranking is effectively by lowest rent (see A2) | As A2 |

## C. Consistency and housekeeping

| # | Finding | Recommendation |
|---|---|---|
| C1 | **The proposal (due Sun 13 Dec)** is still the 2 Dec landlord draft (`reports/proposal/draft_proposal.md`). CLAUDE.md also still describes the landlord project | Decide who writes the arbitrage proposal, and update CLAUDE.md's "What this project is" |
| C2 | **Two decks:** the committed 9-slide deck, and the teammate's 13-slide outline v2 (not approved, adds market size, competitors and team) | Pick one before rebuilding with the A1 numbers |
| C3 | YES buildings counted two ways: 77 by name vs 74 by building key. Cheras + Kajang: 2,114 (deck) vs 2,156 (notebook 15, includes Bandar Mahkota Cheras). `prelim_findings.md` still says 13,626 clean listings (13,592 now) | Use the building key everywhere; state which areas count as Cheras + Kajang; rerun notebook 01 or mark the report as superseded |

## D. Checked and sound

- Cleaning (`src/condo_rent/clean.py`): text-to-number parsing, value ranges, building-name merging, one area per building, and duplicate removal before any split. The brief's medians (RM 1,800 / 1,000) are reproduced. The type and place-name filters are correct (58 "Others" dropped, 20 place-name listings).
- Rent model: ladder, sealed test, repeated cross-validation and tuning (no switch). Stage B passes its gate. Stage C honestly falls back to the rule.
- Screen: hand check exact (RM −1,059); 4,000 vs 10,000 draws flip 0.00% of verdicts; the verdict rules match the documented design.
- Tool (simplified 10 Dec): same draws and verdict as the screen (200/200 on the 9 Dec outputs). The no-market-page cap and the place-name cap both work. Offline, no console errors. High-rise homes only (landed: 3 rows of 19,991, so out of scope).
