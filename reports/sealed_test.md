# Sealed test (Lecture 2) with overfitting check and cross-validation (Lecture 4)

Development data: 10,822 listings in 2,193 buildings. **Sealed: 2,770 listings in 549 buildings**, opened once at the end. All errors in RM/month; every validation and sealed building is unseen during learning.

## Step 2: cross-validation on development data (5 rounds, each building hidden once)

| Method | Error on data it learned from | Error on hidden buildings | ± across rounds | Gap (overfitting) | Hidden, Cheras+Kajang |
|---|---|---|---|---|---|
| Rule: area x furnishing median | RM 380 | RM 449 | 28 | +18% | RM 364 |
| Rule: building RM/sqft x size | RM 175 | RM 391 | 34 | +123% | RM 352 |
| Simple linear (size only) | RM 500 | RM 505 | 34 | +1% | RM 504 |
| Multiple linear (log rent) | RM 285 | RM 314 | 14 | +10% | RM 271 |
| Random forest (bagging) | RM 207 | RM 344 | 16 | +66% | RM 334 |
| Extra trees (bagging, more random) | RM 246 | RM 359 | 11 | +46% | RM 347 |
| LightGBM (boosting) | RM 201 | RM 304 | 19 | +51% | RM 264 |
| XGBoost (boosting + row/column sampling) | RM 169 | RM 310 | 17 | +84% | RM 270 |
| Neural network | RM 222 | RM 341 | 22 | +54% | RM 289 |

## Step 3: choice

Lowest validation error: **LightGBM (boosting)** (RM 304). Simplest method within one standard error (≤ RM 313): **LightGBM (boosting)**.

## Step 4: the sealed test, opened once

| Method | All areas | Cheras+Kajang | Cheras+Kajang within ±RM 200 |
|---|---|---|---|
| Rule: building RM/sqft x size | RM 373 | RM 283 | 50% |
| Rule: area x furnishing median | RM 423 | RM 350 | 44% |
| LightGBM (boosting) | RM 274 | RM 223 | 67% |
| XGBoost (boosting + row/column sampling) | RM 267 | RM 227 | 65% |