# Q&A prep: the investor questions from the brief (p.2), plus likely follow-ups (arbitrage pitch, 9 Dec)

Every number here comes from the files in the Evidence column. If a file changes, re-check the number. Speaker routing is in `reports/slides/outline.md`.

| Question | Short answer | Evidence |
|---|---|---|
| How large is the problem? | 13,592 clean rental listings in KL and Selangor. At today's asking rents, 97.7 in 100 lose money on Airbnb at an average host's income. Even for a unit the screen accepts, getting it wrong costs a median RM 13,021 (furniture lost plus 2 months' lease to leave) | `reports/arbitrage_analysis.md` E1, E3 |
| Why trust your numbers? | Each part is tested against a simple rule on data the model did not see: lease rent RM 223 vs RM 283 (sealed buildings); where to hunt AUC 0.69 vs 0.49; Airbnb income: our model did not win (RM 343 vs 346), so we use the simple rule. Hand check of one Cheras unit matches the screen to the ringgit. Brief's medians reproduced | `reports/sealed_test.md`, `reports/price_edge.md`, `reports/airbnb_demand.md`, `arbitrage_analysis.md` D4 |
| How much money do you need? | RM 140,000 now: 2 units plus 7 months of costs. RM 160,000 later for 3 more units, only if the gate passes | `reports/money_summary.txt` |
| When do we get it back? | Not in the base case. Median value at month 7: low −RM 97k, base −RM 34k, high +RM 31k. The money buys an answer: can we run like a top-quarter host? | `money_summary.txt` |
| What is the most we can lose? | RM 123,428 of the RM 140,000 (worst 1 in 100 low-case pilots). Deposits come back and furniture sells at 30% | `money_summary.txt` |
| What can go wrong? | Asking ≠ agreed rents; 2023 listings; AirROI gives area averages, not our unit; Selangor is studying a 180-night cap; buildings can lawfully ban Airbnb | `arbitrage_analysis.md` E4, `docs/ideation/arbitrage/costs.md` |
| Your base case loses money. Why invest? | Because we say so first. The business works only at top-quarter host income (23 in 100 listings pass, gate passes 63%). RM 140k tests that with a stop rule, before anyone puts in RM 300k | `money_summary.txt`, `arbitrage_analysis.md` D5 |
| How is YES decided? | YES when the chance of repaying the furniture in 12 months is above loss ÷ (loss + gain), and base profit is not negative. Loss = 70% of furniture + 2 months' lease; gain = average 12-month profit when it works | `notebooks/14_arbitrage_screen.py` |
| Why not use "gross ≥ 1.5 × lease"? | That rule would take 3,477 units our screen rejects. With a 15.5% host fee and cleaning per stay, 1.5× is not enough | `arbitrage_analysis.md` D4 rule of thumb |
| Why is Cheras a NO? | Cheras KL leases (median RM 1,540) are close to what an average Airbnb earns. The most we would pay for a 3-room unit at average demand is RM 474 | `arbitrage_analysis.md` E2 |
| Most YES units are in PJ suburbs. Is that real? | Partly a risk: 140 of 279 YES units use Petaling Jaya's market figures through the same-council rule. The pilot rule allows at most 1 such unit in tranche 1 | `arbitrage_analysis.md` E1, `money_summary.txt` |
| Why does the pilot need a gate? | One question decides the case (top-quarter or average host). Months 4–6, season-adjusted, answer it for RM 140k instead of RM 300k | `docs/ideation/arbitrage/checkpoint_4.md` |
| Why not test the verdict itself? | No data on real Airbnb results for these units. We tested the parts; the pilot tests the whole | `docs/decisions.md` |
| Why a neural network if it doesn't win? | We tested the full ladder; no tuned model beat the current LightGBM by more than 1 SE, so we kept the simpler choice | `reports/rent_tuning.md` |
