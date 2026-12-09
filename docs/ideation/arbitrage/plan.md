# Plan: our Airbnb rental-arbitrage company and its in-house deal-screening tool

## Context
We pivot from SewaTepat to running a rental-arbitrage company ourselves:
- **Rent:** we lease condos long-term from owners.
- **Furnish:** we furnish them.
- **Market:** we let them on Airbnb.

**The business owner and the one decision** (the brief's rule): we are the operating company. For each listing we see, the decision is: **rent this unit for Airbnb at RM X, yes or no.**

**What the tool answers:**
- YES / close call / NO;
- monthly profit (low/base/high);
- months to profit;
- risks;
- area outlook.

**What investors buy:** a stake in the company, with the tool as our in-house edge.
- **How the pitch is judged (brief):** classmates act as PE/VC partners and get RM 1M of play money each (not graded).
- **What the tool must output** for the later business case:
  - share of listings that pass;
  - profit and payback per YES unit;
  - the low-case loss.

**Scope this round (Sean's decision):** data processing, analysis and the tool. Money notebook, deck, demo and report wait. The buy side is dropped.

**The brief requires:**
- one owner, one decision;
- a test set vs a simple rule;
- error in units the owner knows;
- money in a low and a high case;
- the limits stated.

**The course requires:** the method ladder, simple regression → multiple → logistic → random forest → boosting → neural network, with tuning and testing practices in between.

## Status on 9 Dec (what is done, what changed)
- **Checkpoint 1 (data) done: Option D won 3–1.** Records: `docs/ideation/arbitrage/checkpoint_1.md`; mistakes log #33.
- **Step 1 done.** `notebooks/10_secondary_data.py` builds `data/external/airbnb_markets.csv` and `area_to_market.csv` (both private) plus `reports/secondary_data.md`.
  - **Markets:** 27 AirROI markets: 24 Selangor and 3 KL (KL city, Cheras KL, Ampang KL). The real KL pages live under `/wilayah-persekutuan-kuala-lumpur/`.
  - **Checks:** blind re-copy matches 5/5; percentiles in order 27/27.
  - **Mapping:**

    | How the area is matched | Share of listings |
    |---|---|
    | Exact market name | 46% |
    | Same city council (hand-checked) | 7% |
    | Nearest town within 8 km | 7% |
    | KL city average | 39% |
    | Estimated | 1% |

  - **Costs:** cited in `docs/ideation/arbitrage/costs.md`. Host fee is **15.5%**; KL city band in `city_band.csv`.
- **Sean's decisions:**
  - AirROI used directly for private educational use, with no permission email.
  - **The business stays arbitrage, framed as selective**: the tool's job is saying NO and setting a maximum lease. The pitch is a small pilot with a stop rule.
- **Checkpoint 2 (analysis design) done: D2 won 3–1, plus 11 improvements.** Records: `checkpoint_2.md` and `docs/decisions.md`.
- **Hand check:** a median Cheras KL unit (900 sq ft, lease RM 1,341) loses about RM 1,059 a month. Break-even gross is about RM 3,520 a month, roughly a top-20% unit. Notebook 14 must match this within RM 150.

## Secondary data: kept to what the tool needs
**Rule:** a source stays only if it feeds a number the tool shows or the decision uses. The primary data stays the mudah.my listings (Kaggle, Mar 2023, 13,592 clean).

| # | Source | The one job it does | Status |
|---|---|---|---|
| 1 | **AirROI market pages** (free to view, not open data) | **Airbnb demand by area:** ADR, occupancy, seasonality, active listings, bedroom mix and permit share, to Sep 2026. Copied by hand for about 20–30 markets, with URL and date, if the terms allow citing | New, **essential**: no other area-level source exists |
| 2 | **DOSM CPI** (one parquet file): 04110 rents, 11201/11202 hotels and holiday accommodation | Lease rents raised to 2026 (×1.062); the outlook trend for long-term and short-stay prices | Existing file, **extended** to read 2 more series |
| 3 | **Area centre points** (`tool/area_coords.csv`, OSM) | Joins our areas to AirROI markets; distance to KLCC as the location input | Existing, **kept** |
| 4 | **City-level KL figures** (AirDNA, Airbtics, bnbcalc; 3 numbers each) | Cross-check on AirROI. The sources differ widely (occupancy 29–57%), so it sets the low/high demand band | New, **small** |

Plus **cited cost figures** (Airbnb fee, cleaning, furniture, deposit) and **STRA regulation news** for the risk list. These are references, not datasets.

**Dropped on purpose, to stay concise:**
- **OpenStreetMap building match and distances:** building-level location adds work and an unknown match rate; distance to KLCC from the area centre point does the same job at area level.
- **Hotel occupancy by state and tourist arrivals:** they repeat what AirROI's occupancy and seasonality already give, at a coarser level.
- **District population and income:** context only; no number in the tool depends on it.
- **District boundaries:** only needed for the dropped district data.

**Not available:** Inside Airbnb has no Malaysian city, and no Kaggle KL Airbnb dataset was found.

**Early finding:** AirROI's Cheras average is about RM 1,407 a month gross, against our estimated lease of RM 1,341 for a 900 sq ft unit. The average Cheras unit loses money after costs.

## Analysis method: reassessment

### Is the existing pipeline still relevant?

| Existing step | What it answers | For the arbitrage tool |
|---|---|---|
| `clean.py`, 01 prelim (dedupe, B1/B2 baselines, random and by-building splits) | Clean data, simple rules | **Keep as is.** The cost side still rests on it |
| 02 models ladder for **rent** (simple → multiple log → RF/ET → LightGBM/XGBoost → NN) | Fair long-term rent | **Keep.** The lease cost is the biggest cost line. Add the tuning described below |
| 02 logistic regression (is a comparable unit fully furnished?) | Market furnishing norm | **Replace.** It is weakly relevant now. The logistic step moves to a real arbitrage question (Stage B) |
| 05 resampling, 06 sealed test, 07 validation checks, 04 test of our checks, 08 Shapley | Repeated CV, sealed test, leakage and spelling checks, explanation | **Keep** for rent; reuse the same practices for the new models |
| 09 N0 blend, N1 range | Lease estimate and its calibrated range | **Keep:** range of the lease cost |
| 09 N2 furnishing premium | Furnished vs empty in the same building | **Keep** for the fallback exit, if a building bans Airbnb |
| 09 N3 over-ask vs comparables | Is a listing priced above or below similar units | **Keep, promoted:** it becomes the label for the Stage B "price edge" classifier |
| 09 N4 owner units, 03 money, `decision.py` furnishing chance | SewaTepat owner decisions | **Replace** with the arbitrage decision layer (Stage D). Reuse the Monte Carlo pattern of `decision.chance_full_pays` |
| `tool/build_tool.py`, `owner_tool.html` | Old owner tool | **Retire** |

**Gap found:** the current models use fixed settings with **no hyperparameter tuning**:
- RF/ET: 300 trees, min leaf 3, max_features 0.5;
- LightGBM: 600 trees, learning rate 0.03;
- NN: (64, 32), alpha 1e-3.

Tuning is added below.

### New analysis, by stage (each follows the course ladder where the data allows it)

**Stage A: lease rent (cost side). Existing ladder, plus tuning.**
- **Ladder:** B1/B2 rules → simple regression (size) → multiple regression (log rent) → RF → ET → LightGBM → XGBoost → NN.
- **Tuning, development data only:**
  - small grids, with inner grouped CV by building:
    - RF/ET: min_samples_leaf, max_features;
    - LightGBM: num_leaves, learning_rate, min_child_samples, using early stopping on a validation fold;
    - XGBoost: max_depth, learning_rate;
    - NN: hidden sizes, alpha, with early stopping;
  - learning curves and train-vs-validation gap (overfitting, L4);
  - repeated grouped CV (05);
  - choose with the one-standard-error rule (06).
- **Sealed test:** it was already opened once. We do **not** use it to choose between tuned versions. If the tuned model is chosen, report its sealed score as a disclosed second look, and keep the untuned score beside it.
- **Outputs:** lease estimate, the 10th–90th range (N1), and the price edge (N3). Error in RM a month, Cheras + Kajang separately.

**Stage B: "price edge" classifier (logistic step, new).**
- **Question:** is this listing priced RM 200+ (or 10%+) below similar units in the same building?
- **Label:** leave-one-out comparables (N3 logic), only where 3+ comparables exist.
- **Inputs:** size, rooms, bathrooms, furnishing, type, area, facilities, building listing count, distance to KLCC. Rent and rent per sq ft are left out (leakage).
- **Ladder:** base rate / area share rule → logistic regression (odds, L3) → RF classifier → LightGBM classifier → NN classifier.
- **Practices:**
  - grouped CV by building;
  - class weights for imbalance (about 17% positive);
  - AUC plus precision and recall at the cutoff (L4, now a real targeting decision);
  - calibration check (Brier score, reliability by decile);
  - cutoff set by what each mistake costs (L4): a wasted viewing (staff time, assumed RM) vs a missed deal (edge × 12 months).
- **Use:**
  - ranks where to hunt for under-priced units, mainly buildings with few comparables (where the edge can't be measured directly);
  - if it does not clearly beat the area rule, say so and leave it out of the tool (judgement).

**Stage C: Airbnb demand by market (new; small data, so the ladder stops early on purpose).**
- **Data:** about 20–30 AirROI markets.
- **Target:** RevPAR (or ADR and occupancy).
- **Inputs (only from the sources above):**
  - distance to KLCC (area centre points);
  - the area's long-term median rent per sq ft (our data): does Airbnb income follow long-term rents?
  - Airbnb active listings (AirROI; competition).
- **Ladder:** city-average rule → simple regression (distance to centre) → multiple regression with at most 2–3 inputs.
- **Test:** leave-one-out CV, error in RM per night and RM a month.
- **Not used here:** RF, boosting and NN. With about 25 rows they would overfit (L4). This is stated as a judgement, not skipped silently.
- **Bedroom factor:** AirROI revenue by bedroom count, where shown.
- **Use:**
  - fills demand for our areas that have no AirROI page;
  - gives a demand range;
  - cross-checked with the city band.

**Stage D: the decision (combines A + C + costs).**
- **Monthly profit:**
  - gross × (1 − Airbnb fee);
  - − cleaning × stays;
  - − utilities;
  - − maintenance;
  - − furniture used up;
  - − lease.
- **Monte Carlo, seed 42:**
  - draw the lease from Stage A's range;
  - draw demand from Stage C's range and the seasonality;
  - costs from the low/high cases.
- **Result:** the chance of payback within 12 months.
- **YES/NO by the cost of each mistake (L4):** take the unit if chance > loss if wrong ÷ (loss if wrong + gain if right). The loss is the setup lost plus the remaining lease; the gain is the 12-month profit.
- **Compare with an operator's rule of thumb:** "take it if market gross ≥ 1.5 × lease" (labelled as an assumption).
- **Limits:**
  - no real Airbnb outcomes for our units, so the decision itself can't be tested on held-out data, only its parts (A, B, C);
  - the pilot measures it.

**Stage E: deal screen and outlook.**
- **Deal screen:** run D on all listings.
- **Outputs:**
  - YES per 100 listings, by market, with Cheras and Kajang counts (rule 9);
  - top buildings;
  - the lease discount or occupancy needed to flip a typical unit;
  - profit and payback distribution of YES units (portfolio inputs for later).
- **Outlook:**
  - CPI 04110 and 11201/11202 trends;
  - AirROI seasonality and listing growth;
  - labelled "outlook", not "forecast".

**Practices applied throughout** (lecture = L1–L4; added = good practice not covered in lectures):
- duplicates removed before any split;
- 60/20/20 practise/check/seal (L2);
- random and by-building designs;
- baselines first;
- errors in RM;
- ranges with checked coverage;
- leakage checks (L3);
- repeated CV (L4);
- one-SE rule;
- **Added:**
  - inner-CV tuning;
  - early stopping;
  - calibration and Brier score;
  - precision-recall for imbalance;
  - leave-one-out for tiny data;
  - bootstrap ranges;
  - Shapley/permutation explanations for the chosen classifier.
- Every step's choice goes in `docs/decisions.md`; every caught mistake in `docs/agent_mistakes_log.md`.

## How decisions are made while the plan runs (Sean, 9 Dec)

**Who decides.** At each checkpoint below, 3 agents with different perspectives each propose their own option. Each agent works independently; a background general-purpose agent is fine.
- **G, grader:** the brief, CLAUDE.md rules and the lecture concepts (L1–L4).
- **V, investor/operator:** would a PE/VC partner put money into this company, and does it work for a real arbitrage operator?
- **D, data scientist:** method soundness, testing, and whether it can be built by 13 Dec.

**Each round:**
1. **Propose.** Each agent returns one option, at most 500 words, with how it meets the alignment checklist below.
2. **Vote.** Through SendMessage, each agent sees all 3 options and votes for one that is not its own, with a one-line reason. The main session also votes, so a 2-of-4 tie is possible. A majority wins.
3. **Tie.** One discussion round: each agent replies to the others' arguments and revotes. If it is still tied, the option that best fits the alignment checklist wins, and the reason is recorded.
4. **Improve.** The same 3 agents get the winning option plus the new context (the outputs so far). Each suggests up to 5 improvements from its own perspective.
5. **Consolidate.** The main session merges duplicates and keeps an improvement only if it passes the checklist. Rejected ones are listed with the reason.
6. **Apply.** Apply the merged improvements, then continue.

**Alignment checklist (every adopted decision must pass):**
- **Brief:**
  - one business owner (our company), one decision;
  - test set vs a simple rule;
  - error in units the owner knows (RM);
  - money in a low and a high case;
  - limits stated;
  - a second source with a reason it fits.
- **CLAUDE.md:**
  - duplicates removed before any split;
  - random and by-building tests;
  - baselines B1/B2;
  - ranges, not just points;
  - within-building premium;
  - seed 42;
  - Cheras/Kajang counts;
  - every number reproducible.
- **Lectures:**
  - method ladder (simple → multiple → logistic → RF → boosting → NN), or a stated reason to stop early;
  - 60/20/20 with a sealed test opened once;
  - cross-validation;
  - overfitting check;
  - leakage check;
  - cutoff by the cost of each mistake;
  - precision/recall where it is a targeting decision;
  - Goodhart (several measures).
- **Team rules:**
  - concise, intentional data;
  - no scraping;
  - no committed data or secrets;
  - plain English for investors.

**Checkpoints:**

| # | When | The question the agents decide |
|---|---|---|
| 1 | Before step 1 | Final data set and the area-to-market method (which secondary data, how to map our areas to AirROI) |
| 2 | Before the notebooks in step 2 | Analysis design: Stage A tuning grid, Stage B label and cutoff costs, Stage C inputs, Stage D YES/NO rule and its costs |
| 3 | Before step 3 | Tool design: inputs, output blocks, deal list, how the verdict is shown |
| 4 | Before phase 2 | Money case and deck story: seed size, stop rule, low/high assumptions, slide order, the ask |

**Records:**
- each round is saved in `docs/ideation/arbitrage/checkpoint_N.md`: the 3 options, votes, any discussion, improvements kept and rejected, and the applied result;
- adopted decisions also go in `docs/decisions.md`;
- agent mistakes found go in `docs/agent_mistakes_log.md`.

## Steps

### 1. Secondary data (day 1)
1. **AirROI terms.** If allowed, copy markets into `data/external/airbnb_markets.csv`, with URL and date. Spot-check 3.
2. **City band:** add the AirDNA, Airbtics and bnbcalc KL figures (cited).
3. **`external.py`:** generalise `rent_index()` to any CPI subclass (04110, 11201, 11202).
4. **Area mapping:** `data/external/area_to_market.csv` maps each area to an AirROI market, with distance to KLCC from `area_coords.csv`. Checked by hand for the busiest 30 areas.
5. **Costs,** each cited or labelled as an assumption.
6. **Records:** `data/README.md` gets sources, licences and steps. Data files are not committed.

### 2. Analysis notebooks: the design decided at checkpoint 2 (10–11 Dec). This replaces the stage details above where they differ.

**Reused code:**
- `src/condo_rent/models.py`: castX, rf/et/lgbm/xgboost_/nn, rule_building, SEED, NUM/CAT.
- `notebooks/06_sealed_test.py`: the dev/seal split (GroupShuffleSplit 0.2, seed 42).
- `notebooks/09_sewatepat.py`: estimate(), furnish_k, rule_building_empty_eq; the N1 range code (`quants`); the N3 leave-one-out comparable loop.
- `src/condo_rent/decision.py` `chance_full_pays`: Monte Carlo and cutoff pattern.
- `src/condo_rent/external.py` `cpi_subclass`.
- `notebooks/05_resampling.py`: the repeated-CV loop.

**`notebooks/11_rent_tuning.py` (Stage A)**
- **Grids:** inner grouped 5-fold CV on the 80% dev set only.
  - RF/ET: min_leaf {1,3,10} × max_features {0.3,0.5,0.8}.
  - LightGBM: leaves {15,31,63} × lr {0.03,0.1} × min_child {10,40}, with early stopping (50 rounds, ≤3,000 trees).
  - XGBoost: depth {4,6,8} × lr {0.03,0.1}, with early stopping.
  - NN: {(32),(64,32)} × alpha {1e-4,1e-3,1e-2}, with early stopping.
- **Checks:**
  - learning curve (20–100% of dev), train vs validation MAE in RM;
  - one-SE rule toward the simpler setting.
- **Switch rule:** move to a tuned model only if it beats the current LightGBM by more than 1 SE on inner CV. The sealed score is reported as a disclosed second look, beside the untuned score.
  - If there is no switch, notebooks 01–09 and the rent export stay as they are.
- **Errors:** RM, Cheras and Kajang separately.
- **Running it:** in the background with nice -n 15 and a 2 h timeout. If short of time, drop the XGBoost and NN grids and say so.

**`notebooks/12_price_edge_classifier.py` (Stage B)**
- **Label:** asking rent ≥ RM 200 **and** ≥ 10% below the leave-one-out comparable rent (N3 loop: same building, same furnishing, ≥3 comparables).
- **Inputs:** NUM, CAT, building count and km to KLCC. No rent and no RM/sq ft (leakage check).
- **Ladder:** area base rate → logistic → RF → LightGBM → NN. Balanced class weights; grouped CV.
- **Metrics:**
  - AUC;
  - precision and recall at the cutoff;
  - Brier score and reliability by decile.
- **Cutoff:** viewing RM 120 against a missed deal of RM 480 (base) or RM 2,400 (sensitivity).
- **Gate:** the model goes into the tool only with at least +0.05 AUC over the base rate **and** RM saved against "view all". Otherwise it is reported as a tested negative, and the tool shows the direct edge against comparables.

**`notebooks/13_airbnb_demand.py` (Stage C)**
- **Model:** log(p50 monthly revenue) on km to KLCC, then + area median RM/sq ft. Trained on 26 markets, without the KL city market.
- **Rules to beat:** the average of the other markets; the nearest market's figure.
- **Test:** leave-one-out error in RM a month, with and without the KL city market. The ladder stops here, with the reason stated (L4).
- **p25 and p75:** taken as pooled ratios to p50.
- **Use:**
  - KL city-average areas: base = min(Stage C, KL p50), labelled "estimated from distance";
  - the "estimated" areas get the same treatment;
  - outside the tested distance range, the label says so.

**`notebooks/14_arbitrage_screen.py` (Stages D and E)**
- **Monthly profit:**
  - gross × 0.845 (host fee);
  - − cleaning × stays, with stays = gross ÷ ADR ÷ 2.5 nights (assumption);
  - − utilities RM 250/350/450 and internet RM 89/99/139;
  - − maintenance at 3% of gross;
  - − furnishing RM 9k/15k/25k ÷ 36;
  - − lease (Stage A × 1.062).
  - The deposit of 3.5 months counts as cash tied up, not a cost.
- **Monte Carlo** (seed 42):
  - gross: lognormal fitted to p25/p50/p75, times seasonality;
  - lease: drawn from the N1 range;
  - costs: triangular over low/base/high;
  - stability: 4,000 vs 10,000 draws; use 10,000 if more than 1% of verdicts flip.
- **Chance:** p = P(12-month cash ≥ setup).
  - L = 70% of furnishing + 2 months of lease.
  - G = mean 12-month profit of the winning draws.
- **Verdict:**
  - **YES** if p > L/(L+G) and base profit ≥ 0;
  - **close call** if p is within 0.10 of the cutoff;
  - **NO** otherwise.
  - KL city-average and estimated areas are capped at close call unless they still pass on the Stage C estimate.
- **Base demand is the market median.**
- **Sensitivities:**
  - p75 as "if we run like a top-quarter host";
  - the low-case gate;
  - the lease at its 90th percentile;
  - a 60% ramp-up for months 1–3;
  - Stage B cost sensitivity.
- **Stage E outputs:**
  - YES / close call / NO per 100 listings, by market and by mapping rule, with Cheras and Kajang;
  - **maximum lease we would sign, by market × bedrooms**;
  - break-even gross, its percentile in the market, and the lease discount that flips a unit;
  - top buildings;
  - profit and payback of YES units;
  - confusion table against "gross ≥ 1.5 × lease";
  - outlook: CPI 04110/11201/11202 plus AirROI year-on-year change.
- **YES rate under 5%:** report it plainly as a planned finding. It sizes the pilot in the money case.
- **Hand check:** the Monte Carlo median for the Cheras unit must match the hand check within RM 150.

### 2 (original list). Analysis notebooks (day 1–3)
- `notebooks/10_secondary_data.py`: builds and checks step 1's tables.
- `notebooks/11_rent_tuning.py`: Stage A tuning, learning curves, one-SE choice, disclosed sealed check. Updates the rent export if the choice changes.
- `notebooks/12_price_edge_classifier.py`: Stage B.
- `notebooks/13_airbnb_demand.py`: Stage C.
- `notebooks/14_arbitrage_screen.py`: Stages D and E.
- **Outputs:**
  - `reports/arbitrage_analysis.md`
  - `reports/arbitrage_screen.csv`
  - `tool/arbitrage_params.json`
  - descriptively named figures in `reports/figures/`
- **Rerun:** 01, 02, 05–09 only if `clean.py` or the rent model changes.

### 3. Tool: `tool/build_arbitrage.py` → `tool/arbitrage.html` (day 3)
- **Input:**
  - "paste listing" box (the user pastes it, so no scraping);
  - parsed fields, which the user can edit;
  - cost inputs.
- **Output blocks:**
  1. Verdict, and the chance it pays.
  2. Price edge.
  3. Market demand.
  4. Monthly profit low/base/high, with the cost breakdown.
  5. Time to profit, and break-even occupancy.
  6. Risks, plus the fallback.
  7. Outlook.
  8. Why trust it (tested errors from Stages A–C).
- **Deal list tab.** Presented as the company's in-house screen.
- Reuse the SewaTepat tree-walk JavaScript, styling, theme and print.

### 4. Phase 2, after the tool is built (day 3–4)
**Framing (Sean, 9 Dec): selective arbitrage.** The tool's value is saying NO and setting a maximum lease. The raise funds a small pilot (about 5 units) with a stop rule, sized on the YES rate actually measured.

**Money case for the company.** Rewrite `notebooks/03_money.py` from the deal screen's outputs (`reports/arbitrage_screen.csv`):
- **Units:** units taken per year = listings screened × YES rate × our ability to sign them (assumed, low/high).
- **Per unit:**
  - profit per unit per month (YES-unit distribution);
  - setup cost and deposit;
  - payback.
- **Company:**
  - overheads: team, cleaning management, insurance;
  - seed size, staged so that it fits investors splitting RM 1M across groups;
  - stop rule, e.g. stop after the first 5 units if occupancy stays below break-even for 3 months.
- **Cases:** low/high with assumptions stated (rule 7).
- **Outputs:** cumulative cash chart; `reports/money_summary.txt`, `reports/pnl.csv`.

**Slides, demo and outline.**
- Rebuild `reports/slides/deck_src.html` and `build_deck.py`: light theme, no count-up animations, every number filled from the output files.
- **Story:**
  1. Hook: the average Cheras Airbnb barely covers its own lease.
  2. Our edge: a screen that turns most units down.
  3. Data and tests.
  4. Demo: paste a listing → verdict.
  5. Deal screen results.
  6. Money.
  7. Risks and regulation.
  8. The ask to invest in the company.
- Re-record `tool_demo.mp4` with the existing Playwright recorder pattern.
- Update `outline.md`, with speakers and Q&A routing.
- Screenshot check every slide.

**Not in this plan (Sean's choice):** proposal/Google Doc rewrite and questions for other groups. Public deck republish only with Sean's OK.

### 5. Records
- `docs/decisions.md`, `docs/agent_mistakes_log.md`.
- Update `docs/lecture_concepts.md` and `docs/good_practices.md` with the new stages.
- Commit and push after each step. Push notification when done.

## Verification
- Each notebook runs cleanly with seed 42 and writes its report section.
- Checks:
  - Stage A: tuned vs untuned, gap and one-SE table;
  - Stage B: AUC, precision/recall and calibration vs the base-rate rule;
  - Stage C: leave-one-out error vs the city-average rule;
  - Stage D: hand-check of one unit's profit and probability;
  - the tree-walk export check is within RM 1.
- Playwright test of the tool:
  - 3 pasted listings (KL high-demand market, Cheras, unknown building);
  - the JavaScript matches `arbitrage_screen.csv` within RM 1;
  - deal list, dark mode, print layout, no console errors.
- `git status` clean after the final push.

## Sources checked
- AirROI: https://airroi.com/airbnb-data/malaysia/selangor/cheras · https://airroi.com/airbnb-data/malaysia/selangor · https://airroi.com/airbnb-data/malaysia/kuala-lumpur
- AirDNA: https://www.airdna.co/vacation-rental-data/app/my/default/kuala-lumpur/overview · Airbtics: https://airbtics.com/annual-airbnb-revenue-in-kuala-lumpur-malaysia · bnbcalc: https://www.bnbcalc.com/markets/my/kuala-lumpur
- DOSM CPI subclass: https://open.dosm.gov.my/data-catalogue/cpi_5d
- STRA status: https://www.thestar.com.my/news/nation/2026/10/26/guidelines-to-regulate-short-term-rental-accommodation-being-finalised
- Inside Airbnb (no Malaysian city): https://insideairbnb.com/get-the-data/
