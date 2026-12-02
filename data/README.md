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
