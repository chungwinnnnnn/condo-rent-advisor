# Repeated cross-validation (5 folds x 2 repeats = 10 rounds per design)

Average error in RM/month: mean across rounds ± standard deviation across rounds. 'Beats rule' = share of rounds where the method's error is lower than the building RM/sq ft rule.

## Cheras+Kajang

| Method | A: random k-fold | beats rule | B: whole buildings held out | beats rule |
|---|---|---|---|---|
| Rule: area x furnishing median | RM 352 ± 16 | 0% | RM 364 ± 47 | 30% |
| Rule: building RM/sqft x size | RM 219 ± 12 | – | RM 345 ± 58 | – |
| Simple linear (size only) | RM 496 ± 14 | 0% | RM 496 ± 83 | 0% |
| Multiple linear (log rent) | RM 262 ± 16 | 0% | RM 263 ± 33 | 100% |
| Random forest (bagging) | RM 277 ± 14 | 0% | RM 319 ± 40 | 70% |
| Extra trees (bagging, more random) | RM 304 ± 11 | 0% | RM 333 ± 44 | 70% |
| LightGBM (boosting) | RM 234 ± 16 | 10% | RM 260 ± 33 | 100% |
| XGBoost (boosting + row/column sampling) | RM 233 ± 17 | 20% | RM 264 ± 27 | 100% |
| Neural network | RM 264 ± 16 | 0% | RM 289 ± 35 | 90% |

## All

| Method | A: random k-fold | beats rule | B: whole buildings held out | beats rule |
|---|---|---|---|---|
| Rule: area x furnishing median | RM 401 ± 9 | 0% | RM 439 ± 24 | 0% |
| Rule: building RM/sqft x size | RM 253 ± 5 | – | RM 389 ± 16 | – |
| Simple linear (size only) | RM 500 ± 6 | 0% | RM 500 ± 20 | 0% |
| Multiple linear (log rent) | RM 289 ± 8 | 0% | RM 306 ± 14 | 100% |
| Random forest (bagging) | RM 293 ± 5 | 0% | RM 335 ± 12 | 100% |
| Extra trees (bagging, more random) | RM 322 ± 6 | 0% | RM 349 ± 13 | 100% |
| LightGBM (boosting) | RM 251 ± 8 | 70% | RM 294 ± 10 | 100% |
| XGBoost (boosting + row/column sampling) | RM 241 ± 7 | 100% | RM 295 ± 11 | 100% |
| Neural network | RM 289 ± 10 | 0% | RM 329 ± 16 | 100% |

## Bootstrap: is the gain over the simple rule real? (whole buildings held out, Cheras+Kajang)

Per-listing errors pooled over the 10 rounds; resampled with replacement 2,000 times.

| Method | Error saved vs rule, RM/month | 95% interval |
|---|---|---|
| Rule: area x furnishing median | -16 | -25 to -7 |
| Simple linear (size only) | -148 | -158 to -138 |
| Multiple linear (log rent) | +83 | +77 to +90 |
| Random forest (bagging) | +28 | +19 to +37 |
| Extra trees (bagging, more random) | +15 | +5 to +24 |
| LightGBM (boosting) | +86 | +79 to +94 |
| XGBoost (boosting + row/column sampling) | +82 | +75 to +90 |
| Neural network | +57 | +48 to +66 |

Runtime 144s.