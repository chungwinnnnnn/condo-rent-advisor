# Data

Data files are **not committed** (size and licence). Each member downloads them locally.

## Source
- **Kaggle:** "Rent pricing Kuala Lumpur, Malaysia" by ariewijaya
  https://www.kaggle.com/datasets/ariewijaya/rent-pricing-kuala-lumpur-malaysi
- Scraped from mudah.my, published March 2023. ~20,000 listings, ~2,800 buildings, KL and Selangor.
- These are **asking rents in listings**, not agreed rents.

## Download
Option A (browser): download the zip from the Kaggle page and extract the CSV into `data/raw/`.

Option B (Kaggle CLI, needs your own `kaggle.json` API token, never commit it):
```bash
kaggle datasets download -d ariewijaya/rent-pricing-kuala-lumpur-malaysi -p data/raw --unzip
```

## Processed data
`data/processed/` is rebuilt by the cleaning code in `src/condo_rent/`. Do not edit processed files by hand.

## Secondary data for the arbitrage screen (added 9 Dec 2026, checkpoint 1)

| Source | File (not committed) | Job in the tool | Terms |
|---|---|---|---|
| **AirROI market pages** (airroi.com/airbnb-data/malaysia/...), 12 months to Oct 2026, updated 31 Oct 2026 (Selangor Cheras: to Sep 2026) | `data/external/airroi_batch*.jsonl` → `airbnb_markets.csv` | Airbnb income by market: monthly revenue percentiles, nightly rate, occupancy, seasonality, entire-home share, bedroom figures | Free to view; not open data. Internal use allowed (ToS §5.6); no scraping, database building or republishing (§5.7, §6.5, §10). Used for private, non-profit educational purposes (Sean, 9 Dec). Pages read one at a time; only derived figures shown, cited "source: AirROI, accessed Dec 2026" |
| **DOSM CPI by subclass** (cpi_5d parquet): 04110 rents; 11201 hotels; 11202 holiday accommodation | read live by `src/condo_rent/external.py` | Lease rents raised from Mar 2023 to today; outlook trend | Open data (DOSM) |
| **Area centre points** (OpenStreetMap geocoding) | `tool/area_coords.csv` (committed; derived) | Area → market distance; distance to KLCC | ODbL |
| **KL city figures** (AirDNA, Airbtics, bnbcalc) | `data/external/city_band.csv` | Cross-check of the KL market; low/high band | Headline figures quoted with source and date |

### How the AirROI table was built
1. Market list from the Selangor page (33 markets) and the Kuala Lumpur Federal Territory page (4 markets).
2. Kept: KL city, Cheras (KL), Ampang (KL), the 15 ranked Selangor markets and the unranked Selangor markets with 30+ active listings. 29 pages read; 27 usable. Ampang (Selangor URL) returns 404. The old `/malaysia/kuala-lumpur` page has no figures; the real KL page is under `/wilayah-persekutuan-kuala-lumpur/`.
3. Each page read once; figures copied as shown (tables preferred over rounded prose). Pages cut off by the reader: figures kept only from the page text (`verbatim = false`).
4. Blind re-copy of 5 markets drawn with seed 42 → `data/external/airroi_recheck.jsonl`.
5. `python notebooks/10_secondary_data.py` builds `airbnb_markets.csv`, `area_to_market.csv` and `reports/secondary_data.md`.

To rebuild on another machine, re-read the pages listed in `airbnb_markets.csv` (`url` column) into the same JSON-lines format; figures will differ if AirROI has refreshed since 31 Oct 2026.
