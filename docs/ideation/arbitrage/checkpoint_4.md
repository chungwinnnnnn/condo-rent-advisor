# Checkpoint 4: money case and deck story (9 Dec 2026)

Brief: `checkpoint_4_brief.md`. The full option texts are in the session transcript.

**All three options adopt "negative base profit = always NO"** (unanimous). Under the cost-of-mistake cutoff a close call should mean "profitable on average, but uncertain".

## Options

| | G4 "Pay to learn: a staged 5-unit pilot sold as a test" | V4 "Pay to learn, capped" | D4 "A paid experiment, every number taken from the screen CSV" |
|---|---|---|---|
| Pilot | 5 YES units in ≥3 buildings; no Kajang or Cheras Selangor; ≤2 same-council units. Tranche 1 = 2 units; tranche 2 = 3 units if tranche 1 reaches break-even gross in months 4–6 | 5 YES units signed at or below the maximum lease; ≤3 same-council; ≥1 Cheras KL; house rules checked; 6 months live | 5 YES units chosen by a fixed rule; ≥2 own-page markets; ≤1 per building; house rules checked |
| Money | Low/base/high over 24 months; overheads RM 3k a month staff + RM 300 + RM 500 legal per unit; maximum cash need, break-even month, worst loss | A table of uses (setup, 7 months of overheads at RM 3k/5k, loss buffer, 10% contingency); maximum loss in RM; the 20-unit stage-2 economics | Bootstrap 5 YES units × 10,000 draws; 12-month cash, 10th/50th/90th percentile; founders unpaid during the pilot; small overheads |
| Seed / ask | Low-case maximum cash need + 20% (about RM 150–200k), in 2 tranches | RM 200k; stage 2 (about RM 600k, 20 units) is a separate decision | RM 150k (provisional); RM 350k gated second tranche |
| Stop rule | Per unit: 3 months in a row below break-even gross after ramp-up → furnished long-term let | Per unit: the same. Company, at month 6: continue only if ≥3 of 5 units reach their market's 60th percentile and revenue is within ±20% of the forecast | Stop if ≥3 of 5 units are below break-even for 3 months; scale if the median unit reaches its market's 75th percentile |
| Deck | 9 slides; demo at slide 5 (1:30) | 8 slides; demo at slide 4 (1:30) | 9 slides; demo at slide 5; an "edge" slide on negotiation vs skill |

## Vote

| Voter | Vote | Reason (short) |
|---|---|---|
| G (grader) | D4 | The 10th/50th/90th cash range comes straight from code (resampling with seed 42) |
| V (investor/operator) | G4 | Two tranches cap what investors can lose; staff are costed; the seed is sized from the low case |
| D (data scientist) | G4 | The seed comes from the low case's maximum cash need; the 2-then-3 split has a measurable test |
| Main session | G4 | The staged pilot fits "selective arbitrage"; staff are costed instead of assuming founders work free |

**Result: G4 wins 3–1.**

## Improvements (consolidated by the main session)

| # | Improvement | From | Kept? |
|---|---|---|---|
| 1 | Cash ranges come from resampling YES units out of the deal screen (10,000 draws, seed 42), with each unit's own simulated years. The 10th/50th/90th percentiles are shown next to the labelled low/base/high cases. The seed = the 90th-percentile maximum cash need + 20% | D1, G1, V2 | Kept |
| 2 | The tranche-2 gate adds a test of the tool itself: revenue in months 4–6 within ±20% of the tool's forecast, as well as at or above break-even gross | D2, G2, V4 | Kept |
| 3 | "Negative base profit = always NO", applied before the money notebook; the earlier misleading close call is logged (mistakes log #34) | D3, G5 (all options) | Kept, applied |
| 4 | Pilot units chosen by a fixed, seeded rule: YES units only; ≥2 from markets with their own page; ≤1 per building; tranche 1 has ≤1 same-council unit; house rules checked | D4, V3 | Kept |
| 5 | Overheads labelled as assumptions: staff RM 3k a month in the base case; founders' time at a market wage in the low case; a staff RM 0 line as a sensitivity | D5, G3 | Kept (merged) |
| 6 | Maximum loss in RM on the ask slide (cash in − deposits returned − 30% of furniture resold), for tranche 1 and for both tranches | G4, V1 | Kept |
| 7 | Closing line of the ask: "we will own actual results per building", the data no portal has (L1) | V5 | Kept |

None rejected: every suggestion passed the checklist, and the overlaps were merged.
