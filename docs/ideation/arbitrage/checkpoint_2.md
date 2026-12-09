# Checkpoint 2: analysis design (9 Dec 2026)

Brief: checkpoint_2_brief.md. Agents G (grader), V (investor/operator), D (data scientist).

## Option G2: "Test each part, cap the verdict at what the data can show"

**Stage A (nb 11)**
- **Grids,** on the 80% development set, inner 5-fold CV grouped by building:
  - RF/ET: min leaf {1,3,10} × max_features {0.3,0.5,0.8};
  - LightGBM: leaves {15,31,63} × lr {0.03,0.1} × min_child {10,30}, early stopping;
  - XGBoost: depth {4,6,8} × lr {0.03,0.1};
  - NN: {(32),(64,32)} × alpha {1e-4,1e-3,1e-2}, early stopping.
- **Checks:** learning curves and the train/validation gap; one-SE rule.
- **Sealed test:** never used to choose; tuned score reported as a disclosed second look, beside the untuned score.
- **Errors:** RM; Cheras and Kajang separately; random and by-building designs.

**Stage B (nb 12)**
- **Label:** same building and same furnishing, leave-one-out, ≥3 comparables, deduped first.
  - Expected rent = median RM/sq ft × size.
  - Edge = 1 if ask ≤ expected − RM 200 **and** ≤ 90% of expected.
- **Inputs:** size, rooms, bathrooms, furnishing, type, area, facilities, building count, km to KLCC. Leakage check: no rent or RM/sq ft.
- **Ladder:** area base rate → logistic → RF → LightGBM → NN; grouped CV; balanced weights.
- **Metrics:** AUC; precision/recall at the cutoff; Brier score; calibration by decile.
- **Cutoff:** wasted viewing RM 150 vs missed deal RM 2,400, so p > 6%.
- **In the tool:** only as a "where to hunt" rank, and only if it beats the base rate on AUC and on precision.

**Stage C (nb 13)**
- **Target:** median monthly revenue; p25/p75 as ratios to it.
- **Inputs (≤2):** km to KLCC; area median RM/sq ft.
- **Rules to beat:** all-market median; nearest market.
- **Test:** leave-one-out on 27 markets and on 26 (without KL). The ladder stops here (L4).
- **Used for:** "estimated" areas; a check on the KL city-average areas (within the training range only).

**Stage D (nb 14)**
- **Profit** = gross × 0.845 − cleaning × stays − utilities and internet − maintenance − furnishing/36 − lease × 1.062.
- **Monte Carlo:** 10k draws, seed 42.
- **Chance:** that the setup (furnishing + 3.5-month deposit) is paid back within 12 months.
- **Loss and gain:** loss = 70% of furnishing + 2 months' lease; gain = 12-month base profit.
- **Verdict:**
  - **YES:** chance > loss/(loss+gain) **and** profit ≥ 0 at the low case (low = min(p25, city-band low)).
  - **Close call:** the first test only.
  - **NO:** otherwise.
  - KL city-average areas are capped at close call unless YES on the Stage C estimate.
- **Comparison:** agreement table with the rule of thumb (gross ≥ 1.5 × lease); one Cheras unit worked by hand.

**Stage E**
- **Deal screen:** verdicts per 100 listings, by market and mapping rule; Cheras/Kajang; top 10 buildings; break-even occupancy; the lease discount that flips a unit; profit/payback of YES units; low-case loss.
- **Outlook:** CPI and AirROI year-on-year change.
- **Limit:** the decision itself is untested; the pilot will measure it.

**Time:** 10 Dec A + C; 11 Dec B + D/E.

## Option V2: "Price the lease we can afford": underwrite at the median, aim at the top quartile

V's rough check (not run in code): a 900 sq ft Cheras unit at the AirROI median loses about RM 1,000 a month after all costs, and is only near break-even at p75. So the edge must come from **signing below-market leases** and **operating above the median**.

- **A:** the plan's grids; inner 3-fold grouped CV; learning curves; one-SE. The sealed test is reported once, disclosed. Output: fair lease, its range, and a negotiating target "offer the fair 25th percentile".
- **B:**
  - Label: ≥10% below the leave-one-out same-building, same-furnishing median (≥3 comparables); RM gap reported.
  - Metrics: AUC, precision at the top 10%, lift, Brier score.
  - Cutoff: about 0.08 (viewing RM 150 vs missed deal RM 1,800).
  - In the tool only if top-decile lift ≥ 1.5.
- **C:**
  - Target: log p50; inputs: km to KLCC, then plus RM/sq ft; leave-one-out with and without KL.
  - **Use:** KL city-average areas get demand = min(KL city figure, Stage C at that distance); "estimated" areas use the same.
- **D:**
  - **Gross** × bedroom ratio × seasonality × ramp-up (60% for months 1–3, assumption).
  - **Monte Carlo:** 4k draws; our percentile drawn uniformly from p40 to p80; triangular costs; 10% chance of a building ban at month 6, with fallback to a long-term furnished let (N2 premium).
  - **Cases:** low = min(median, city-band low); base = midpoint of median and p75; high = p75.
  - **YES:** low-case profit ≥ 0 **and** P(payback in 12 months) > L/(L+G). **Close call:** profitable only at base. **NO:** otherwise.
  - **Loss and gain:** L = 70% of furnishing + the rest of the lease − fallback income; G = 12-month base profit.
  - **Comparison:** agreement with the rule of thumb.
- **E:** verdicts per 100 listings by market; Cheras/Kajang; **maximum lease we would sign, by market × bedrooms**; YES profit and payback; top buildings; outlook.

## Option D2: "Small grids, honest gates, distance-scaled KL"

- **A:**
  - **Grids:** grouped 5-fold inner CV on the development set. RF/ET as in G; LightGBM {15,31,63}×{0.03,0.1}×{10,40} with early stopping (50 rounds, ≤3,000 trees); XGBoost with early stopping; NN as in G.
  - **Checks:** learning curves at 20–100%; one-SE rule toward the simpler setting.
  - **Switch rule:** switch to a tuned model only if it beats the untuned one by >1 SE on inner CV, so the sealed test plays no part. Sealed score disclosed as a second look. No rerun of 01–09 if there is no switch.
- **B:**
  - **Label:** ≥RM 200 **and** ≥10% below comparables (N3 code).
  - **Ladder:** base rate → logistic → RF → LightGBM → NN, balanced weights, grouped CV.
  - **Metrics:** AUC; precision/recall; Brier score; reliability.
  - **Cutoff:** viewing RM 120 vs missed deal RM 200×12×P(passes D) ≈ RM 480, so cutoff 0.20.
  - **Gate:** +0.05 AUC over the base rate and RM saved vs "view all". D expects it to fail, because a pasted listing shows its rent: the tool shows the **direct** edge vs comparables, and B is reported as a tested negative result.
- **C:**
  - **Model:** log p50 on km to KLCC (+ at most RM/sq ft), trained on 26 non-city markets; KL city used only as a check.
  - **Rules to beat:** other-market average; nearest market. Leave-one-out with and without KL.
  - **KL city-average areas:** base = min(Stage C, KL p50), labelled "estimated from distance"; the city figure is shown as a sensitivity.
- **D:**
  - **Profit** = G×0.845 − cleaning×stays − utilities (RM 250/350/450, assumption) − internet (89/99/139) − maintenance (3% of G) − furnishing/36 − lease×1.062. Deposit counted as cash tied up, not a cost.
  - **Monte Carlo:** 4k draws; G lognormal fitted to p25/p50/p75 × seasonality; lease from the N1 range; triangular costs.
  - **p** = P(12-month cash ≥ setup). L = 70% of furnishing + 2 months' lease; G = mean 12-month profit of the winning draws.
  - **Verdict:** YES if p > L/(L+G) and base profit ≥ 0; close call if within 0.10 of the cutoff; NO otherwise.
  - **The deferred low-case rules are reported as stress tests, not used as gates**, because a gate that leaves almost no YES units is useless as a screen.
  - **Checks:** confusion table vs the rule of thumb; one Cheras unit worked in a spreadsheet.
- **E:** as in G, plus profit/payback percentiles; outlook.
- **Time:** 10 Dec A + B; 11 Dec C, D, E. Drop the XGBoost/NN grids if short of time, and say so.

## Vote

| Voter | Vote | Reason (short) |
|---|---|---|
| G | D2 | Cleanest sealed-test handling (switch only on inner CV); Stage B as a tested negative; KL areas an explicit estimate from distance. V2's base assumes above-median operation with no evidence |
| V | D2 | Distance-scaled KL; low case as a stress test (G2's gate would leave almost no YES units); sealed test kept out of the choice |
| D | G2 | Every part tested on measured inputs; KL capped at close call; V2 relies on untestable assumptions (Goodhart) |
| Main session | D2 | Tested parts plus honest gates; a gate that rejects nearly every unit is not a screen |

**Winner: D2, 3–1.** No discussion round needed.

## Improvement round (new context: V's hand estimate says the median Cheras unit loses ~RM 1,000 a month)

### Kept (merged)

| # | Improvement | From | Checklist item |
|---|---|---|---|
| 1 | **Maximum lease we would sign**, by market × bedrooms: the lease at which the chance of payback equals the cutoff | V1, G1 | One decision in RM; usefulness |
| 2 | **Base = market median (p50).** p75 is shown as a labelled "if we run like a top-quarter host" sensitivity, never as the base | V2 | Assumptions stated; Goodhart |
| 3 | **Sensitivity grid of the YES rate:** demand p25/p50/p75 × lease (asking vs fair 25th percentile) × gate (D2 vs low-case gate). States which gate is used and why | V3, G2 | Low/high cases; Goodhart; judgement |
| 4 | **KL cap:** areas on the KL city average or the Stage C estimate are at most a close call unless they still pass on the Stage C distance estimate. Outside Stage C's tested distance range: label "outside tested range" | G3, D1 (G2) | Extrapolation (L3); limits |
| 5 | **Break-even per unit:** the monthly gross that covers lease plus costs, its position among the market's percentiles ("needs a top-30% Airbnb"), break-even occupancy, and the lease discount that flips the unit | D3, G5 | Plain English; measured inputs only |
| 6 | **A YES rate under 5% is a planned finding:** say so plainly; the money case is sized on it ("the tool stops us losing money; we sign only below the maximum lease") | V5, G5 | Judgement; honest business case |
| 7 | **Hand check before notebook 14:** V's ~RM 1,000 a month loss worked out number by number in `decisions.md`. If the Monte Carlo median differs by >RM 150, find out why first | D2 | Reproducible; hand check |
| 8 | **Stage B cutoff sensitivity:** missed deal RM 480 (D2) vs RM 2,400 (G2); precision/recall at both | D4 | Cutoff by mistake cost |
| 9 | **Monte Carlo stability:** 4,000 vs 10,000 draws; use 10,000 if >1% of verdicts flip | D5 | Seed 42; reproducible |
| 10 | **Ramp-up** (60% of gross for months 1–3, assumption) shown **as a sensitivity only**, not in the base | V4 | Low case; limits |
| 11 | **Lease stress:** share of YES units that survive at the 90th-percentile lease | G4 (part) | Ranges |

### Rejected
- **G4, first part:** "mark which disagreements with the rule of thumb the tool gets right". There are no real Airbnb outcomes, so this can't be measured at the decision level. Only the confusion table and the tested part errors (A, C) are reported.
- **V2's p40–p80 performance draw** (already outvoted): replaced by #2 and #5, which use only measured percentiles.

## Applied result: the analysis design (to build in notebooks 11–14)
D2 as recorded above, plus improvements 1–11.
