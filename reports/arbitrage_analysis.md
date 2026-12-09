# Stages D-E: the arbitrage decision and the deal screen

Listings screened: 13,592 (mudah.my, March 2023; rents raised ×1.062 to Oct 2026).
Bedroom factor (pooled over markets, revenue for that size / market average): 1BR 0.74, 2BR 1.00, 3BR 1.17, 4BR 1.78.
Gross demand: source AirROI, accessed Dec 2026 (derived figures only).

## D4 Hand check (Cheras KL, 900 sq ft, lease RM 1,341, median gross RM 1,830, bedroom factor 1)

- Formula here: RM -1,059 a month; hand check in decisions.md: RM -1,059. Difference RM 0 (within RM 150). Break-even gross RM 3,518.

Monte Carlo stability: 4,000 vs 10,000 draws change 4.62% of verdicts (OVER the 1% limit; 10,000 draws used).

## E1 Verdicts (YES / close call / NO per 100 listings)

- **All listings: 2.1 / 39.7 / 58.3** (279 YES of 13,592).
- Median base-case profit: RM -1,218 a month; share with base profit ≥ 0: 2.3%.
- Median break-even gross sits at the 75% point of its market (a unit must earn more than 75% of local Airbnbs to break even).

| Group | Listings | YES / close / NO per 100 | Median base profit (RM) | Median break-even percentile |
|---|---|---|---|---|
| Cheras (KL) | 1,011 | 0.4 / 56.7 / 42.9 | -1,013 | 70% |
| Cheras (Selangor) | 415 | 0.0 / 33.7 / 66.3 | -899 | 70% |
| Kajang | 688 | 0.0 / 3.9 / 96.1 | -1,289 | 83% |
| Rule: 1 exact name | 6,291 | 2.1 / 26.0 / 71.8 | -1,164 | 77% |
| Rule: 1b same city council (hand-checked) | 930 | 15.1 / 44.2 / 40.8 | -1,162 | 71% |
| Rule: 2 nearest town <= 8 km | 947 | 0.6 / 19.2 / 80.1 | -976 | 74% |
| Rule: 4 estimated (Stage C) | 112 | 0.0 / 75.9 / 24.1 | -736 | 67% |
| Rule: KL city average | 5,312 | 0.0 / 58.0 / 42.0 | -1,362 | 74% |

By market (own market page only, 100+ listings):

| Market | Listings | YES / close / NO per 100 | Median lease (RM) | Median max lease at median demand (RM) |
|---|---|---|---|---|
| Ampang (Kuala Lumpur) | 216 | 0.0 / 1.4 / 98.6 | 1,699 | 299 |
| Ampang Jaya (Selangor) | 257 | 0.0 / 2.3 / 97.7 | 1,274 | 457 |
| Bandar Baru Bangi (Selangor) | 143 | 0.0 / 3.5 / 96.5 | 1,274 | 195 |
| Batu Caves (Selangor) | 262 | 0.8 / 5.0 / 94.3 | 1,327 | 442 |
| Cheras (Kuala Lumpur) | 1,011 | 0.4 / 56.7 / 42.9 | 1,540 | 474 |
| Cheras (Selangor) | 484 | 0.4 / 38.0 / 61.6 | 1,274 | 322 |
| Cyberjaya (Selangor) | 661 | 0.0 / 1.2 / 98.8 | 1,381 | -168 |
| Kajang (Selangor) | 688 | 0.0 / 3.9 / 96.1 | 1,168 | -141 |
| Klang (Selangor) | 298 | 0.3 / 8.1 / 91.6 | 1,381 | 217 |
| Petaling Jaya (Selangor) | 1,029 | 20.5 / 57.1 / 22.4 | 1,434 | 903 |
| Puchong (Selangor) | 619 | 4.0 / 0.0 / 96.0 | 1,274 | 129 |
| Rawang (Selangor) | 111 | 21.6 / 73.9 / 4.5 | 850 | 593 |
| Semenyih (Selangor) | 217 | 0.0 / 0.0 / 100.0 | 956 | -309 |
| Sepang (Selangor) | 100 | 0.0 / 21.0 / 79.0 | 1,327 | 117 |
| Seri Kembangan (Selangor) | 580 | 0.0 / 8.6 / 91.4 | 1,221 | 547 |
| Shah Alam (Selangor) | 1,063 | 0.0 / 37.5 / 62.5 | 1,487 | 375 |
| Subang Jaya (Selangor) | 304 | 3.0 / 76.0 / 21.1 | 1,593 | 709 |

**Planned finding: under 5% of listings pass (2.1%).** At today's asking rents an average Airbnb does not cover the lease and running costs. The tool's value is saying NO and setting the maximum lease we would sign; the pilot is sized on this rate.

## E2 Maximum lease we would sign (break-even, base costs), by market and bedrooms

Median demand = an average host; top quarter = if we run like a top-25% host (sensitivity, not the base).

| Market | Bedrooms | Listings | Median asking lease (RM) | Max lease, median demand | Max lease, top-quarter demand |
|---|---|---|---|---|---|
| Ampang (Kuala Lumpur) | 2BR | 57 | 1,911 | 275 | 1,132 |
| Ampang (Kuala Lumpur) | 3BR | 107 | 1,381 | 299 | 1,174 |
| Ampang Jaya (Selangor) | 3BR | 174 | 1,274 | 457 | 1,224 |
| Bandar Baru Bangi (Selangor) | 3BR | 115 | 1,273 | 195 | 1,075 |
| Batu Caves (Selangor) | 3BR | 216 | 1,301 | 442 | 1,386 |
| Cheras (Kuala Lumpur) | 1BR | 59 | 1,487 | -162 | 410 |
| Cheras (Kuala Lumpur) | 2BR | 213 | 1,540 | 529 | 1,664 |
| Cheras (Kuala Lumpur) | 3BR | 652 | 1,487 | 474 | 1,564 |
| Cheras (Kuala Lumpur) | 4BR | 87 | 2,018 | 1,172 | 2,831 |
| Cheras (Selangor) | 2BR | 53 | 1,381 | 396 | 1,396 |
| Cheras (Selangor) | 3BR | 322 | 1,062 | 322 | 1,264 |
| Cheras (Selangor) | 4BR | 66 | 1,699 | 961 | 2,409 |
| Cyberjaya (Selangor) | 1BR | 229 | 1,168 | -318 | 157 |
| Cyberjaya (Selangor) | 2BR | 120 | 1,593 | -61 | 636 |
| Cyberjaya (Selangor) | 3BR | 285 | 1,592 | -168 | 436 |
| Kajang (Selangor) | 2BR | 132 | 1,062 | -206 | 413 |
| Kajang (Selangor) | 3BR | 505 | 1,168 | -141 | 541 |
| Klang (Selangor) | 3BR | 238 | 1,381 | 217 | 1,242 |
| Petaling Jaya (Selangor) | 1BR | 212 | 1,381 | -100 | 685 |
| Petaling Jaya (Selangor) | 2BR | 130 | 2,018 | 418 | 1,734 |
| Petaling Jaya (Selangor) | 3BR | 620 | 1,274 | 903 | 2,715 |
| Petaling Jaya (Selangor) | 4BR | 67 | 2,124 | 2,407 | 5,761 |
| Puchong (Selangor) | 2BR | 74 | 1,381 | 36 | 865 |
| Puchong (Selangor) | 3BR | 499 | 1,221 | 129 | 1,043 |
| Rawang (Selangor) | 3BR | 105 | 850 | 593 | 2,700 |
| Semenyih (Selangor) | 3BR | 177 | 956 | -309 | 213 |
| Sepang (Selangor) | 3BR | 63 | 1,327 | 117 | 1,170 |
| Seri Kembangan (Selangor) | 1BR | 88 | 1,115 | 33 | 681 |
| Seri Kembangan (Selangor) | 2BR | 53 | 1,487 | -166 | 338 |
| Seri Kembangan (Selangor) | 3BR | 394 | 1,168 | 547 | 1,564 |
| Shah Alam (Selangor) | 1BR | 198 | 1,274 | -320 | 192 |
| Shah Alam (Selangor) | 2BR | 271 | 1,805 | 9 | 829 |
| Shah Alam (Selangor) | 3BR | 571 | 1,381 | 375 | 1,538 |
| Subang Jaya (Selangor) | 1BR | 53 | 1,487 | 326 | 1,355 |
| Subang Jaya (Selangor) | 2BR | 55 | 1,593 | 590 | 1,846 |
| Subang Jaya (Selangor) | 3BR | 151 | 1,434 | 709 | 2,068 |

## E3 YES units

- 279 listings in 110 buildings. Base profit: median RM 159 a month (10th-90th RM 9-1,196).
- Months to repay furnishing (RM 15,000) at base: median 26.
- Chance of payback within 12 months: median 34%; loss if wrong: median RM 13,021.

Top buildings by YES count:

| Building | Area | YES | Median base profit (RM) |
|---|---|---|---|
| Flora Damansara | Damansara Perdana | 23.0 | 106 |
| The Zizz | Damansara Damai | 13.0 | 654 |
| saujana apartment | Damansara Damai | 13.0 | 54 |
| Desa Mentari | Petaling Jaya | 13.0 | 53 |
| Pangsapuri Sri Meranti | Bandar Sri Damansara | 10.0 | 159 |
| Apartment Harmoni | Damansara Damai | 9.0 | 265 |
| Apartment Lestari (Damansara Damai) | Damansara Damai | 9.0 | 159 |
| Harmoni Apartment | Damansara Damai | 8.0 | 356 |
| Apartment Permai (Damansara Damai) | Damansara Damai | 7.0 | 106 |
| Lestari Apartment | Petaling Jaya | 6.0 | 319 |

## D4 Rule of thumb vs the tool ("take it if market gross ≥ 1.5 × lease")

| | Tool YES | Tool close call | Tool NO |
|---|---|---|---|
| Rule says take | 279 | 2,434 | 1,070 |
| Rule says skip | 0 | 2,961 | 6,848 |

Read: with a 15.5% host fee and cleaning per stay, 1.5 × lease is not enough; the tool's break-even is higher.

## D5 Sensitivities (share of YES per 100 listings)

| Case | YES per 100 | Close call per 100 |
|---|---|---|
| Base (median demand, asking lease × 0.95-1.00) | 2.1 | 39.7 |
| Top-quarter host (p75 demand) | 23.5 | 67.5 |
| Lease at 90th percentile (+15%) | 1.1 | 33.3 |
| Lease negotiated 15% below asking | 3.0 | 45.0 |
| Ramp-up: 60% of gross in months 1-3 | 2.0 | 24.0 |
| KL areas at the KL city median | 2.1 | 53.4 |
| Low-case gate (also profitable at the market's 25th percentile) | 0.1 | |

## E4 Outlook (not a forecast)

- Rents paid (CPI 04110) since March 2023: +6.2%.
- Hotels prices (CPI 11201) since March 2023: +2.0%.
- Holiday centres & similar accommodation prices (CPI 11202) since March 2023: +3.5%.
- AirROI year-on-year revenue change, 11 markets that show it: Kajang Municipal Council +8%, Subang Jaya +4%, Subang Jaya City Council +29%, Petaling Jaya +8%, Selayang Municipal Council -10%, Sepang +2%, Shah Alam -4%, Banting +11%, Kuala Selangor -12%, Kuala Kubu Bharu +13%, Kuala Lumpur +7%.
- Regulation: national short-term rental guidelines not yet in force (Oct 2026); Selangor studying a 180-night cap; building bans lawful (Federal Court, 2020). See docs/ideation/arbitrage/costs.md.

Tool parameters written: tool/arbitrage_params.json (10,000 shared draws, sha256 f5ae50e1c129...).
