# Stages D-E: the arbitrage decision and the deal screen

Listings screened: 13,592 (mudah.my, March 2023; rents raised ×1.062 to Oct 2026).
Bedroom factor (pooled over markets, revenue for that size / market average): 1BR 0.74, 2BR 1.00, 3BR 1.17, 4BR 1.78.
Gross demand: source AirROI, accessed Dec 2026 (derived figures only).
F1 bedroom factor: 4+ rooms capped at 1.78; factors forced to rise with rooms. Listings whose factor changed: 22.7%; median change for those: +2%.

## D4 Hand check (Cheras KL, 900 sq ft, lease RM 1,341, median gross RM 1,830, bedroom factor 1)

- Formula here: RM -1,059 a month; hand check in decisions.md: RM -1,059. Difference RM 0 (within RM 150). Break-even gross RM 3,518.

## F Pipeline fixes: YES count after each step (10 Dec)

| Step | Listings screened | YES | YES per 100 | YES buildings |
|---|---|---|---|---|
| Before the fixes (as in the 9 Dec deck) | 13,592 | 279 | 2.1 | 107 |
| + F1 bedroom factor | 13,592 | 215 | 1.6 | 74 |
| + F2 strata units only | 13,534 | 215 | 1.6 | 74 |
| + F3 place-name buildings capped | 13,534 | 215 | 1.6 | 74 |
| + F7 Petaling Jaya council rule and F8 likely room lets capped | 13,534 | 37 | 0.3 | 25 |

F2 property types: kept Apartment 3,771, Condominium 5,542, Duplex 58, Flat 502, Service Residence 3,501, Studio 130, Townhouse Condo 30; dropped Others 58.
F3 listings with a place name as building: 20.

Monte Carlo stability: 4,000 vs 10,000 draws change 0.00% of verdicts (under the 1% limit).

## E1 Verdicts (YES / close call / NO per 100 listings)

- **All listings: 0.3 / 0.2 / 99.5** (37 YES of 13,534).
- Median base-case profit: RM -1,218 a month; share with base profit ≥ 0: 1.8%.
- Median break-even gross sits at the 75% point of its market (a unit must earn more than 75% of local Airbnbs to break even).

| Group | Listings | YES / close / NO per 100 | Median base profit (RM) | Median break-even percentile |
|---|---|---|---|---|
| Cheras (KL) | 1,008 | 0.1 / 0.3 / 99.6 | -985 | 70% |
| Cheras (Selangor) | 411 | 0.0 / 0.0 / 100.0 | -915 | 69% |
| Kajang | 685 | 0.0 / 0.0 / 100.0 | -1,308 | 83% |
| Rule: 1 exact name | 6,258 | 0.5 / 0.1 / 99.4 | -1,166 | 76% |
| Rule: 1b same city council (hand-checked) | 928 | 0.1 / 0.0 / 99.9 | -1,215 | 71% |
| Rule: 2 nearest town <= 8 km | 941 | 0.5 / 0.5 / 98.9 | -990 | 74% |
| Rule: 4 estimated (Stage C) | 109 | 0.0 / 0.0 / 100.0 | -777 | 67% |
| Rule: KL city average | 5,298 | 0.0 / 0.4 / 99.6 | -1,362 | 74% |

By market (own market page only, 100+ listings):

| Market | Listings | YES / close / NO per 100 | Median lease (RM) | Median max lease at median demand (RM) |
|---|---|---|---|---|
| Ampang (Kuala Lumpur) | 216 | 0.0 / 0.0 / 100.0 | 1,699 | 299 |
| Ampang Jaya (Selangor) | 256 | 0.0 / 1.6 / 98.4 | 1,274 | 457 |
| Bandar Baru Bangi (Selangor) | 142 | 0.0 / 0.0 / 100.0 | 1,274 | 195 |
| Batu Caves (Selangor) | 258 | 0.8 / 0.0 / 99.2 | 1,327 | 442 |
| Cheras (Kuala Lumpur) | 1,008 | 0.1 / 0.3 / 99.6 | 1,540 | 501 |
| Cheras (Selangor) | 480 | 0.4 / 0.0 / 99.6 | 1,274 | 359 |
| Cyberjaya (Selangor) | 661 | 0.0 / 0.0 / 100.0 | 1,381 | -114 |
| Kajang (Selangor) | 685 | 0.0 / 0.0 / 100.0 | 1,168 | -141 |
| Klang (Selangor) | 296 | 0.0 / 0.0 / 100.0 | 1,407 | 417 |
| Petaling Jaya (Selangor) | 1,026 | 0.1 / 0.0 / 99.9 | 1,434 | 903 |
| Puchong (Selangor) | 616 | 2.1 / 0.0 / 97.9 | 1,274 | 130 |
| Rawang (Selangor) | 111 | 8.1 / 0.0 / 91.9 | 850 | 527 |
| Semenyih (Selangor) | 212 | 0.0 / 0.0 / 100.0 | 956 | -309 |
| Seri Kembangan (Selangor) | 575 | 0.0 / 0.5 / 99.5 | 1,221 | 547 |
| Shah Alam (Selangor) | 1,059 | 0.0 / 0.0 / 100.0 | 1,487 | 375 |
| Subang Jaya (Selangor) | 304 | 3.0 / 0.0 / 97.0 | 1,593 | 709 |

**Planned finding: under 5% of listings pass (0.3%).** At today's asking rents an average Airbnb does not cover the lease and running costs. The tool's value is saying NO and setting the maximum lease we would sign; the pilot is sized on this rate.

## E2 Maximum lease we would sign (break-even, base costs), by market and bedrooms

Median demand = an average host; top quarter = if we run like a top-25% host (sensitivity, not the base).

| Market | Bedrooms | Listings | Median asking lease (RM) | Max lease, median demand | Max lease, top-quarter demand |
|---|---|---|---|---|---|
| Ampang (Kuala Lumpur) | 2BR | 57 | 1,911 | 275 | 1,132 |
| Ampang (Kuala Lumpur) | 3BR | 107 | 1,381 | 299 | 1,174 |
| Ampang Jaya (Selangor) | 3BR | 174 | 1,274 | 457 | 1,224 |
| Bandar Baru Bangi (Selangor) | 3BR | 114 | 1,274 | 195 | 1,075 |
| Batu Caves (Selangor) | 3BR | 213 | 1,327 | 442 | 1,386 |
| Cheras (Kuala Lumpur) | 1BR | 58 | 1,487 | -162 | 410 |
| Cheras (Kuala Lumpur) | 2BR | 212 | 1,540 | 501 | 1,614 |
| Cheras (Kuala Lumpur) | 3BR | 652 | 1,487 | 501 | 1,614 |
| Cheras (Kuala Lumpur) | 4BR | 86 | 2,044 | 1,172 | 2,831 |
| Cheras (Selangor) | 2BR | 53 | 1,381 | 359 | 1,330 |
| Cheras (Selangor) | 3BR | 320 | 1,062 | 359 | 1,330 |
| Cheras (Selangor) | 4BR | 64 | 1,699 | 961 | 2,409 |
| Cyberjaya (Selangor) | 1BR | 229 | 1,168 | -318 | 157 |
| Cyberjaya (Selangor) | 2BR | 120 | 1,593 | -114 | 536 |
| Cyberjaya (Selangor) | 3BR | 285 | 1,592 | -114 | 536 |
| Kajang (Selangor) | 2BR | 132 | 1,062 | -164 | 496 |
| Kajang (Selangor) | 3BR | 502 | 1,168 | -141 | 541 |
| Klang (Selangor) | 3BR | 236 | 1,381 | 417 | 1,631 |
| Petaling Jaya (Selangor) | 1BR | 212 | 1,381 | -100 | 685 |
| Petaling Jaya (Selangor) | 2BR | 129 | 2,018 | 418 | 1,734 |
| Petaling Jaya (Selangor) | 3BR | 619 | 1,274 | 903 | 2,715 |
| Petaling Jaya (Selangor) | 4BR | 66 | 2,124 | 957 | 2,826 |
| Puchong (Selangor) | 2BR | 74 | 1,381 | 130 | 1,044 |
| Puchong (Selangor) | 3BR | 498 | 1,221 | 130 | 1,044 |
| Rawang (Selangor) | 3BR | 105 | 850 | 527 | 2,539 |
| Semenyih (Selangor) | 3BR | 176 | 956 | -309 | 213 |
| Sepang (Selangor) | 3BR | 63 | 1,327 | 117 | 1,170 |
| Seri Kembangan (Selangor) | 1BR | 88 | 1,115 | -66 | 509 |
| Seri Kembangan (Selangor) | 2BR | 51 | 1,593 | -66 | 509 |
| Seri Kembangan (Selangor) | 3BR | 392 | 1,168 | 547 | 1,564 |
| Shah Alam (Selangor) | 1BR | 197 | 1,274 | -320 | 192 |
| Shah Alam (Selangor) | 2BR | 271 | 1,805 | 9 | 829 |
| Shah Alam (Selangor) | 3BR | 570 | 1,381 | 375 | 1,538 |
| Subang Jaya (Selangor) | 1BR | 53 | 1,487 | 326 | 1,355 |
| Subang Jaya (Selangor) | 2BR | 55 | 1,593 | 590 | 1,846 |
| Subang Jaya (Selangor) | 3BR | 151 | 1,434 | 709 | 2,068 |

## E3 YES units

- 37 listings in 25 buildings. Base profit: median RM 155 a month (10th-90th RM 37-575).
- Months to repay furnishing (RM 15,000) at base: median 26.
- Chance of payback within 12 months: median 35%; loss if wrong: median RM 13,538.
- YES buildings with a single listing: 6 of 25.
- F6 without the same-council rule (1b): 36 YES in 24 buildings (with it: 37 in 25).

Top buildings (one row per building key; ranked by shrunk profit, F4):

| Building | Area | Listings | YES | Median base profit (RM) | Shrunk profit (RM) |
|---|---|---|---|---|---|
| Enggang Apartment | Puchong | 10 | 1 | 968 | 781 |
| Rista Villa Apartment | Puchong | 12 | 1 | 756 | 636 |
| Suriamas | Bandar Sunway | 9 | 1 | 741 | 594 |
| Desaria Villa | Puchong | 6 | 5 | 490 | 379 |
| The Wharf (Puchong) | Puchong | 19 | 1 | 384 | 353 |
| Koi Tropika | Puchong | 5 | 1 | 278 | 232 |
| Koi Legian | Puchong | 3 | 1 | 225 | 190 |
| Camellia Residence | Bandar Sungai Long | 1 | 1 | 271 | 184 |
| Prima Selayang | Batu Caves | 5 | 1 | 199 | 183 |
| Batu Caves Centerpoint | Batu Caves | 1 | 1 | 200 | 166 |

## D4 Rules of thumb vs the tool ("take it if market gross ≥ k × lease")

Published guides use 2.5-3x (Truvi: "at least 2.5 to 3 times your monthly rent ... Below 2x, you're very likely losing money"). 1.5x was our own assumption.

| Rule | Rule says take | of which tool YES | tool close call | tool NO | of the rule's picks, base-case loss |
|---|---|---|---|---|---|
| 1.5x | 3,765 | 37 | 30 | 3,698 | 94% |
| 2x | 1,628 | 37 | 30 | 1,561 | 85% |
| 2.5x | 770 | 26 | 30 | 714 | 70% |
| 3x | 361 | 19 | 24 | 318 | 40% |

Read: the rule's picks that lose money at the base case are the units a rule of thumb would wrongly lease. Units the tool takes but a rule skips show where the tool is less strict than the rule.

## D5 Sensitivities (share of YES per 100 listings)

| Case | YES per 100 | Close call per 100 |
|---|---|---|
| Base (median demand, asking lease × 0.95-1.00) | 0.3 | 0.2 |
| Top-quarter host (p75 demand) | 19.8 | 18.0 |
| Lease at 90th percentile (+15%) | 0.1 | 0.2 |
| Lease negotiated 15% below asking | 0.5 | 0.5 |
| Ramp-up: 60% of gross in months 1-3 | 0.3 | 0.2 |
| KL areas at the KL city median | 0.3 | 5.1 |
| Income rises with relative rent (^0.25; review A2) | 0.1 | 0.0 |
| Income rises with relative rent (^0.5; review A2) | 0.1 | 0.0 |
| Low-case gate (also profitable at the market's 25th percentile) | 0.0 | |

## G The decision tested against simple rules, in RM (10 Dec)

Each policy leases the units it picks (all policies obey the Petaling Jaya council rule, F7). Year-1 result = 12 months of operating cash minus 12 months of furniture used up (RM 15,000 over 36 months), over the same 4,000 simulated years per unit. 'Typical' = median year; 'average' includes the few very good years (the income spread has a long upper tail). 'Loses money' = chance the year is negative, averaged over the picked units. This is not an outcome test (no unit has run yet): it shows what each rule costs under the stated income assumption.

### G1 Our income assumption (a unit earns its market's median for its size)

| Policy | Units picked | Loses money in year 1 (avg chance) | Typical year-1 result a unit (RM) | Average year-1 result a unit (RM) |
|---|---|---|---|---|
| Screen: YES | 37 | 49% | -239 | 19,444 |
| Rule: income ≥ 3 × lease | 184 | 57% | -3,609 | 9,473 |
| Rule: income ≥ 2.5 × lease | 497 | 62% | -5,221 | 5,908 |
| Rule: income ≥ 2 × lease | 1,289 | 65% | -6,533 | 4,094 |
| Rule: income ≥ 1.5 × lease | 3,285 | 69% | -8,961 | 1,555 |
| Lease every listing | 12,752 | 79% | -16,418 | -8,601 |

### G2 Stress test: income × (relative rent)^0.25

| Policy | Units picked | Loses money in year 1 (avg chance) | Typical year-1 result a unit (RM) | Average year-1 result a unit (RM) |
|---|---|---|---|---|
| Screen: YES | 37 | 53% | -2,547 | 15,407 |
| Rule: income ≥ 3 × lease | 184 | 63% | -5,910 | 5,331 |
| Rule: income ≥ 2.5 × lease | 497 | 67% | -7,206 | 2,557 |
| Rule: income ≥ 2 × lease | 1,289 | 69% | -8,393 | 1,389 |
| Rule: income ≥ 1.5 × lease | 3,285 | 72% | -10,376 | -374 |
| Lease every listing | 12,752 | 79% | -16,227 | -8,370 |

### G2 Stress test: income × (relative rent)^0.5

| Policy | Units picked | Loses money in year 1 (avg chance) | Typical year-1 result a unit (RM) | Average year-1 result a unit (RM) |
|---|---|---|---|---|
| Screen: YES | 37 | 57% | -4,656 | 11,900 |
| Rule: income ≥ 3 × lease | 184 | 69% | -7,702 | 1,921 |
| Rule: income ≥ 2.5 × lease | 497 | 72% | -8,788 | -260 |
| Rule: income ≥ 2 × lease | 1,289 | 73% | -9,813 | -928 |
| Rule: income ≥ 1.5 × lease | 3,285 | 74% | -11,274 | -2,056 |
| Lease every listing | 12,752 | 79% | -16,027 | -7,907 |

F8 likely room lets (asking rent < 0.5 × building RM/sq ft × size): 41 listings.

Value of the screen against the strictest published rule (3×): the rule also picks 165 units the screen rejects. Their typical year-1 result is RM -3,947 a unit with a 58% chance of a loss, against RM -239 and 49% for the screen's YES units. Under the stress test (beta 0.5): screen YES typical RM -4,656, the rule's extra picks RM -7,887.

## E4 Outlook (not a forecast)

- Rents paid (CPI 04110) since March 2023: +6.2%.
- Hotels prices (CPI 11201) since March 2023: +2.0%.
- Holiday centres & similar accommodation prices (CPI 11202) since March 2023: +3.5%.
- AirROI year-on-year revenue change, 11 markets that show it: Kajang Municipal Council +8%, Subang Jaya +4%, Subang Jaya City Council +29%, Petaling Jaya +8%, Selayang Municipal Council -10%, Sepang +2%, Shah Alam -4%, Banting +11%, Kuala Selangor -12%, Kuala Kubu Bharu +13%, Kuala Lumpur +7%.
- Regulation: national short-term rental guidelines not yet in force (Oct 2026); Selangor studying a 180-night cap; building bans lawful (Federal Court, 2020). See docs/ideation/arbitrage/costs.md.

Tool parameters written: tool/arbitrage_params.json (4,000 shared draws, sha256 f14dd270dcae...).
