# Repeated cross-validation (5 folds x 2 repeats = 10 rounds per design)

Average error in RM/month: mean across rounds ± standard deviation across rounds. 'Beats rule' = share of rounds where the method's error is lower than the building RM/sq ft rule.

## Cheras+Kajang

| Method | A: random k-fold | beats rule | B: whole buildings held out | beats rule |
|---|---|---|---|---|
| Rule: area x furnishing median | RM 352 ± 17 | 0% | RM 352 ± 50 | 30% |
| Rule: building RM/sqft x size | RM 222 ± 11 | – | RM 336 ± 56 | – |
| Simple linear (size only) | RM 495 ± 18 | 0% | RM 498 ± 59 | 0% |
| Multiple linear (log rent) | RM 261 ± 16 | 0% | RM 258 ± 42 | 100% |
| Random forest (bagging) | RM 276 ± 22 | 0% | RM 310 ± 41 | 80% |
| Extra trees (bagging, more random) | RM 303 ± 16 | 0% | RM 328 ± 40 | 60% |
| LightGBM (boosting) | RM 234 ± 16 | 30% | RM 249 ± 42 | 100% |
| XGBoost (boosting + row/column sampling) | RM 232 ± 16 | 30% | RM 249 ± 41 | 100% |
| Neural network | RM 261 ± 19 | 0% | RM 273 ± 50 | 100% |

## All

| Method | A: random k-fold | beats rule | B: whole buildings held out | beats rule |
|---|---|---|---|---|
| Rule: area x furnishing median | RM 400 ± 10 | 0% | RM 433 ± 15 | 0% |
| Rule: building RM/sqft x size | RM 252 ± 9 | – | RM 386 ± 9 | – |
| Simple linear (size only) | RM 499 ± 7 | 0% | RM 500 ± 16 | 0% |
| Multiple linear (log rent) | RM 288 ± 8 | 0% | RM 304 ± 12 | 100% |
| Random forest (bagging) | RM 292 ± 8 | 0% | RM 334 ± 15 | 100% |
| Extra trees (bagging, more random) | RM 322 ± 8 | 0% | RM 348 ± 15 | 100% |
| LightGBM (boosting) | RM 250 ± 7 | 70% | RM 295 ± 12 | 100% |
| XGBoost (boosting + row/column sampling) | RM 240 ± 7 | 100% | RM 294 ± 11 | 100% |
| Neural network | RM 284 ± 8 | 0% | RM 335 ± 18 | 90% |

## Bootstrap: is the gain over the simple rule real? (whole buildings held out, Cheras+Kajang)

Per-listing errors pooled over the 10 rounds; whole buildings resampled with replacement 2,000 times.

| Method | Error saved vs rule, RM/month | 95% interval |
|---|---|---|
| Rule: area x furnishing median | -15 | -42 to +11 |
| Simple linear (size only) | -150 | -195 to -108 |
| Multiple linear (log rent) | +83 | +61 to +104 |
| Random forest (bagging) | +30 | -0 to +61 |
| Extra trees (bagging, more random) | +12 | -23 to +47 |
| LightGBM (boosting) | +91 | +68 to +114 |
| XGBoost (boosting + row/column sampling) | +91 | +68 to +113 |
| Neural network | +65 | +40 to +91 |

Runtime 860s.