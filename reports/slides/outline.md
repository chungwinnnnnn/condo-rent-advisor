# Pitch flow: 8 minutes + Q&A (selective Airbnb arbitrage)

**Story in one line:** *"Most condos lose money on Airbnb once you pay the lease. We built a screen that says NO to 997 in 1,000 listings and sets the most rent we would pay. RM 140,000 tests, on 2 units for 7 months, whether we can run like a top-quarter host. A gate decides if we raise more."*

Speakers: **A** opens and asks · **B** data and tests · **C** the tool and the deal screen · **D** money and risks.
Every member must be able to explain slides 4, 6 and 7 in Q&A. All numbers come from `python reports/slides/build_deck.py` (it reads the analysis outputs; nothing is typed by hand). The demo video is recorded by `node reports/slides/record_demo.cjs`.

| # | Time | Speaker | Slide | What to say (key lines, in your own words) |
|---|---|---|---|---|
| 1 | 0:00–0:40 | A | **A typical Cheras Airbnb loses RM 1,059 a month** | 900 sq ft, lease RM 1,341. Median Airbnb in Cheras earns RM 1,830 gross. After the 15.5% host fee, cleaning per stay, bills and furniture it needs RM 3,518. The typical Cheras listing would have to out-earn 70 in 100 local Airbnbs just to break even. |
| 2 | 0:40–1:20 | A | **Our company and its one decision** | We lease, furnish and let on Airbnb. One decision per listing: lease it at RM X, YES / close call / NO, and the most rent we would pay. Our edge is the units we refuse. |
| 3 | 1:20–2:00 | B | **Data** | 19,991 mudah.my listings → 13,534 clean high-rise listings; 2,104 in Cheras + Kajang. Re-posts removed before any test; the brief's medians reproduced (RM 1,800 / 1,000). Airbnb income from 27 AirROI markets; rents raised 6.2% to 2026 with the DOSM index. |
| 4 | 2:00–3:00 | B | **Tests against simple rules** | Lease rent: sealed test on buildings the model never saw, RM 223 a month miss vs RM 283 for the building rule. Where to hunt: ranking score 0.69 vs 0.49, cheaper viewings. Airbnb income by area: our model was no better than the average of other markets (RM 343 vs 346), so we use the average. The verdict itself cannot be tested on old data: the pilot is that test. |
| 5 | 3:00–4:00 | C | **Live demo** | Type Cheras, 3 bedrooms, RM 1,500 → NO, offer up to RM 452. Show the monthly waterfall. Switch to top-quarter host → YES: that is the claim we must prove. Deal list: the few buildings worth a viewing. |
| 6 | 4:00–4:50 | C | **Deal screen** | 37 YES in 25 buildings (3 in 1,000). Cheras + Kajang: 1 of 2,104. A YES unit earns a median RM 155 a month and repays its furniture in 26 months. 20 in 100 pass if we run like a top-quarter host. The strictest published rule (income ≥ 3 × lease) takes 165 units we refuse; 77% of its picks lose money every month at an average host. Our hand check removed Petaling Jaya flats (the council does not license them) and rooms listed as whole units. |
| 7 | 4:50–6:00 | D | **The money** | RM 140k runs 2 units plus 7 months of costs. Median value at month 7: low −RM 97k, base −RM 36k, high +RM 21k. Gate passes 29% / 30% / 62%. The chart is the full 5-unit plan if the gate passes. |
| 8 | 6:00–6:50 | D | **Risks and the stop rule** | Gate at months 4–6 on season-adjusted revenue; else wind down at month 7. A unit below break-even 3 months running after month 3 leaves its lease. Worst 1 in 100: RM 119k lost. Limits: asking ≠ agreed rents, 2023 listings, area averages, Selangor 180-night cap under study, building bans, council rules (Petaling Jaya licenses only serviced apartments). |
| 9 | 6:50–7:50 | A | **The ask** | RM 140,000 now; RM 140,000 more only if the gate passes. You buy a capped answer to one question: can we run like a top-quarter host? We will own per-building nightly rates, occupancy, cleaning costs and agreed leases. The base case most likely loses money; we say so now. |

## Q&A routing
| Question type | Who answers | Source |
|---|---|---|
| The ask, gate, maximum loss, cases | D | reports/money_summary.txt, notebooks/03_money.py |
| Data, lease-rent model, sealed test | B | reports/sealed_test.md, reports/rent_tuning.md, reports/sewatepat_analysis.md |
| Price-edge ranking, Airbnb demand | B | reports/price_edge.md, reports/airbnb_demand.md |
| Verdict rule, cutoff, deal screen, tool | C | reports/arbitrage_analysis.md, notebooks/14_arbitrage_screen.py, tool/arbitrage.html |
| Why arbitrage, why this pilot size | A | docs/ideation/arbitrage/checkpoint_4.md, docs/decisions.md |

## Likely hard questions
- **"Your base case loses money. Why invest?"** The base case is an average host. The business only works if we run like a top-quarter host (high case: gate passes 62%, +RM 21k at month 7). The RM 140k buys that answer with a stop rule and a capped loss, before anyone puts in RM 280k.
- **"How is YES decided?"** YES when the chance of repaying the furniture within 12 months is above loss ÷ (loss + gain), and the base-case profit is not negative. Loss = 70% of the furniture plus 2 months' lease to exit; gain = the average 12-month profit when it works.
- **"Why is Cheras a NO when you live there?"** Leases there are close to what an average Airbnb earns. Rents would have to drop to about RM 452 for a 3-room unit before the numbers work.
- **"AirROI is area averages, not your unit."** Yes. That is why areas without their own market page are capped at close call, and why the pilot records our own nightly rates.
