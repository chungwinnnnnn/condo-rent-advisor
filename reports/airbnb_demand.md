# Stage C: Airbnb demand by market

Data: 27 AirROI markets (source: AirROI, accessed Dec 2026). Target: the median monthly revenue of an active listing. The KL city market (18,000+ listings, the whole city) is kept out of training and used as a check.

## C1 Spread within a market (pooled over markets)

- 25th percentile = 0.45 × median; 75th = 1.94 × median; 90th = 3.45 × median.
- Slowest calendar month (pooled): 04 at 0.75 × the average month; busiest: 07 at 1.26 ×.

## C2-C3 Leave-one-out test (each market predicted from all the others)

Markets: 26 without the KL city row; 27 with it. M2 needs our own rent data for the market, so it is tested on the 21 markets that have listings in our data (rules and M1 are shown on the same subset for a fair comparison).

| Method | All markets, no KL city: MAE / median error (RM a month) | With KL city | Subset with rent data |
|---|---|---|---|
| R0 average of the other markets (rule) | 346 / 243 | 366 / 237 | 291 / 216 |
| R1 nearest other market (rule) | 364 / 190 | 406 / 229 | 252 / 150 |
| M1 simple regression: km to KLCC | 343 / 200 | 358 / 202 | 276 / 221 |
| M1b simple regression: log km to KLCC | 350 / 257 | 352 / 232 | 284 / 233 |
| M2 multiple: km to KLCC + rent per sq ft | n/a | n/a | 278 / 165 |

M1b fitted on all 26 markets: median revenue falls 6% each time the distance to KLCC doubles (R² 0.04, p = 0.303).
M2 on 21 markets: rent per sq ft coefficient -0.17 (p = 0.38); km coefficient -0.0085 (p = 0.06); R² 0.18.

**Chosen for the screen:** R0 average of the other markets (rule) (leave-one-out MAE RM 346 a month). No model beats the better rule by 5% or more (best model RM 343). Finding: across these markets, distance from the city centre and long-term rents do not predict Airbnb income well; the simple rule is used, and that is stated as a limit.

Check on the KL city row (left out): M1b predicts RM 2,105 a month at 0.0 km; the city-wide median is RM 2,440. Read: the city figure averages 18,000 listings across all of KL, so it is not a point at the centre; it is used only as a ceiling for KL areas.

## C4 Demand used for each of our areas

| Demand source | Areas | Listings | Median base demand (RM a month) |
|---|---|---|---|
| estimated: average of the other markets | 6 | 112 | 1,622 |
| estimated: average of the other markets (KL city median as a ceiling) | 57 | 5,312 | 1,622 |
| market page | 59 | 8,168 | 1,595 |

Estimated areas use RM 1,622 a month (average of the 26 non-city markets); KL areas keep the KL city median (RM 2,440) as a sensitivity in Stage D.
- Cheras (Kuala Lumpur, 1,011 listings): base RM 1,830 a month [market page]
- Cheras (Selangor, 415 listings): base RM 1,690 a month [market page]
- Kajang (Selangor, 688 listings): base RM 1,490 a month [market page]
