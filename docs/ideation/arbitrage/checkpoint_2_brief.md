# Checkpoint 2 brief: analysis design (for agents G, V, D)

**Question:** design the analysis for notebooks 11–14 (Stages A–E in plan.md). Each option must state:
1. **Stage A (lease rent):** the tuning grid per model, the inner CV, early stopping, learning curves, the one-SE choice, and how the already-opened sealed test is handled.
2. **Stage B (price-edge classifier):** the exact label (RM 200 and/or 10% below same-building comparables, leave-one-out, ≥3 comparables), the inputs, the ladder (base rate → logistic → RF → LightGBM → NN), class weights, the metrics, and the cutoff costs in RM (a wasted viewing vs a missed deal). Say whether it goes into the tool.
3. **Stage C (Airbnb demand):** now 27 markets (24 Selangor + 3 KL; the KL city market is an outlier). Give the target (monthly median revenue? p25/p75?), at most 2–3 inputs, simple rules to beat (city average; nearest market's figure), leave-one-out with and without KL, and where Stage C is actually used (1% of listings are "estimated", 39% use the KL city average).
4. **Stage D (decision):** the profit formula and its inputs from `docs/ideation/arbitrage/costs.md`. That includes the 15.5% host fee; cleaning RM 70/100/250 per stay; furnishing RM 9k/15k/25k; deposit 3.5 months; utilities and internet as assumptions; and stays per month from booked nights and average stay. Also give:
   - the Monte Carlo draws;
   - the YES / close call / NO rule. Checkpoint 1 deferred two options here: V's "YES only if profit is positive at the low case", and D's "low = min(median, city-band low)";
   - the cost-of-mistake cutoff, with the loss and gain defined;
   - the rule-of-thumb comparison (gross ≥ 1.5 × lease);
   - the "KL city average" problem: 39% of listings get the city-wide KL figure (median RM 2,440 a month), which is likely too high outside the centre.
5. **Stage E (deal screen and outlook):** what is reported.
6. **Time:** buildable by 11 Dec, leaving 12–13 Dec for the tool, money case and deck.

**Inputs to read:**
- `docs/ideation/arbitrage/plan.md` (Stages A–E, checklist)
- `docs/ideation/arbitrage/checkpoint_1.md`
- `reports/secondary_data.md` (results of step 1)
- `docs/ideation/arbitrage/costs.md`
- `docs/lecture_concepts.md`, `docs/good_practices.md`
- `notebooks/09_sewatepat.py` (N0–N3, reusable)
- `src/condo_rent/models.py`
- `src/condo_rent/decision.py`

The private market table is `data/external/airbnb_markets.csv` (do not quote its raw figures outside the repo). The area map is `data/external/area_to_market.csv`.

**Format:** one option, ≤500 words, with how it meets the alignment checklist. Do not edit files.
