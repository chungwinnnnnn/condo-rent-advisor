# Stages D-E: the arbitrage decision and the deal screen

Listings screened: 13,592 (mudah.my, March 2023; rents raised ×1.062 to Oct 2026).
Bedroom factor (pooled over markets, revenue for that size / market average): 1BR 0.74, 2BR 1.00, 3BR 1.17, 4BR 1.78.
Gross demand: source AirROI, accessed Dec 2026 (derived figures only).
F1 bedroom factor: 4+ rooms capped at 1.78; factors forced to rise with rooms. Listings whose factor changed: 22.7%; median change for those: +2%.

## D4 Hand check (Cheras KL, 900 sq ft, lease RM 1,341, median gross RM 1,830, bedroom factor 1)

- Formula here: RM -1,059 a month; hand check in decisions.md: RM -1,059. Difference RM 0 (within RM 150). Break-even gross RM 3,518 (9 Dec costs); with the 12 Dec costs the same unit makes RM -544.

## F Pipeline fixes: YES count after each step (10 Dec)

| Step | Listings screened | YES | YES per 100 | YES buildings |
|---|---|---|---|---|
| Before the fixes (as in the 9 Dec deck) | 13,592 | 1,137 | 8.4 | 413 |
| + F1 bedroom factor | 13,592 | 1,111 | 8.2 | 398 |
| + F2 strata units only | 13,534 | 1,108 | 8.2 | 396 |
| + F3 place-name buildings capped | 13,534 | 1,107 | 8.2 | 395 |
| + F7 Petaling Jaya council rule and F8 likely room lets capped (RM/sq ft test) | 13,534 | 722 | 5.3 | 305 |
| + F8b same-building rent tests (12 Dec, review round 5) | 13,534 | 705 | 5.2 | 293 |

F2 property types: kept Apartment 3,771, Condominium 5,542, Duplex 58, Flat 502, Service Residence 3,501, Studio 130, Townhouse Condo 30; dropped Others 58.
F3 listings with a place name as building: 20.
F8b (asking rent < 0.57 x the building's same-bedroom median, or < 0.52 x its per-bedroom median x bedrooms; 3+ listings): moves 17 YES units to close call: Warisan City View 3 rooms RM 700; Pangsapuri Damai (Subang Bestari) 3 rooms RM 700; Traders Garden @ Cheras Selatan 2 rooms RM 750; Kristal Heights (Shah Alam) 3 rooms RM 750; Suriamas 5 rooms RM 850; Symphony Tower 3 rooms RM 850; Majestic Maxim 3 rooms RM 899; Majestic Maxim 3 rooms RM 899; Majestic Maxim 3 rooms RM 900; Riana South @ Bukit Manda'rina 3 rooms RM 900; Majestic Maxim 3 rooms RM 900; 3 Elements 3 rooms RM 999; M Vertica 4 rooms RM 1,100; Prisma Cheras 4 rooms RM 1,250; AraTre' Residences 4 rooms RM 1,250; Sunway Velocity 4 rooms RM 1,400; M Vertica 4 rooms RM 1,400.

Monte Carlo stability: 4,000 vs 10,000 draws change 0.17% of verdicts (under the 1% limit).

## E1 Verdicts (YES / close call / NO per 100 listings)

- **All listings: 5.2 / 1.9 / 92.9** (705 YES of 13,534).
- Median base-case profit: RM -746 a month; share with base profit ≥ 0: 10.2%.
- Median break-even gross sits at the 66% point of its market (a unit must earn more than 66% of local Airbnbs to break even).

| Group | Listings | YES / close / NO per 100 | Median base profit (RM) | Median break-even percentile |
|---|---|---|---|---|
| Cheras (KL) | 1,008 | 14.1 / 1.4 / 84.5 | -419 | 59% |
| Cheras (Selangor) | 411 | 24.6 / 0.5 / 74.9 | -319 | 57% |
| Kajang | 685 | 0.9 / 0.0 / 99.1 | -924 | 76% |
| Rule: 1 exact name | 6,258 | 9.6 / 0.8 / 89.6 | -706 | 67% |
| Rule: 1b same city council (hand-checked) | 928 | 1.6 / 0.2 / 98.2 | -688 | 63% |
| Rule: 2 nearest town <= 8 km | 941 | 9.2 / 1.5 / 89.3 | -496 | 62% |
| Rule: 4 estimated (Stage C) | 109 | 0.0 / 34.9 / 65.1 | -313 | 57% |
| Rule: KL city average | 5,298 | 0.0 / 3.0 / 97.0 | -864 | 67% |

By market (own market page only, 100+ listings):

| Market | Listings | YES / close / NO per 100 | Median lease (RM) | Median max lease at median demand (RM) |
|---|---|---|---|---|
| Ampang (Kuala Lumpur) | 216 | 0.5 / 0.9 / 98.6 | 1,699 | 692 |
| Ampang Jaya (Selangor) | 256 | 2.0 / 0.8 / 97.3 | 1,274 | 842 |
| Bandar Baru Bangi (Selangor) | 142 | 0.7 / 0.0 / 99.3 | 1,274 | 517 |
| Batu Caves (Selangor) | 258 | 7.4 / 4.7 / 88.0 | 1,327 | 833 |
| Cheras (Kuala Lumpur) | 1,008 | 14.1 / 1.4 / 84.5 | 1,540 | 919 |
| Cheras (Selangor) | 480 | 25.8 / 0.4 / 73.8 | 1,274 | 780 |
| Cyberjaya (Selangor) | 661 | 0.0 / 0.0 / 100.0 | 1,381 | 233 |
| Kajang (Selangor) | 685 | 0.9 / 0.0 / 99.1 | 1,168 | 127 |
| Klang (Selangor) | 296 | 0.7 / 5.4 / 93.9 | 1,407 | 688 |
| Petaling Jaya (Selangor) | 1,026 | 1.2 / 0.1 / 98.7 | 1,434 | 1,359 |
| Puchong (Selangor) | 616 | 3.2 / 0.0 / 96.8 | 1,274 | 399 |
| Rawang (Selangor) | 111 | 65.8 / 0.0 / 34.2 | 850 | 814 |
| Semenyih (Selangor) | 212 | 0.0 / 0.0 / 100.0 | 956 | 1 |
| Seri Kembangan (Selangor) | 575 | 34.8 / 1.7 / 63.5 | 1,221 | 1,014 |
| Shah Alam (Selangor) | 1,059 | 2.4 / 0.3 / 97.4 | 1,487 | 738 |
| Subang Jaya (Selangor) | 304 | 21.7 / 0.3 / 78.0 | 1,593 | 1,079 |

## E2 Maximum lease we would sign (break-even, base costs), by market and bedrooms

Median demand = an average host; top quarter = if we run like a top-25% host (sensitivity, not the base).

| Market | Bedrooms | Listings | Median asking lease (RM) | Max lease, median demand | Max lease, top-quarter demand |
|---|---|---|---|---|---|
| Ampang (Kuala Lumpur) | 2BR | 57 | 1,911 | 664 | 1,674 |
| Ampang (Kuala Lumpur) | 3BR | 107 | 1,381 | 692 | 1,724 |
| Ampang Jaya (Selangor) | 3BR | 174 | 1,274 | 842 | 1,724 |
| Bandar Baru Bangi (Selangor) | 3BR | 114 | 1,274 | 517 | 1,511 |
| Batu Caves (Selangor) | 3BR | 213 | 1,327 | 833 | 1,926 |
| Cheras (Kuala Lumpur) | 1BR | 58 | 1,487 | 142 | 813 |
| Cheras (Kuala Lumpur) | 2BR | 212 | 1,540 | 919 | 2,222 |
| Cheras (Kuala Lumpur) | 3BR | 652 | 1,487 | 919 | 2,222 |
| Cheras (Kuala Lumpur) | 4BR | 86 | 2,044 | 1,704 | 3,645 |
| Cheras (Selangor) | 2BR | 53 | 1,381 | 780 | 1,938 |
| Cheras (Selangor) | 3BR | 320 | 1,062 | 780 | 1,938 |
| Cheras (Selangor) | 4BR | 64 | 1,699 | 1,498 | 3,225 |
| Cyberjaya (Selangor) | 1BR | 229 | 1,168 | -14 | 563 |
| Cyberjaya (Selangor) | 2BR | 120 | 1,593 | 233 | 1,024 |
| Cyberjaya (Selangor) | 3BR | 285 | 1,592 | 233 | 1,024 |
| Kajang (Selangor) | 2BR | 132 | 1,062 | 101 | 835 |
| Kajang (Selangor) | 3BR | 502 | 1,168 | 127 | 885 |
| Klang (Selangor) | 3BR | 236 | 1,381 | 688 | 1,983 |
| Petaling Jaya (Selangor) | 1BR | 212 | 1,381 | 203 | 1,108 |
| Petaling Jaya (Selangor) | 2BR | 129 | 2,018 | 800 | 2,317 |
| Petaling Jaya (Selangor) | 3BR | 619 | 1,274 | 1,359 | 3,450 |
| Petaling Jaya (Selangor) | 4BR | 66 | 2,124 | 1,422 | 3,577 |
| Puchong (Selangor) | 2BR | 74 | 1,381 | 399 | 1,392 |
| Puchong (Selangor) | 3BR | 498 | 1,221 | 399 | 1,392 |
| Rawang (Selangor) | 3BR | 105 | 850 | 814 | 2,973 |
| Semenyih (Selangor) | 3BR | 176 | 956 | 1 | 639 |
| Sepang (Selangor) | 3BR | 63 | 1,327 | 474 | 1,711 |
| Seri Kembangan (Selangor) | 1BR | 88 | 1,115 | 278 | 969 |
| Seri Kembangan (Selangor) | 2BR | 51 | 1,593 | 278 | 969 |
| Seri Kembangan (Selangor) | 3BR | 392 | 1,168 | 1,014 | 2,234 |
| Shah Alam (Selangor) | 1BR | 197 | 1,274 | -56 | 529 |
| Shah Alam (Selangor) | 2BR | 271 | 1,805 | 320 | 1,258 |
| Shah Alam (Selangor) | 3BR | 570 | 1,381 | 738 | 2,069 |
| Subang Jaya (Selangor) | 1BR | 53 | 1,487 | 652 | 1,801 |
| Subang Jaya (Selangor) | 2BR | 55 | 1,593 | 946 | 2,350 |
| Subang Jaya (Selangor) | 3BR | 151 | 1,434 | 1,079 | 2,598 |

## E3 YES units

- 705 listings in 293 buildings. Base profit: median RM 159 a month (10th-90th RM 34-441).
- Months to repay furnishing (RM 15,000) at base: median 33.
- Over the first 24-month lease, if it is not renewed (furniture sold at 30% after 24 months): median RM 13 a month; the furniture is repaid only if the lease renews.
- Chance of payback within 12 months: median 32%; loss if wrong: median RM 12,996.
- YES buildings with a single listing: 106 of 293.
- F6 without the same-council rule (1b): 690 YES in 288 buildings (with it: 705 in 293).

Top buildings (one row per building key; ranked by shrunk profit, F4):

| Building | Area | Listings | YES | Median base profit (RM) | Shrunk profit (RM) |
|---|---|---|---|---|---|
| Enggang Apartment | Puchong | 10 | 1 | 1,457 | 1,157 |
| Rista Villa Apartment | Puchong | 12 | 1 | 1,265 | 1,044 |
| The Wharf (Puchong) | Puchong | 19 | 1 | 931 | 826 |
| Desaria Villa | Puchong | 6 | 5 | 1,027 | 737 |
| Ridzuan Condominium | Bandar Sunway | 18 | 2 | 666 | 594 |
| Koi Tropika | Puchong | 5 | 1 | 835 | 582 |
| Casa Subang | Subang Jaya | 11 | 10 | 643 | 539 |
| Sri Baiduri Apartment | Ampang | 7 | 4 | 680 | 523 |
| Saville @ D'Lake, Puchong | Puchong | 4 | 2 | 716 | 477 |
| Koi Legian | Puchong | 3 | 1 | 788 | 473 |

## E3b Lease term and break-even per unit (added 13 Dec)

Break-even month = (furniture x 70% + RM 500 setup) / operating cash a month (base case, area-median income; deposit returned). Profit over a term = operating cash x months minus that money. No slow start and no noise.

| Units | Furniture (RM) | Operating cash a month, median (RM) | Break-even month: median / 75th / 90th pct | Repaid within 24 / 36 months | Profit over 24 / 36 / 48 / 60 months, median (RM) | In profit at 36 months |
|---|---|---|---|---|---|---|
| all YES (705) | 15,000 | 450 | 24 / 30 / 34 | 47% / 97% | -192 / 5,212 / 10,615 / 16,019 | 97% |
| all YES (705) | 25,000 | 450 | 40 / 50 / 55 | 9% / 39% | -7,192 / -1,788 / 3,615 / 9,019 | 39% |
| best 300 (300) | 15,000 | 589 | 19 / 20 / 22 | 100% / 100% | 3,147 / 10,221 / 17,295 / 24,368 | 100% |
| best 300 (300) | 25,000 | 589 | 31 / 33 / 36 | 20% / 89% | -3,853 / 3,221 / 10,295 / 17,368 | 89% |

Read: a 2-year lease the landlord does not renew repays the furniture in the best 300 only at the base cost; at RM 25,000 it needs about 3 years. Profit comes from the months after break-even, so the option to extend must be ours.

## D4 Rules of thumb vs the tool ("take it if market gross ≥ k × lease")

Published guides use 2.5-3x (Truvi: "at least 2.5 to 3 times your monthly rent ... Below 2x, you're very likely losing money"). 1.5x was our own assumption.

| Rule | Rule says take | of which tool YES | tool close call | tool NO | of the rule's picks, base-case loss |
|---|---|---|---|---|---|
| 1.5x | 3,765 | 705 | 258 | 2,802 | 64% |
| 2x | 1,628 | 650 | 203 | 775 | 25% |
| 2.5x | 770 | 366 | 100 | 304 | 2% |
| 3x | 361 | 139 | 42 | 180 | 1% |

Read: the rule's picks that lose money at the base case are the units a rule of thumb would wrongly lease. Units the tool takes but a rule skips show where the tool is less strict than the rule.

## D5 Sensitivities (share of YES per 100 listings)

| Case | YES per 100 | Close call per 100 |
|---|---|---|
| Base (median demand, asking lease × 0.90) | 5.2 | 1.9 |
| Top-quarter host (p75 demand) | 34.3 | 28.4 |
| Lease at 90th percentile (+15%) | 3.1 | 0.8 |
| Lease negotiated 15% below asking | 6.1 | 2.9 |
| Ramp-up: 60% of gross in months 1-3 | 4.1 | 3.0 |
| KL areas at the KL city median | 5.2 | 17.3 |
| Income rises with relative rent (^0.25; review A2) | 1.9 | 1.8 |
| Income rises with relative rent (^0.5; review A2) | 1.6 | 0.5 |
| Low-case gate (also profitable at the market's 25th percentile) | 0.0 | |

## G The decision tested against simple rules, in RM (10 Dec)

Each policy leases the units it picks (all policies obey the Petaling Jaya council rule, F7). Year-1 result = 12 months of operating cash minus 12 months of furniture used up (RM 15,000 over 36 months, 30% back at the end), over the same 4,000 simulated years per unit. 'Typical' = median year; 'average' includes the few very good years (the income spread has a long upper tail). 'Loses money' = chance the year is negative, averaged over the picked units. This is not an outcome test (no unit has run yet): it shows what each rule costs under the stated income assumption.

### G1 Our income assumption (a unit earns its market's median for its size)

| Policy | Units picked | Loses money in year 1 (avg chance) | Typical year-1 result a unit (RM) | Average year-1 result a unit (RM) |
|---|---|---|---|---|
| Screen: YES | 705 | 47% | 849 | 16,024 |
| Rule: income ≥ 3 × lease | 184 | 42% | 3,076 | 18,909 |
| Rule: income ≥ 2.5 × lease | 497 | 46% | 1,481 | 15,482 |
| Rule: income ≥ 2 × lease | 1,289 | 50% | -239 | 13,358 |
| Rule: income ≥ 1.5 × lease | 3,285 | 55% | -2,663 | 10,644 |
| Lease every listing | 12,752 | 69% | -10,298 | -16 |

### G2 Stress test: income × (relative rent)^0.25

| Policy | Units picked | Loses money in year 1 (avg chance) | Typical year-1 result a unit (RM) | Average year-1 result a unit (RM) |
|---|---|---|---|---|
| Screen: YES | 705 | 51% | -515 | 13,072 |
| Rule: income ≥ 3 × lease | 184 | 49% | 921 | 13,717 |
| Rule: income ≥ 2.5 × lease | 497 | 51% | -540 | 11,213 |
| Rule: income ≥ 2 × lease | 1,289 | 54% | -1,882 | 9,964 |
| Rule: income ≥ 1.5 × lease | 3,285 | 58% | -3,992 | 8,267 |
| Lease every listing | 12,752 | 69% | -10,218 | 267 |

### G2 Stress test: income × (relative rent)^0.5

| Policy | Units picked | Loses money in year 1 (avg chance) | Typical year-1 result a unit (RM) | Average year-1 result a unit (RM) |
|---|---|---|---|---|
| Screen: YES | 705 | 55% | -1,307 | 10,483 |
| Rule: income ≥ 3 × lease | 184 | 55% | -1,062 | 9,442 |
| Rule: income ≥ 2.5 × lease | 497 | 57% | -3,092 | 7,619 |
| Rule: income ≥ 2 × lease | 1,289 | 59% | -3,670 | 7,053 |
| Rule: income ≥ 1.5 × lease | 3,285 | 61% | -5,022 | 6,194 |
| Lease every listing | 12,752 | 70% | -9,989 | 834 |

F8 likely room lets (asking rent < 0.5 × building RM/sq ft × size): 41 listings; with F8b (same-building rent tests): 133 listings.

### G3 Policy comparison for the deck (our income assumption, G1 draws)

| Policy | Units picked | Typical year-1 result a unit (RM) | Average year-1 result a unit (RM) | Total = units × average (RM) | Picks that lose money at area-median income |
|---|---|---|---|---|---|
| Screen: YES | 705 | 849 | 16,024 | 11,297,178 | 0% |
| Rule: income ≥ 3 × lease | 184 | 3,076 | 18,909 | 3,479,332 | 1% |
| Rule: income ≥ 2.5 × lease | 497 | 1,481 | 15,482 | 7,694,796 | 3% |
| Rule: income ≥ 2 × lease | 1,289 | -239 | 13,358 | 17,218,376 | 31% |
| Lease every listing | 12,752 | -10,298 | -16 | -198,645 | 92% |

Loses money at area-median income = base-case profit a month below zero (median demand, base costs). The screen picks none by construction (its base-profit gate).

Value of the screen against the strictest published rule (3×): the rule also picks 45 units the screen rejects. Their typical year-1 result is RM 2,759 a unit with a 41% chance of a loss, against RM 849 and 47% for the screen's YES units. Under the stress test (beta 0.5): screen YES typical RM -1,307, the rule's extra picks RM -2,226.

## H Cost sensitivity (YES units; reports/cost_sensitivity.md)

| Case | YES units |
|---|---|
| 12 Dec base | 705 |
| revert cleaning | 349 |
| revert nights a stay (4 -> 2.5 nights) | 390 |
| revert utilities | 619 |
| revert internet | 694 |
| revert furniture resale | 423 |
| revert lease 10% below asking | 504 |
| revert all six at once | 35 |
| 3 nights a stay (sensitivity) | 521 |

## E4 Outlook (not a forecast)

- Rents paid (CPI 04110) since March 2023: +6.2%.
- Hotels prices (CPI 11201) since March 2023: +2.0%.
- Holiday centres & similar accommodation prices (CPI 11202) since March 2023: +3.5%.
- AirROI year-on-year revenue change, 11 markets that show it: Kajang Municipal Council +8%, Subang Jaya +4%, Subang Jaya City Council +29%, Petaling Jaya +8%, Selayang Municipal Council -10%, Sepang +2%, Shah Alam -4%, Banting +11%, Kuala Selangor -12%, Kuala Kubu Bharu +13%, Kuala Lumpur +7%.
- Regulation: national short-term rental guidelines not yet in force (Oct 2026); Selangor studying a 180-night cap; building bans lawful (Federal Court, 2020). See docs/ideation/arbitrage/costs.md.

Tool parameters written: tool/arbitrage_params.json (4,000 shared draws, sha256 c1654147a2d9...).
