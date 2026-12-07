# Repeated cross-validation (5 folds x 2 repeats = 10 rounds per design)

Average error in RM/month: mean across rounds ± standard deviation across rounds. 'Beats rule' = share of rounds where the method's error is lower than the building RM/sq ft rule.

## Cheras+Kajang

| Method | A: random k-fold | beats rule | B: whole buildings held out | beats rule |
|---|---|---|---|---|
| Rule: area x furnishing median | RM 352 ± 25 | 0% | RM 360 ± 51 | 40% |
| Rule: building RM/sqft x size | RM 224 ± 13 | – | RM 340 ± 63 | – |
| Simple linear (size only) | RM 495 ± 17 | 0% | RM 494 ± 50 | 0% |
| Multiple linear (log rent) | RM 261 ± 18 | 0% | RM 264 ± 39 | 100% |
| Random forest (bagging) | RM 274 ± 21 | 0% | RM 325 ± 44 | 60% |
| Extra trees (bagging, more random) | RM 302 ± 21 | 0% | RM 343 ± 36 | 40% |
| LightGBM (boosting) | RM 232 ± 19 | 20% | RM 259 ± 40 | 100% |
| XGBoost (boosting + row/column sampling) | RM 231 ± 18 | 40% | RM 261 ± 36 | 100% |
| Neural network | RM 263 ± 20 | 0% | RM 286 ± 48 | 100% |

## All

| Method | A: random k-fold | beats rule | B: whole buildings held out | beats rule |
|---|---|---|---|---|
| Rule: area x furnishing median | RM 400 ± 12 | 0% | RM 439 ± 21 | 0% |
| Rule: building RM/sqft x size | RM 252 ± 7 | – | RM 389 ± 19 | – |
| Simple linear (size only) | RM 499 ± 7 | 0% | RM 500 ± 19 | 0% |
| Multiple linear (log rent) | RM 288 ± 6 | 0% | RM 308 ± 15 | 100% |
| Random forest (bagging) | RM 291 ± 6 | 0% | RM 337 ± 17 | 100% |
| Extra trees (bagging, more random) | RM 321 ± 7 | 0% | RM 351 ± 17 | 100% |
| LightGBM (boosting) | RM 249 ± 3 | 60% | RM 297 ± 15 | 100% |
| XGBoost (boosting + row/column sampling) | RM 239 ± 5 | 90% | RM 295 ± 15 | 100% |
| Neural network | RM 280 ± 6 | 0% | RM 337 ± 25 | 100% |

## Bootstrap: is the gain over the simple rule real? (whole buildings held out, Cheras+Kajang)

Per-listing errors pooled over the 10 rounds; whole buildings resampled with replacement 2,000 times.

| Method | Error saved vs rule, RM/month | 95% interval |
|---|---|---|
| Rule: area x furnishing median | -18 | -45 to +9 |
| Simple linear (size only) | -152 | -194 to -112 |
| Multiple linear (log rent) | +79 | +58 to +101 |
| Random forest (bagging) | +16 | -16 to +48 |
| Extra trees (bagging, more random) | -0 | -40 to +35 |
| LightGBM (boosting) | +84 | +62 to +107 |
| XGBoost (boosting + row/column sampling) | +82 | +61 to +102 |
| Neural network | +56 | +33 to +79 |

Runtime 279s.