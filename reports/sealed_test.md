# Sealed test (Lecture 2) with overfitting check and cross-validation (Lecture 4)

Development data: 10,785 listings in 2,196 buildings. **Sealed: 2,813 listings in 550 buildings**, opened once at the end. All errors in RM/month; every validation and sealed building is unseen during learning.

## Step 2: cross-validation on development data (5 rounds, each building hidden once)

| Method | Error on data it learned from | Error on hidden buildings | ± across rounds | Gap (overfitting) | Hidden, Cheras+Kajang |
|---|---|---|---|---|---|
| Rule: area x furnishing median | RM 378 | RM 444 | 32 | +17% | RM 382 |
| Rule: building RM/sqft x size | RM 182 | RM 393 | 24 | +115% | RM 360 |
| Simple linear (size only) | RM 510 | RM 508 | 14 | -0% | RM 500 |
| Multiple linear (log rent) | RM 284 | RM 314 | 22 | +11% | RM 281 |
| Random forest (bagging) | RM 208 | RM 344 | 16 | +66% | RM 330 |
| Extra trees (bagging, more random) | RM 246 | RM 357 | 13 | +45% | RM 347 |
| LightGBM (boosting) | RM 204 | RM 304 | 18 | +49% | RM 279 |
| XGBoost (boosting + row/column sampling) | RM 170 | RM 307 | 19 | +81% | RM 281 |
| Neural network | RM 232 | RM 348 | 36 | +50% | RM 306 |

## Step 3: choice

Lowest validation error: **LightGBM (boosting)** (RM 304). Simplest method within one standard error (≤ RM 312): **LightGBM (boosting)**.

## Step 4: the sealed test, opened once

| Method | All areas | Cheras+Kajang | Cheras+Kajang within ±RM 200 |
|---|---|---|---|
| Rule: building RM/sqft x size | RM 379 | RM 293 | 47% |
| Rule: area x furnishing median | RM 422 | RM 300 | 43% |
| LightGBM (boosting) | RM 274 | RM 218 | 59% |
| XGBoost (boosting + row/column sampling) | RM 275 | RM 218 | 59% |