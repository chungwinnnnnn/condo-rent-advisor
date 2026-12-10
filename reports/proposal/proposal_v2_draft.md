# ZZKS: a selective Airbnb rental company (business proposal, draft v2, 11 Dec)

## 1. The problem and our proposal

Airbnb rental arbitrage looks easy: lease a condo, furnish it, let it by the night, keep the difference. In KL and Selangor, it mostly does not work.
- **Who decides:** ZZKS, our own company. We lease condos from owners on 2-year leases, furnish them, and let them on Airbnb.
- **The decision:** made for every listing we see. Lease this unit at RM X: **YES, close call or NO**, and the most rent we would pay.
- **Why it needs a tool:**
  - Most units lose money on Airbnb once the lease is paid.
  - A typical 900 sq ft Cheras unit leased at RM 1,341 a month loses about RM 1,000 a month at a typical Airbnb's income.
  - To break even it would have to out-earn 7 in 10 local Airbnbs. [arbitrage_analysis.md D4, E1]
- **What we ask for:**
  - RM 20 million to lease and run 430 condos (team decision, 10 Dec).
  - Our money model runs 430 units and needs RM 12.5 million; a stress test adds RM 0.9 million of contingency; RM 6.6 million is held for growth. [money_summary.json, scale run]

## 2. The data

**Long-term rents (our cost).** We used 19,991 rental listings from mudah.my for KL and Selangor, March 2023 (Kaggle, CC BY 4.0).
- **Cleaning:**
  - We fixed rents and sizes stored as text.
  - We removed placeholder and extreme values.
  - We removed 5,225 re-posts of the same unit **before** any test, so a copy of a unit could not sit in both training and test data.
- **Check:** our cleaned data gives the brief's medians exactly: RM 1,800 fully furnished and RM 1,000 not furnished.
- **Result:** 13,534 high-rise listings in about 2,700 buildings. Cheras and Kajang have 2,104, enough to test there separately. [prelim_findings.md, arbitrage_analysis.md F]

**Airbnb income (our revenue).** We used AirROI market pages for 27 Airbnb markets in KL and Selangor, up to September 2026: nightly rate, occupancy, season pattern and income by bedrooms.
- **Why it fits:** no open dataset of Malaysian Airbnb results exists (Inside Airbnb has no Malaysian city).
- **Coverage:** areas without their own market page borrow the nearest market or the city council's market. Those areas can never get a YES, only a close call. [secondary_data.md]

**Bringing 2023 rents to today.** The DOSM rent price index rose 6.2% from March 2023 to October 2026, so every lease is raised by 6.2%. [secondary_data.md]

**Costs, each from a cited source** [costs.md]:
- Airbnb host fee 15.5%;
- cleaning per stay;
- utilities and internet;
- maintenance 3% of income;
- furnishing RM 9,000–25,000;
- a deposit of 3.5 months.

## 3. The analysis and its test

The decision has three parts. We tested each part against a simple rule an operator can use today, on data the model never saw.

| Part | Our method | Simple rule | Result (error in RM a month) |
|---|---|---|---|
| What the lease costs | Boosted trees (LightGBM; XGBoost ties), tested on buildings it never saw | Building's RM/sq ft × size | **RM 223 vs RM 283** in Cheras + Kajang; 67% vs 50% within ±RM 200 [sealed_test.md] |
| Where to look for under-priced units | Classifier ranking listings | Area average | Ranking score 0.69 vs 0.49; cheaper viewings [price_edge.md] |
| What Airbnb pays in an area | Regression on distance to KLCC | Average of the other markets | RM 343 vs RM 346: **no better, so we use the simple rule** [airbnb_demand.md] |

**How we tested the lease model:**
- **Two test designs**, as the brief asks:
  1. a random split, where the building is already known;
  2. a split by building, where the test buildings are new.
- **Where the model helps:** when the building already has listings, the simple building rule is as good as any model (RM 224 vs RM 242 in Cheras + Kajang). The model helps for buildings with no history, so the tool blends both. [model_comparison.csv]
- **Methods tried:** simple and multiple regression, random forest, boosting (XGBoost, as taught in class, and LightGBM) and a neural network. We kept the simplest method within one standard error of the best on cross-validation: LightGBM (RM 304 vs RM 310 for XGBoost). On the sealed test the two tie (Cheras + Kajang RM 223 vs RM 227), so we did not switch after seeing it. We tuned only on development data and opened the sealed test once. [rent_tuning.md, sealed_test.md]

**The decision rule:**
- **Inputs:** for each unit, we simulate 4,000 possible years (seed 42). Each year draws Airbnb income from the market's spread, the season pattern, costs within their low–high range, and the negotiated lease.
- **YES** needs both:
  - a profit in a normal month;
  - a chance of repaying the furniture within 12 months that is high enough for the risk. The bar is loss if wrong ÷ (loss if wrong + gain if right). Loss if wrong = 70% of the furniture plus 2 months' lease to leave.

**The decision tested in money.** No Airbnb results exist yet for these units, so we cannot test the verdict on outcomes; the pilot does that. What we can do is score each policy on the same simulated first years. [arbitrage_analysis.md G]

| Policy | Units it would lease | Typical first year a unit | Chance of a loss |
|---|---|---|---|
| Our screen: YES | 37 | −RM 239 (about break-even) | 49% |
| Published rule: income ≥ 3 × lease | 184 | −RM 3,609 | 57% |
| Lease every listing | 12,752 | −RM 16,418 | 79% |

- **Against the 3× rule:** the screen saves about RM 3,700 a unit a year. Its picks lose money less often.
- **Stress test:** this stays true if cheaper units also earn less on Airbnb.

**Our own checks found real errors.** We checked the top-ranked buildings by hand. [hand_check_10dec.md; mistakes log #40–41]
- **Council licensing:** Petaling Jaya City Council licenses short stays only in serviced apartments and similar units, never in low-cost flats. 176 of our first 215 YES units were Petaling Jaya flats.
- **Rooms listed as units:** some "cheap units" were single rooms advertised as whole units.

We fixed both. **37 of 13,534 listings now pass** (3 in 1,000), in 25 buildings. Only 1 of the 2,104 in Cheras and Kajang passes.

## 4. The money

**The raise: RM 20 million, for 430 units.**
- Our money model (notebook 03) runs 430 units, 300 simulated runs per case. Each run draws 430 units, with repeats, from today's 37 YES units: we assume the YES units in future listing files look like today's.
- Units are signed 24 a month (assumption), so all are live by month 18. One coordinator per 25 units. Marketing costs 7% of guest income (US Small Business Administration guide of 7–8% for firms under $5 m, via Buildium).
- The model needs RM 12.5 million: the 90th-percentile cash need in the low case (lease at asking, furniture RM 25,000 a unit, cleaning RM 250 a stay) + 20%. [money_summary.json, scale]

**Contingency from a stress test (real-estate and market risk).** The low case plus, at the same time: income per listing 18% lower (Airbnb supply +24.8% and revenue +2.05% in 2025, Airbtics); marketing at 10% of income; 18 leases a month; units drawn only from the weaker half of today's YES units. The stress need is RM 13.4 million (90th percentile + 20%), so the contingency is RM 0.9 million. The stop rule closes weak units early, which is why the extra cash need is small; the stress case still loses money in 100% of runs (median cash at month 24: −RM 7.6 m).

**Use of funds:**

| Use | Amount |
|---|---|
| Furniture | RM 10.8 m |
| Marketing (7% of guest income) | RM 1.2 m |
| Buffer (20% + rounding) | RM 2.1 m |
| Staff, software, insurance | RM 1.1 m |
| Lease deposits (refundable) | RM 1.7 m |
| Setup and stamping | RM 0.2 m |
| Contingency (stress test) | RM 0.9 m |
| Held for growth | RM 6.6 m |
| Less guest income, net of rent and running costs | −RM 4.5 m |
| **Total raise** | **RM 20 m** |

**Return on the RM 20 million at month 24 (median; deposits back, furniture at 30% of cost):**

| Case | Multiple | Runs that lose money |
|---|---|---|
| High (top-quarter host) | 2.91× | 0% |
| Our plan (lease 15% below asking, our cost levers, average demand) | 1.63× | 0% |
| Base (average host) | 1.31× | 0% |
| Low (average host, lease at asking, high costs) | 0.82× | 98% |

On the RM 12.5 million the model needs, the medians are: high 4.06×, plan 2.00×, base 1.49×, low 0.72×.

**What this means and its limits:**
- Today's data has 37 YES units, not 430. At today's YES rate (37 of 13,534 listings), 430 units need about 157,000 listings screened; the March 2023 file has 19,991 for KL and Selangor. The raise depends on new listing files and new cities.
- Drawing with repeats assumes each new unit is as good as today's average YES unit. In the 10-unit model, which leases the best units first, each extra unit adds less (plan multiple 1.97× at 10 units, 2.10× at 20).
- Signing 24 leases a month is untested.
- **How ZZKS aims to beat the average host:** lease below asking (our maximum-rent figure is the negotiating line); furnish at the low end of the cost range; run cleaning and pricing for a cluster of units; pick buildings where Airbnb guests already stay.
- The stop rule caps the loss on each unit: 3 months in a row below break-even, we leave the lease.

## 5. What can go wrong

- **Our data:**
  - The rents are asking rents, not agreed rents.
  - The listings are from 2023, raised to today by a national index.
  - Airbnb figures are area averages, not our units.
  - We have no data on floor, view or condition.
- **Rules:**
  - Councils differ. Petaling Jaya bans most residential units (built into the screen). Subang Jaya needs a licence. KL's rules are disputed. Selayang's are unpublished.
  - A building's management can lawfully ban short stays.
  - Selangor has studied a 180-night yearly cap since 2025.
  - National guidelines were still being finalised in October 2026.
  - **Response:** before any lease we confirm the council rule and get the building's written consent. The pilot targets serviced residences, the safest type.
- **Demand:** a weak season or new supply in the building. Response: a unit 3 months in a row below break-even, after month 3, leaves its lease.
- **Execution:** owners may refuse our maximum rent; cleaning and furnishing may cost more. Response: the low case already uses high costs and the asking rent.
- **Model:**
  - The lease model misses by about RM 223 a month on new buildings. The tool shows a range (8 in 10 rents fall inside it), not one number.
  - **Our biggest limit:** we assume every unit earns its area's typical Airbnb income for its bedroom count. Our data has no floor, view or condition, so cheap units look better than they are. If income rises even a little with a unit's rent, the YES share falls from 3 in 1,000 to about 1 in 1,000 [arbitrage_analysis.md D5].
  - 26 of the 37 YES units have 4 or more rooms. Their income uses a bedroom multiplier taken from few, mostly landed, Airbnb listings.
  - The lease cost in the decision is the asking rent, which is known. The tested rent model tells us whether that rent is fair, which is our bargaining tool.
  - The result depends mostly on host skill: 3 in 1,000 listings pass for an average host, 20 in 100 for a top-quarter host.
  - For all these reasons we treat the 37 as **viewing candidates, not proven deals**. The pilot is the real test.

---

## Appendix (outside the 5 pages): main prompts and the work of each member

**Main prompts** (short form; the full list is in docs/prompts_log.md):

| # | Date | Prompt | What it produced |
|---|---|---|---|
| 1 | 2 Dec | List every requirement in the brief; check our plan against it in a separate context | Requirements checklist; 6 gaps found |
| 2 | 2 Dec | Download the Kaggle data, clean it, reproduce the brief's medians | Cleaned data; RM 1,800 / RM 1,000 reproduced |
| 3 | 2 Dec | Compare simple, multiple, logistic, random forest, boosting and neural network against simple rules, in RM | Model comparison, random and by-building tests |
| 4 | 2 Dec | Plant mistakes in the data and test whether our checks find them | Seeded-error test |
| 5 | 9 Dec | Pivot to our own Airbnb company; find Airbnb demand data without scraping | AirROI market table; area-to-market mapping |
| 6 | 9 Dec | Three agents (grader, investor, data scientist) propose and vote on each design checkpoint | Checkpoints 1–4; the decision rule and pilot size |
| 7 | 9 Dec | Build the deal screen: YES / close call / NO and the most rent we would pay | Notebook 14; the screening tool |
| 8 | 10 Dec | Review the whole pipeline, the tool and the slides as an outsider | Fixes F1–F6; review document |
| 9 | 10 Dec | Hand-check the top YES buildings: real Airbnb activity, prices, bans | Council rule and room-let fixes (F7, F8); YES 215 → 37 |
| 10 | 10 Dec | Test the decision in money against the rules operators use | Section G: screen vs 3× rule |

**Work of each member** *(each member writes their own line)*:
- Kaiden See:
- Sean Foong:
- Zakri Cockrell:
- Zane Lau:
