# Secondary data: Airbnb demand by market (AirROI) and area-to-market map

Source: AirROI market pages, read one at a time on 9 Dec 2026 (private educational use; copies not committed).
Figures shown here are derived or headline figures, cited "source: AirROI, accessed Dec 2026".

## S1 Pages read

- Pages read: 29; usable: 27; no page: Kuala Lumpur (old ranking page), Ampang
- Pages read in full (not cut off): 22 of 27; the rest were cut off and only figures from the page text were kept.
- Data windows: {'October 31, 2026': 26, 'September 30, 2026': 1}
- Markets in the table: 27 (23 towns, 3 councils, 1 city); Selangor 24, Kuala Lumpur 3

## S2 Checks on the copied figures

- Percentiles in order (25th < median < 75th < 90th): 27 of 27
- Booked nights a year (annual revenue / nightly rate): 36 to 94, median 68.
- Open days a year implied by occupancy (booked nights / occupancy): 206 to 389, median 257. Outside 60-366 days: Kuala Kubu Bharu (389).
  Reading: the annual figure is per listing over the days it was active, not 365 nights x occupancy. This is why the plan uses the reported revenue, not nightly rate x occupancy x 365.
- Average month in the 12-month table / (annual revenue / 12): 1.45 to 2.11, median 1.60.
  The monthly table averages only listings active in that month, so it runs above annual / 12. Base case therefore uses the monthly percentiles (same basis as the monthly table), not annual / 12.
- Slow month as a share of the average month: 42% to 85%, median 69%.
- Listings showing a permit: 0% on every page (no permit data in this market yet).
- Entire-home share: 35% to 100% (lowest: Semenyih; private rooms pull its averages down).
- Blind re-copy of 5 markets (chosen with seed 42): largest difference per market Puchong 0.0%, Cyberjaya 0.0%, Selayang Municipal Council 0.0%, Kuala Kubu Bharu 0.0%, Cheras 0.0%. Matching within 1%: 5 of 5.
- KL city market vs other published KL figures (occupancy %, nightly rate RM):
  AirROI: 34%, RM 324; Airbtics: 56.0%, RM 220.0; bnbcalc (header cards): 47.0%, RM 262.0; bnbcalc (summary text): 33.0%, RM 295.0; AirDNA: n/a%, RM n/a
- Listings whose state label differs from their area's place: 39 (8 area labels); moved to the area's own state.

## S3 Area-to-market map

Rules, in order: (1) the area has its own market page; (1b) the area is a suburb inside a city council that has its own page (Petaling Jaya, Shah Alam; hand-checked list); (2) nearest town market within 8 km in the same state; (3) nearest council market within 8 km; (4) otherwise estimated by Stage C. KL areas without their own page use the KL city market, labelled "city average".

| Rule | Areas | Listings | Share of listings |
|---|---|---|---|
| 1 exact name | 19 | 6,291 | 46% |
| 1b same city council (hand-checked) | 17 | 930 | 7% |
| 2 nearest town <= 8 km | 23 | 947 | 7% |
| 4 estimated (Stage C) | 6 | 112 | 1% |
| KL city average | 57 | 5,312 | 39% |
| **All** | 122 | 13,592 | 100% |

## S4 Cheras and Kajang (rule 9), and the 30 busiest areas for a hand check

- Cheras: Cheras (Kuala Lumpur, 1,011 listings) -> Cheras [1 exact name, 0.0 km]; Cheras (Selangor, 415 listings) -> Cheras [1 exact name, 0.0 km]; Bandar Mahkota Cheras (Selangor, 42 listings) -> Cheras [2 nearest town <= 8 km, 3.5 km]
- Kajang: Kajang (Selangor, 688 listings) -> Kajang [1 exact name, 0.0 km]

| Area | Region | Listings | Market | Rule | km to market | km to KLCC |
|---|---|---|---|---|---|---|
| Cheras | Kuala Lumpur | 1,011 | Cheras | 1 exact name | 0.0 | 7.1 |
| Shah Alam | Selangor | 707 | Shah Alam | 1 exact name | 0.0 | 23.4 |
| Kajang | Selangor | 688 | Kajang | 1 exact name | 0.0 | 20.1 |
| Setapak | Kuala Lumpur | 633 | Kuala Lumpur | KL city average | 4.4 | 4.4 |
| Cyberjaya | Selangor | 608 | Cyberjaya | 1 exact name | 0.0 | 26.0 |
| Puchong | Selangor | 596 | Puchong | 1 exact name | 0.0 | 17.3 |
| Seri Kembangan | Selangor | 523 | Seri Kembangan | 1 exact name | 0.0 | 13.8 |
| Sentul | Kuala Lumpur | 466 | Kuala Lumpur | KL city average | 3.7 | 3.7 |
| Petaling Jaya | Selangor | 455 | Petaling Jaya | 1 exact name | 0.0 | 9.9 |
| Kepong | Kuala Lumpur | 434 | Kuala Lumpur | KL city average | 10.6 | 10.6 |
| Cheras | Selangor | 415 | Cheras | 1 exact name | 0.0 | 11.0 |
| Bukit Jalil | Kuala Lumpur | 357 | Kuala Lumpur | KL city average | 12.1 | 12.1 |
| Wangsa Maju | Kuala Lumpur | 308 | Kuala Lumpur | KL city average | 5.8 | 5.8 |
| Ampang | Selangor | 254 | Ampang Jaya | 2 nearest town <= 8 km | 0.0 | 5.5 |
| Klang | Selangor | 235 | Klang | 1 exact name | 0.0 | 32.2 |
| Old Klang Road | Kuala Lumpur | 234 | Kuala Lumpur | KL city average | 7.7 | 7.7 |
| Semenyih | Selangor | 217 | Semenyih | 1 exact name | 0.0 | 27.8 |
| Ampang | Kuala Lumpur | 216 | Ampang | 1 exact name | 0.0 | 2.7 |
| Keramat | Kuala Lumpur | 204 | Kuala Lumpur | KL city average | 2.4 | 2.4 |
| Taman Desa | Kuala Lumpur | 203 | Kuala Lumpur | KL city average | 6.8 | 6.8 |
| Subang Jaya | Selangor | 198 | Subang Jaya | 1 exact name | 0.0 | 18.6 |
| Mont Kiara | Kuala Lumpur | 192 | Kuala Lumpur | KL city average | 6.7 | 6.7 |
| KLCC | Kuala Lumpur | 184 | Kuala Lumpur | KL city average | 0.2 | 0.2 |
| Setia Alam | Selangor | 180 | Shah Alam | 1b same city council (hand-checked) | 7.3 | 28.3 |
| KL City | Kuala Lumpur | 179 | Kuala Lumpur | KL city average | 11.9 | 11.9 |
| Damansara Perdana | Selangor | 174 | Petaling Jaya | 1b same city council (hand-checked) | 9.1 | 11.9 |
| Damansara Damai | Selangor | 149 | Petaling Jaya | 1b same city council (hand-checked) | 12.6 | 14.0 |
| Jalan Ipoh | Kuala Lumpur | 146 | Kuala Lumpur | KL city average | 4.9 | 4.9 |
| Bangi | Selangor | 143 | Bandar Baru Bangi | 2 nearest town <= 8 km | 6.6 | 29.4 |
| Batu Caves | Selangor | 132 | Batu Caves | 1 exact name | 0.0 | 9.5 |

The 30 busiest areas hold 10,441 of 13,592 listings (77%).

## Headline figures quoted (source: AirROI, accessed Dec 2026)

| Market | Median month (RM) | 25th-75th (RM) | Occupancy | Nightly rate (RM) |
|---|---|---|---|---|
| Cheras (Selangor) | 1,690 | 737-3,030 | 34% | 194 |
| Cheras (Kuala Lumpur) | 1,830 | 810-3,320 | 34% | 213 |
| Kajang (Selangor) | 1,490 | 684-2,890 | 26% | 295 |
| Kuala Lumpur (Kuala Lumpur) | 2,440 | 1,050-4,710 | 34% | 324 |
