# Checkpoint 1: final data set and area-to-market method (9 Dec 2026)

Agents: G (grader), V (investor/operator), D (data scientist). Process: plan.md, 'How decisions are made'.

## Option G

**Option G: "16 markets, name first, then nearest, then flagged"**

**What the pages actually show. I checked 4 pages on 9 Dec, and the plan's figures need correcting:**
- **KL is one market.** AirROI shows a single "Kuala Lumpur" market (6,209 listings) with no neighbourhood pages. So the 59 KL areas, 6,571 of our listings (48%) including Cheras KL (1,012), all share one demand figure.
- **Selangor has 15 ranked markets with full figures.** The others ("unranked": Ampang, Klang, Semenyih, Rawang, Bangi, ...) show only a listing count, with no nightly rate or occupancy.
- **The data window is 12 months to Oct 2026,** not Sep. The page was updated 31 Oct 2026, and RM 4.05 = US$1 was used to convert.
- **So "20–30 markets" is not possible.** The real number is **16** (KL + 15). Stage C becomes 16 rows with leave-one-out testing, and stops at simple or 2-input regression. We state why.

**The decision**
1. **Sources (4; each feeds a tool number):**
   - **AirROI:** gross Airbnb income and demand range per area.
   - **DOSM CPI:** 04110 raises lease rents to 2026 (×1.062); 11201/11202 feed the outlook.
   - **`tool/area_coords.csv`:** the mapping and the distance-to-KLCC input.
   - **City figures for KL (AirDNA, Airbtics, bnbcalc):** the low/high occupancy band (29–57%).
   - Cost figures and STRA (short-term rental rules) news are cited references, not data sets.
2. **AirROI fields, recorded by hand for 16 markets:**
   - market, URL, access date, data window;
   - active listings;
   - average nightly rate (ADR);
   - occupancy;
   - average annual revenue;
   - median and top-quartile monthly revenue (sets the low/base/high gross);
   - revenue for each of the 12 calendar months (seasonality for the Monte Carlo and months-to-profit);
   - year-on-year revenue change (outlook);
   - most common home size (bedroom check).
   - **Leave out:** guest origin, ratings, superhost share, management firms. No tool number uses them.
   - **Permit share:** record only if the page shows it. The Selangor page did not.
3. **Mapping (in order, one rule column in `area_to_market.csv`):**
   - **(a) Region = KL** → Kuala Lumpur market.
   - **(b) Selangor area name = AirROI market name** → that market. 13 areas, 4,557 of 7,055 Selangor listings. Where a town and its council both exist (Kajang / Kajang Municipal Council, Subang Jaya / City Council), use the town.
   - **(c) Other Selangor areas** → the nearest of the 15 ranked markets, if its centre is ≤10 km away (e.g. Bangi → Kajang). Record the distance.
   - **(d) Otherwise** → "no market": Stage C regression estimate, labelled "thin data, less sure" and given the wider city band. Unranked listing counts are kept only as a competition note.
   - **Hand-check:** the 30 busiest areas.
   - **Cheras KL** follows rule (a), with AirROI Cheras (Selangor) shown beside it as a sensitivity.
   - **Rule 9:** report Cheras and Kajang counts by rule.
4. **Second source with a reason it fits:** mudah gives only the cost side (the lease). AirROI is the only area-level source of the income side. That reason goes in one sentence in the proposal.
5. **Terms:** I read AirROI's Terms of Service.
   - **Allowed:** internal business use of free content (§5.6).
   - **Not allowed:** scraping and systematically building a database (§10, §6.5), and republishing or redistributing (§5.7, §10) without written permission.
   - **So:**
     - copy by hand, 16 pages only;
     - keep `airbnb_markets.csv` in `data/external`, never committed, like the Kaggle file;
     - the proposal and tool show only our derived numbers, labelled "estimate, source: AirROI, accessed Dec 2026", plus at most a few quoted headline figures;
     - email admin@airroi.com today asking for permission to cite for a class project;
     - record the terms in `data/README.md` and the limits.
   - **Fallback if refused:** the city band alone. Labelled a judgement; not legal advice.

**Checklist**
- **Brief:**
  - one owner (us), one decision;
  - second source with a reason;
  - Airbnb income in RM a month;
  - low/high from the quartiles and the city band;
  - limits stated: one KL figure, estimates, 2023 vs 2026.
- **CLAUDE.md:**
  - every number traceable to a URL and date;
  - Cheras/Kajang counts by rule;
  - ranges, not points;
  - seed 42 in Stage C.
- **Lectures:**
  - ladder stopped early with a stated reason: 16 rows would overfit (L4);
  - leave-one-out cross-validation;
  - interpolation vs extrapolation: the "no market" flag (L3);
  - Goodhart: ADR, occupancy and revenue reported side by side.
- **Team rules:**
  - concise: 16 rows, ~12 fields;
  - no scraping;
  - no data committed;
  - plain-English labels.

**For memory, from the web pages above, not from memory:** AirROI's data is 12 months to Oct 2026; KL is one market; the terms bar redistribution and database building.

## Option V

**Option V: "Underwrite at the low case": 16 AirROI markets, one bedroom-matched demand band per area**

**Decision**

1. **Secondary sources (4 kept, 1 cut on purpose).**
   - **AirROI** feeds the demand side.
   - **DOSM CPI 04110** lifts the 2023 lease rents to 2026 (×1.062).
   - **`area_coords.csv`** gives the area-to-market distance and the distance to KLCC.
   - **KL city figures** (AirDNA, Airbtics, bnbcalc) set the KL low/high band.
   - **Cut CPI 11201/11202.** No number in the decision uses them. Each market's AirROI year-on-year change plus its monthly revenue already gives a sharper local outlook. Costs and STRA news stay as cited references.

2. **Markets: 16.** KL plus the 15 "ranked" Selangor markets (Subang Jaya, PJ, Kajang MC, Subang Jaya CC, Cheras, Puchong, Selayang MC, Sepang, Seri Kembangan, Shah Alam, Kajang, Batu Caves, Cyberjaya, Banting, Dengkil).
   - All have at least 100 active listings and full figures.
   - The 18 directory-only markets (Ampang 52, Semenyih 66, Bangi 29 and others) are too thin for a top-quartile figure an operator can trust. Record their listing counts as a competition note only.

3. **Fields per market (about 20 columns, hand-copied with URL, date and data period):**
   - Overall: ADR, occupancy, average annual revenue.
   - Monthly revenue at the 25th, 50th, 75th and 90th percentiles. These become our low / base / "operator skill" cases. A professional operator should not be underwritten at the average.
   - Revenue, ADR and occupancy for studio, 1BR, 2BR and 3BR. A lease is per unit, so demand must match the bedroom count.
   - 12 monthly revenues and the slowest month's share of the best, so we can test cash flow in the slow month.
   - Year-on-year change.
   - Active listings, top-5 management-company share and co-hosted share (competition).
   - Permit share, median cleaning fee and average stay, which drive cleaning cost per month.
   - FX rate (AirROI converts at RM 4.05 per US$).

4. **Area-to-market mapping**, written to `area_to_market.csv` with a match-type column. Applied in this order:
   - (a) **Name or municipality match**, using the most specific market (Kajang area → "Kajang", 221 listings, not Kajang MC). PJ, Damansara and Sunway go by municipality.
   - (b) **Otherwise the nearest ranked market within 10 km**, with the market centres geocoded by hand (16 points).
   - (c) **Otherwise "no market":** use Stage C's estimate from distance and long-term RM/sq ft, with the band widened to the 25th–75th percentile of neighbouring markets.

5. **The KL problem, which matters most for investors.**
   - 48% of our listings (6,571 across 59 areas) are in KL, but AirROI gives KL as **one market** (6,209 listings, about RM 30,400 a year). That average would turn almost every KL unit into a false YES.
   - **Fix:** for KL areas, the high case is the KL figure and the low case is the nearest Selangor market or the city-band low. KL Cheras (1,012 listings, our largest area) maps to Selangor Cheras as its base.
   - **Rule:** a unit gets YES only if profit is still positive at the **low case**. Otherwise it is at best a close call. Investors can check this, and it guards against Goodhart.

6. **Checks before use:**
   - Read AirROI's terms of service first; the page gives a citation format.
   - Spot-check 3 markets.
   - Check by hand the mapping of the 30 busiest areas.
   - Report the share of listings for each match type (a, b, c), split into Cheras and Kajang (rule 9).
   - Record two page flaws as limits: Cheras shows 254 vs 266 listings, and the operator section uses a different period.

**Checklist**
- **Brief:**
  - one owner (our company), one decision;
  - second source with its job stated: demand the rent data can't show;
  - RM low/high from the 25th–75th percentile band;
  - limits: AirROI is modelled, not audited; KL is a single market; 2023 vs 2026.
- **CLAUDE.md:**
  - seed and dedupe unaffected;
  - every value traceable to a URL and date;
  - ranges, not points;
  - Cheras/Kajang counts reported for each match type.
- **Lectures:**
  - 16 rows means Stage C stops at multiple regression, with leave-one-out CV (L4 overfitting);
  - percentile bands and several measures (L2 Goodhart);
  - the low-case YES rule is a cutoff set by the cost of a mistake (L4).
- **Team rules:**
  - 4 sources, each feeding a shown number;
  - about 16 pages read by hand, no scraping;
  - no data committed;
  - plain-English "we underwrite at the low case".

**Notes for the main session**
- Pages read: the AirROI pages for Selangor, Selangor/Cheras and Kuala Lumpur.
- Cheras detail now available: 2BR median RM 16,000 a year; 3BR RM 15,600; 75th percentile RM 3,030 a month; 0% of listings show a permit; 13 companies manage 74% of homes.

## Option D

**Option D: "Town-level AirROI panel, honest about KL"** (Agent D, data scientist lens)

**What I checked on 9 Dec (3 AirROI pages read by hand):**
- **The Selangor state page** has a ranked table of 15 markets with all metrics. It also lists 18 more markets that show only a listing count.
- **The market pages themselves** show full figures even for unranked markets. The Semenyih page, for example, gives 66 listings, RM 174 a night, 21.3% occupancy, RM 8,110 a year, 12 months of seasonality and the bedroom mix.
- **The data window** is the 12 months to Oct 2026, not Sep 2026. The plan needs correcting.
- **Kuala Lumpur is one market only.** There are no neighbourhood pages, and the city page link returned 404. Yet 6,571 of our 13.6k listings are in KL areas, including "Cheras, KL", which has 1,012 listings.
- **No permit share appears anywhere.** The plan should drop that field.
- **Mean revenue mixes in private rooms** (65% of Semenyih's listings).
- **Revenue is not nightly rate × occupancy × 365.** For Cheras: 194 × 0.336 × 365 = RM 23.8k, but the page shows RM 16.9k. The tool must use the reported revenue figure.

**Decision**

1. **Sources (3 datasets, 1 cross-check):**
   - AirROI market pages;
   - DOSM CPI 04110/11201/11202 (lease uplift and outlook);
   - `area_coords.csv` (mapping and distance to KLCC);
   - city-level KL band from AirDNA, Airbtics and bnbcalc, used only as the low/high demand band for KL and as a sanity check.
   - Nothing else.
2. **Markets: about 25, by a fixed rule.** Take every Selangor market with 30 or more active listings: the 15 ranked markets plus Ampang, Ampang Jaya, Bandar Baru Bangi, Klang, Kuala Kubu Bharu, Kuala Selangor, Rawang, Semenyih, Sungai Besar and Telok Panglima Garang. Add the KL city market.
   - Exclude the "Selangor" and "Kuala Lumpur" entries under the Selangor page, which are mislabelled catch-alls.
   - Council-level markets (Kajang MC, Subang Jaya CC, Selayang MC, Ampang Jaya) overlap the town markets. They are used **only as a fallback in the mapping, not as rows in the regression**. That leaves about 20–22 separate rows for Stage C, with leave-one-out testing and at most 2 inputs.
3. **Fields to record:**
   - market, URL, date read, data window;
   - active listings, nightly rate, occupancy, average annual revenue, median and top-quarter monthly revenue;
   - the 12 monthly revenue figures (seasonality);
   - entire-home share, bedroom counts, year-on-year change.
   - Stage C's target is **monthly revenue per listing in RM**. Use the reported revenue, not a figure rebuilt from nightly rate × occupancy.
4. **Mapping (`area_to_market.csv`):**
   - **Same name first:** an area takes the AirROI market with the same name.
   - **Else nearest:** the nearest market centre within 8 km in the same state.
   - **Else council:** the council market that contains the area.
   - **Else unmatched:** the area is flagged "no market" and gets the Stage C prediction with its leave-one-out error band. The tool labels it "estimated, no Airbnb data for this area".
   - **All KL areas** map to the KL city market, with the city band as their range, and are labelled "city average".
   - **Cheras KL is the exception:** it maps to AirROI Cheras, which is 4.0 km away, because that is our main market. The KL city figure is shown beside it as a sensitivity.
   - Each row records the match method and distance. The busiest 30 areas (80% of listings) are checked by hand.
   - Cheras/Kajang listing counts and the share of listings matched by each method are reported.
5. **Checks on the copied figures:**
   - A second teammate copies 5 randomly chosen markets (seed 42) blind, and the two copies are compared.
   - Code checks that the market page and the state table agree to within rounding.
   - Code checks that implied nights a year (revenue ÷ nightly rate ÷ occupancy) fall within 150–365.
   - Code checks that the 12 monthly figures sum to the annual revenue within 10%.
   - The KL figure is checked against the city band.
   - All of this runs in `10_secondary_data.py`.
   - AirROI terms are checked first. Only figures are cited (URL and date); no page copies are stored, and the CSV is not committed.

**Feasibility:** copying 26 pages by hand takes about 2–3 hours. The mapping and checks are about 1 notebook. This fits day 1.

**Checklist:**
- **Brief:**
  - a second source with a clear reason (demand by area);
  - money ranges come from the town spread and the city band;
  - limits stated (KL has no area detail; private rooms are mixed in; the data is from Oct 2026 while our rents are from 2023).
- **CLAUDE.md:** Cheras/Kajang counts and match rates; seed 42; reproducible from one CSV plus code; ranges, not points.
- **Lectures:**
  - leave-one-out testing on about 21 rows, so the method ladder stops early on purpose;
  - independent rows avoid double counting (leakage);
  - several measures, not just one (Goodhart).
- **Team rules:**
  - 4 sources, each feeding a number;
  - about 26 pages read by hand, no scraping;
  - no data committed;
  - plain-English labels on demand figures.

**Possible memory item** (from this session's web reads, not from memory): AirROI's KL page has no neighbourhood breakdown, and its Selangor data runs to Oct 2026.

## Vote (round 1)

| Voter | Vote | Reason (short) |
|---|---|---|
| G | D | Blind re-copy and code checks; uses reported revenue; about 21 independent rows |
| V | D | Cheras KL → AirROI Cheras avoids false YES verdicts; nearby thin markets added |
| D | G | Only option that read AirROI's terms; concise fields |
| Main session | G | Believed G's finding that unranked pages show only a listing count |

Result: 2–2 tie → discussion round.

## Discussion and revote

- **The factual dispute:** do unranked AirROI pages show full figures? G and V each opened the Semenyih page: 66 listings, RM 174 a night, 21.3% occupancy, RM 8,110 a year, 12-month seasonality, bedroom mix. So G's claim was wrong (logged as an agent mistake).
- **Terms:** about 26 hand-copied pages for internal use is a difference of degree from 16, not systematic database building. G's handling of the terms is adopted in either case.

| Voter | Revote |
|---|---|
| G | D (own claim refuted) |
| V | D |
| D | G (terms handling, concise fields) |
| Main session | D (my reason was G's refuted claim) |

**Winner: Option D, 3–1.** G's handling of the AirROI terms is carried into the improvement round.

## Improvement round (same three agents, new context: Semenyih confirmed, Ampang URL 404)

### Kept (merged)

| # | Improvement | From | Checklist item |
|---|---|---|---|
| 1 | Write the candidate URL list into `10_secondary_data.py` first, then open each page once. A market whose page is missing (404) or has no revenue gets `page_status = no page` and falls to the next mapping rule. Report the final row count and the listings affected | G1, D1, V3 | Reproducible; limits stated |
| 2 | Adopt G's reading of the terms in full: hand-read pages only, `airbnb_markets.csv` never committed, only derived figures shown, labelled "estimate, source: AirROI, accessed Dec 2026". Fallback if permission is refused: the city band alone. **The permission email is Sean's to send** (draft provided; the agent sends nothing outside) | G2 | No scraping; no committed data; second source |
| 3 | Record the monthly revenue percentiles 25th/50th/75th/90th for every market. These are the inputs for low/base/high and an "operator skill" case | V1, G3 | Low/high money; ranges |
| 4 | Record the entire-home share. Stage C reports leave-one-out error with and without it, and flags private-room mix as a limit if the change is >10% | V4, G3, D2 | Goodhart; limits |
| 5 | Record revenue, ADR and occupancy by bedroom count **where the page shows them**; otherwise use the market's figure, flagged | V2 | Error in RM for this unit |
| 6 | Slow-month share (worst month ÷ average month) **computed in code** from the 12 monthly revenues, not copied as a separate field | V5 | Low case; Monte Carlo seasonality |
| 7 | Copy in priority order with a 2-hour limit: Cheras, Kajang, Semenyih, Seri Kembangan first, then by our listing count. If time runs out, stop at 16; the method stays the same | D4 | Buildable by 13 Dec; Cheras/Kajang |
| 8 | Log G's wrong claim (done: mistakes log #33) | G5 | Judgement / agent-mistake credit |

### Deferred to checkpoint 2 (analysis design, not data)

- G4 and D3: Stage C tested against two simple rules (city average, nearest market's figure); leave-one-out error with and without the KL row.
- D5 and V's low-case rule: what "low case" means in the YES/NO rule (25th percentile vs the lower of the median and the city-band low). The data set records both inputs, so either rule can be chosen later.

### Rejected

- **Management-company share (V4):** no number in the tool or decision uses it; at most a sentence in the risk block, quoted from the page. Rejected to keep the data concise.

## Applied result: the final data set

- **Sources:**
  - AirROI market pages (about 21–25 markets, hand-read);
  - DOSM CPI 04110/11201/11202;
  - `tool/area_coords.csv`;
  - KL city band (AirDNA, Airbtics, bnbcalc).
- **Fields per market:**
  - market, URL, date read, data window, page status;
  - active listings, ADR, occupancy, average annual revenue;
  - percentiles 25/50/75/90 of monthly revenue;
  - 12 monthly revenues;
  - entire-home share;
  - bedroom figures where shown;
  - year-on-year change;
  - permit share where shown.
- **Mapping:**
  1. Exact name.
  2. Nearest market centre ≤8 km in the same state.
  3. Council fallback.
  4. Otherwise unmatched ("estimated", Stage C).
  - KL areas map to the KL city market, except Cheras KL → AirROI Cheras, with the KL city figure as a sensitivity.
  - Hand-check the 30 busiest areas; report Cheras/Kajang counts by rule.
- **Checks** (all in `10_secondary_data.py`):
  - blind second copy of 5 random markets (seed 42);
  - implied nights between 150 and 365;
  - monthly figures sum within 10% of annual;
  - KL vs the city band.
