# Stage B: a price-edge classifier

Labelled listings (3+ comparables in the same building and furnishing): 8,523 of 13,592, in 774 buildings.
Price edge (asking rent RM 200+ and 10%+ below comparables): 1,432 listings (16.8%). Cheras + Kajang: 16.6% of 1,312.
Inputs leave out rent and rent per sq ft (they define the label).

## B3-B4 Results (out-of-fold, whole buildings hidden)

Cost per 100 labelled listings: each viewing RM 120; each missed edge RM 480 (base: RM 200 × 12 months × the ~20% chance the unit then passes the screen; assumption). Cutoff = cost-optimal on these folds; "view all" costs RM 12,000 per 100, "view none" RM 8,065.

| Method | AUC | Brier | Best cutoff | Precision | Recall | Cost per 100 listings (RM) |
|---|---|---|---|---|---|---|
| Area base rate (rule) | 0.489 | 0.143 | 0.50 | nan% | 0% | 8,065 |
| Logistic regression | 0.675 | 0.222 | 0.61 | 31% | 39% | 7,437 |
| Random forest | 0.691 | 0.182 | 0.53 | 32% | 41% | 7,376 |
| LightGBM | 0.685 | 0.191 | 0.57 | 32% | 41% | 7,376 |
| Neural network | 0.643 | 0.139 | 0.46 | 45% | 8% | 7,778 |

Cost of the better simple policy (view all or view none): RM 8,065 per 100.

Sensitivity, missed edge RM 2,400 (12 months of a RM 200 edge, no screen discount):

| Method | Cost per 100 (RM) | View all (RM) | Precision | Recall |
|---|---|---|---|---|
| Area base rate (rule) | 12,389 | 12,000 | 17% | 99% |
| Logistic regression | 11,928 | 12,000 | 17% | 100% |
| Random forest | 11,658 | 12,000 | 19% | 97% |
| LightGBM | 11,773 | 12,000 | 17% | 99% |
| Neural network | 11,897 | 12,000 | 18% | 98% |

## Reliability by decile: Random forest

| Decile | Mean predicted | Observed edge rate |
|---|---|---|
| 1 | 7% | 4% |
| 2 | 16% | 7% |
| 3 | 23% | 12% |
| 4 | 28% | 11% |
| 5 | 34% | 12% |
| 6 | 39% | 16% |
| 7 | 44% | 20% |
| 8 | 51% | 23% |
| 9 | 59% | 27% |
| 10 | 72% | 36% |

Balanced class weights push predicted chances up, so the predicted column overstates the true rate; ranking (AUC) is what matters for "where to hunt".

## B5 Gate: does it go into the tool?

- Best model: Random forest, AUC 0.691 vs area base rate 0.489 (passes the +0.05 test).
- Cost per 100: RM 7,376 vs the better simple policy RM 8,065 (passes).

**In the tool:** shown as a "where to hunt" rank for buildings with few comparables.
