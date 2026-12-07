# SewaTepat analysis

13,592 listings, 2,742 buildings; Cheras+Kajang 2,156 listings in 398 buildings. Seed 42.

## N0. The estimate in the brief

Random folds (building seen). Listings whose building has 3+ other listings in the learning data (76% of listings):

| Weight on building rule | All | Cheras+Kajang | Within ±RM 200 (C+K) |
|---|---|---|---|
| 0 (LightGBM only) | RM 236 | RM 236 | 62% |
| 0.25 | RM 212 | RM 208 | 66% |
| 0.5 | RM 198 | RM 190 | 69% |
| 0.75 | RM 197 | RM 184 | 69% |
| 1 (building rule only) | RM 210 | RM 192 | 68% |

Best weight: **0.75**. In buildings with 3+ listings the brief uses 75% building rule + 25% LightGBM; otherwise LightGBM alone.

Building rule on an empty-equivalent basis (each listing's RM/sq ft divided by its same-building furnishing multiplier, fitted on learning data only) vs the plain building median that mixes furnishing levels, both at weight 0.75:

| Building rule inside the blend | All | Cheras+Kajang | Empty listings, C+K |
|---|---|---|---|
| Plain (mixes furnished and empty) | RM 212 | RM 201 | RM 129 |
| Empty-equivalent (used) | RM 197 | RM 184 | RM 111 |

Median miss on empty Cheras+Kajang listings: plain RM +59, empty-equivalent RM +5 (positive = estimate too high). The tool prices the empty unit first, so this is the case that matters.

Grouped folds (new building, no listings in the learning data): LightGBM RM 300 vs building rule (falls back to area) RM 394; Cheras+Kajang RM 266 vs RM 344.

## N1. The 10th-90th range: does it hold 80% of rents?

Range = estimate × (10th and 90th percentile of out-of-fold log(actual / estimate)). Calibrated on learning data only, then checked once on held-out data.

| Held-out test | Rents inside range, all | Cheras+Kajang | Median width, all | Median width, C+K | Error C+K: SewaTepat | Error C+K: building rule | Listings |
|---|---|---|---|---|---|---|---|
| New building (sealed 20% of buildings) | 83% | 87% | RM 798 | RM 662 | RM 223 | RM 283 | 2,770 |
| Building seen (random 20% of listings) | 82% | 80% | RM 588 | RM 544 | RM 198 | RM 224 | 2,719 |

Pass test (75-85% inside, both designs): **pass**.
Tool ranges (all data): building with 3+ listings -17% to +21%; new or thin building -24% to +32%.

## N2. Furnishing premium within the same building

Log rent on furnishing level, log size, rooms and bathrooms, comparing units only with others in the same building (building fixed effects, by demeaning). 90% range: 1,000 bootstrap draws of whole buildings.

All listings: fully furnished adds **+24.5%** (90% range +23.0% to +26.4%); 10,973 listings in 1,285 buildings with more than one furnishing level.

| Group | Premium | 90% range | Buildings | Inside the overall range? |
|---|---|---|---|---|
| Cheras + Kajang | +25.8% | +20.7% to +31.3% | 213 | yes |
| Rest of KL and Selangor | +24.3% | +22.6% to +26.1% | 1,072 | yes |
| Up to 800 sq ft | +23.5% | +20.0% to +27.8% | 462 | yes |
| Over 800 sq ft | +24.3% | +22.4% to +26.3% | 923 | yes |
| Built before 2010 | +16.3% | +13.3% to +19.3% | 156 | no |
| Built 2010-2017 | +27.3% | +24.4% to +29.7% | 255 | no |
| Built 2018 or later | +29.4% | +23.8% to +35.3% | 184 | no |
| Building median rent: lower third | +26.5% | +23.1% to +31.5% | 405 | no |
| Building median rent: middle third | +23.5% | +22.0% to +25.1% | 530 | yes |
| Building median rent: upper third | +27.1% | +21.4% to +32.2% | 350 | no |

5 of 10 groups fall inside the overall 90% range. Read: the premium is a share of rent that moves by group; the brief shows the Cheras + Kajang figure with its own range, not one national number.

## N3. How often is a unit priced well above comparable units?

Comparable = other listings in the same building with the same furnishing (at least 3). Expected rent = their median rent per sq ft × this unit's size. Asking rents, March 2023.

| Scope | Listings with 3+ comparables | Over by RM 200+ | Over by 15%+ | Median gap of those RM 200+ over | Under by RM 200+ |
|---|---|---|---|---|---|
| All | 8,523 | 19% | 18% | RM 323 | 18% |
| Cheras+Kajang | 1,312 | 18% | 18% | RM 309 | 17% |

Read: these are differences in asking rents between near-identical units; the data cannot show whether the higher ones let more slowly (no time on market). That is what the pilot measures.

## N4. The owner's three units: rent, cost of an empty week, and furnishing

Assumed unit profiles (the brief gives none); new-building estimate (no building named); rents raised by the DOSM rent index to Oct 2026 (×1.062). A month is 52/12 weeks.

| Unit | Empty rent (range) | One empty week | Over-ask RM 200: empty weeks that cancel 24 months of it | Furnished premium RM/month (range) | Payback on RM 15k | Furnishing net over 24 months (low / base / high) |
|---|---|---|---|---|---|---|
| Unit 1, Cheras 3-room | RM 1,341 (RM 1,017-1,774) | RM 310 | 13.5 weeks | RM 346 (RM 278-420) | 43 months | RM -5,028 / 2,306 / 4,972 |
| Unit 2, Cheras 2-room | RM 1,362 (RM 1,033-1,801) | RM 314 | 13.3 weeks | RM 351 (RM 283-426) | 43 months | RM -4,901 / 2,433 / 5,099 |
| Unit 3, Kajang 3-room | RM 1,019 (RM 773-1,347) | RM 235 | 17.1 weeks | RM 263 (RM 211-319) | 57 months | RM -7,024 / 309 / 2,976 |

Furniture cost and life: low RM 20k over 3 years, base RM 15k over 5 years, high RM 10k over 6 years (straight-line depreciation, decisions log). Net = extra rent − depreciation over 24 months; a negative net means furnishing pays only if it saves that many weeks of vacancy.

Why Unit 2 (smaller) is estimated slightly above Unit 1: in Cheras, empty 3-room listings ask a median RM 900 (219 listings) vs RM 1,000 for 2-room (52). Most 3-room units there are in older, cheaper blocks, so with no building named the number of rooms stands in for building type. Naming the building puts 75% of the weight on that building's own RM per sq ft.

Export check: tree walk reproduces LightGBM within RM 0.02 on 300 listings.
