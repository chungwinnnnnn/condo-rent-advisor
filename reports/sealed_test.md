# Sealed test (Lecture 2) with overfitting check and cross-validation (Lecture 4)

Development data: 11,000 listings in 2,247 buildings. **Sealed: 2,626 listings in 562 buildings**, opened once at the end. All errors in RM/month; every validation and sealed building is unseen during learning.

## Step 2: cross-validation on development data (5 rounds, each building hidden once)

| Method | Error on data it learned from | Error on hidden buildings | ± across rounds | Gap (overfitting) | Hidden, Cheras+Kajang |
|---|---|---|---|---|---|
| Rule: area x furnishing median | RM 368 | RM 437 | 45 | +19% | RM 377 |
| Rule: building RM/sqft x size | RM 177 | RM 399 | 38 | +126% | RM 383 |
| Simple linear (size only) | RM 500 | RM 501 | 34 | +0% | RM 516 |
| Multiple linear (log rent) | RM 277 | RM 308 | 30 | +11% | RM 278 |
| Random forest (bagging) | RM 205 | RM 338 | 22 | +65% | RM 340 |
| Extra trees (bagging, more random) | RM 243 | RM 354 | 18 | +45% | RM 350 |
| LightGBM (boosting) | RM 197 | RM 297 | 32 | +51% | RM 282 |
| XGBoost (boosting + row/column sampling) | RM 164 | RM 299 | 33 | +82% | RM 285 |
| Neural network | RM 214 | RM 340 | 32 | +59% | RM 311 |

## Step 3: choice

Lowest validation error: **LightGBM (boosting)** (RM 297). Simplest method within one standard error (≤ RM 311): **Multiple linear (log rent)**.

## Step 4: the sealed test, opened once

| Method | All areas | Cheras+Kajang | Cheras+Kajang within ±RM 200 |
|---|---|---|---|
| Rule: building RM/sqft x size | RM 374 | RM 297 | 52% |
| Rule: area x furnishing median | RM 443 | RM 357 | 49% |
| Multiple linear (log rent) | RM 305 | RM 267 | 54% |
| LightGBM (boosting) | RM 304 | RM 262 | 57% |
| XGBoost (boosting + row/column sampling) | RM 294 | RM 263 | 58% |