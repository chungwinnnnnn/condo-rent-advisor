# CLAUDE.md: Condo Rent Advisor (ASB DMD Final Project 3)

## What this project is
MBA group project for *Data, Models and Decisions* (Asia School of Business, KL). The brief is
`docs/assignment_brief.pdf` (Project 3, page 4). The output is a **≤5-page investor proposal + 8-min pitch**,
not a software product. Business case and analysis are each 25% of the grade; judgement is 20%.
Prefer simple, honest, explainable numbers over complex models.

**The owner:** a landlord with 3 condo units in Cheras and Kajang. Agents quote different rents.
**The decision (one):** for each unit, what listing to post: *empty at RM X* or *furnished at RM Y*.
The rent model feeds the furnishing decision.

## Data
- `data/raw/`: Kaggle "rent-pricing-kuala-lumpur-malaysi" (mudah.my, March 2023), ~20k listings,
  ~2,800 buildings, KL and Selangor. Download steps are in `data/README.md`. Data is committed to the repo (team decision, 10 Dec 2026).
- Columns (verified 2 Dec on the downloaded file `mudah-apartment-kl-selangor.csv`, 19,991 rows, CC BY 4.0): ads_id, prop_name, completion_year,
  monthly_rent, location, property_type, rooms, parking, bathroom, size, furnished, facilities,
  additional_facilities, region.
- Known cleaning issues to check: rent and size stored as text ("RM 1 800 per month", "850 sq.ft."),
  extreme or placeholder values, the same unit listed more than once, inconsistent furnishing labels,
  location as "Region - Area", and facilities as comma-separated text.
- Brief's reference figures: median rent RM 1,800 (fully furnished) vs RM 1,000 (not furnished).
  Reproduce these as a sanity check of the cleaning.
- Limits to always keep in mind: asking rents ≠ agreed rents; data is from 2023, pitched Dec 2026;
  no time-on-market, so vacancy can't be measured; no floor, view, condition or renovation data.

## Analysis rules (required by the brief or agreed by the team)
1. **Remove duplicate listings before any train/test split.**
2. Two test designs: (a) random split; (b) **split by building** (`prop_name`), so no test building is
   in training. Report both.
3. Always compare with simple baselines the owner can use today:
   - B1: median RM/sq ft of other units in the same building × unit size (fallback: area median)
   - B2: area median rent for the same furnishing level
4. Report error **in RM per month** (MAE, median absolute error, % within ±RM100 and ±RM200).
   If a model is fit on log(rent), convert predictions back to RM before computing error.
5. Give a **range** (e.g. 10th–90th percentile) for a rent, not just a point estimate.
6. Furnishing premium: estimate **within the same building** (fixed effects or matched pairs), not the
   raw furnished/empty gap. Payback months = furnishing cost ÷ monthly premium; the cost must come
   from a cited outside source.
7. Money in **low and high cases**, with the assumptions stated.
8. Fix random seeds (42). Every number in the proposal must be reproducible from code in this repo.
9. Check whether Cheras and Kajang have enough listings; report the counts.

## Working conventions
- Reusable code lives in `src/condo_rent/` (cleaning, features, baselines, models, evaluation).
  Notebooks in `notebooks/` are numbered (`01_load_clean.ipynb`, `02_baselines.ipynb`, ...) and import from `src`.
- Figures go in `reports/figures/`, with filenames that say what they show.
- When you (the agent) change an analysis decision, add a row to `docs/decisions.md`.
- When a teammate catches an agent mistake, add it to `docs/agent_mistakes_log.md`. This is graded.
- Explain numbers in plain English for an investor audience; avoid jargon in anything for the proposal.
- Python 3.11+, pandas, scikit-learn, LightGBM, statsmodels (see `requirements.txt`).

## Key dates
- Sat 5 Dec 2026: group registration · Sun 13 Dec 2026, 11:59 pm: upload proposal PDF + slides · Mon 14 Dec 2026: pitch
