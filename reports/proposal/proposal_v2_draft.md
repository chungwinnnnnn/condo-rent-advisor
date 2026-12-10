# ZZKS: a selective Airbnb rental company (business proposal, draft v2, 11 Dec)

## 1. The problem and our proposal

Airbnb rental arbitrage looks easy: lease a condo, furnish it, let it by the night, keep the difference. In KL and Selangor, it mostly does not work. ZZKS leases only the few units where it does.
- **The ask:** RM 20 million to lease, furnish and run 430 condos, paid in stages (§4). The first RM 0.14 million funds a 2-unit pilot.
- **The return:** the model draws RM 12.5 million. By month 24 the multiple on it is 2.00× in our plan, 1.49× for an average host and 0.72× in the low case, where 98% of runs lose money. (Multiple = money back at month 24 ÷ money put in. Money back counts lease deposits returned and furniture sold at 30% of cost.)
- **The market:** holiday homes in Malaysia earned RM 2.2 billion in 2025 (71,101 homes; DOSM). Why now: Airbnb supply grew 24.83% in 2025 but revenue grew only 2.05% (Airbtics), so choosing the right unit matters more each year. 145 management firms run 6,277 KL listings (Airbtics). They take any unit an owner offers, for a fee. We lease only units that pass our screen.
- **Who decides:** ZZKS, our own company. We lease condos from owners on 2-year leases, furnish them, and let them on Airbnb.
- **The decision:** made for every listing we see. Lease this unit at RM X: **YES, close call or NO**, and the most rent we would pay.
- **Why it needs a tool:**
  - Most units lose money on Airbnb once the lease is paid.
  - A typical 900 sq ft Cheras unit leased at RM 1,341 a month loses about RM 1,000 a month at a typical Airbnb's income.
  - To break even it would have to out-earn 7 in 10 local Airbnbs.

## 2. The data

**Long-term rents (our cost).** We used 19,991 rental listings from mudah.my for KL and Selangor, March 2023 (Kaggle, CC BY 4.0).
- **Cleaning:** we fixed rents and sizes stored as text, removed placeholder and extreme values, and removed 5,225 re-posts of the same unit **before** any test, so a copy of a unit could not sit in both training and test data.
- **Check:** our cleaned data gives the brief's medians exactly: RM 1,800 fully furnished and RM 1,000 not furnished.
- **Result:** 13,534 high-rise listings in about 2,700 buildings. Cheras and Kajang have 2,104, enough to test there separately.

**Airbnb income (our revenue).** We used AirROI market pages for 27 Airbnb markets in KL and Selangor, up to October 2026: nightly rate, occupancy, season pattern and income by bedrooms.
- **Why it fits:** no open dataset of Malaysian Airbnb results exists (Inside Airbnb has no Malaysian city).
- **Coverage:** an area without its own market page borrows the page of the nearest town or its city council; 6 of the 37 YES units use one. Where no page fits, income is only estimated (about 4 in 10 listings, mostly in KL); those listings can get at most a close call, never a YES.

**Bringing 2023 rents to today.** The DOSM rent price index rose 6.2% from March 2023 to October 2026, so every lease is raised by 6.2%.

**Costs, each from a cited source:** Airbnb host fee 15.5%; cleaning per stay; utilities and internet; maintenance 3% of income; furnishing RM 9,000–25,000; a deposit of 3.5 months.

## 3. The analysis and its test

The decision has three parts. We tested each part against a simple rule an operator can use today, on data the model never saw.

| Part | Our method | Simple rule | Result (error in RM a month) |
|---|---|---|---|
| What the lease costs | Boosted trees (LightGBM), tested on buildings it never saw | Building's RM/sq ft × size | **RM 274 vs RM 373** average miss; typical miss RM 170 vs RM 267; 32% vs 22% within ±RM 100, 56% vs 40% within ±RM 200 (Cheras + Kajang: RM 223 vs RM 283) |
| Where to look for under-priced units | Classifier ranking listings | Area average | Ranking score 0.69 vs 0.49 (0.5 = coin toss); cheaper viewings |
| What Airbnb pays in an area | Regression on distance to KLCC | Average of the other markets | RM 343 vs RM 346: **no better, so we use the simple rule** |

**How we tested the lease model** (two designs, as the brief asks: a random split, and a split by building):
- **Known buildings:** the simple building rule is as good as the model (RM 224 vs RM 232 in Cheras + Kajang, 10 repeated tests). The model helps for new buildings, so the tool blends both.
- **Honest limits:** we chose LightGBM on development data alone (RM 304; XGBoost RM 310). Plain multiple regression is close (RM 314) and ties in Cheras + Kajang (RM 219 vs RM 223). We opened the sealed test once to choose and once more only to report.

**The decision rule:**
- **Inputs:** for each unit, we simulate 4,000 possible years (seed 42). Each year draws Airbnb income from the market's spread, the season pattern, costs within their low–high range, and the negotiated lease.
- **YES** needs both:
  - a profit in a normal month;
  - a chance of repaying the furniture within 12 months that is high enough for the risk. The bar is loss if wrong ÷ (loss if wrong + gain if right). Loss if wrong = 70% of the furniture plus 2 months' lease to leave.
- **What YES means:** a typical YES unit makes RM 155 a month, has a 35% chance of repaying its furniture in year one, and pays it back in 26 months. It is a good bet on average with a capped downside, not a likely profit: one unit loses money in 49% of simulated years.

**The decision tested in money.** No Airbnb results exist yet for these units, so we cannot test the verdict on outcomes; the pilot does that. What we can do is score each policy on the same simulated first years.

| Policy | Units it would lease | Typical first year a unit | Chance of a loss |
|---|---|---|---|
| Our screen: YES | 37 | −RM 239 (about break-even) | 49% |
| Published rule: income ≥ 3 × lease | 184 | −RM 3,609 | 57% |
| Lease every listing | 12,752 | −RM 16,418 | 79% |

- **Against the 3× rule:** the 165 units the rule adds, which the screen rejects, lose RM 3,947 in a typical year (58% chance of a loss), against RM 239 for our picks: about RM 3,700 a unit a year saved.
- **Stress test:** this stays true if cheaper units also earn less on Airbnb.

**Mistakes our AI agent made, and how the team caught them.**
- **No council check:** Sean asked for a hand check of the top YES buildings. The agent's screen had never checked whether the council allows short stays: 176 of the first 215 YES units were in Petaling Jaya council areas, which license short stays only in serviced apartments and similar units.
- **Rooms taken as whole units:** the same check found single rooms advertised as whole units at the top of the list.
- **A leak in the "new building" test:** Sean's questions found 56 buildings under two spellings, so some test buildings had been seen in training. He also found that one lucky test split had flattered the simple rule. We merged the names and moved to repeated tests.

We fixed all of them. **37 of 13,534 listings now pass** (3 in 1,000), in 25 buildings. Only 1 of the 2,104 in Cheras and Kajang passes.

## 4. The money

**The raise: RM 20 million, for 430 units.**
- Our money model runs 430 units, 300 simulated runs per case. Each run draws 430 units, with repeats, from today's 37 YES units: we assume the YES units in future listing files look like today's.
- Units are signed 24 a month (assumption), so all are live by month 18. One coordinator per 25 units. Marketing costs 7% of guest income (US Small Business Administration guide of 7–8% for firms under $5 m, via Buildium).
- The model needs RM 12.5 million: the 90th-percentile cash need in the low case (lease at asking, furniture RM 25,000 a unit, cleaning RM 250 a stay) + 20%.

**Contingency from a stress test (real-estate and market risk).** The low case plus, at the same time: income per listing 18% lower (Airbnb supply +24.8% and revenue +2.05% in 2025, Airbtics); marketing at 10% of income; 18 leases a month; units drawn only from the weaker half of today's YES units. The stress need is RM 13.4 million (90th percentile + 20%), so the contingency is RM 0.9 million.

**Worst case.** A failed pilot loses at most RM 118,900 (worst 1 in 100 runs). At 430 units, the stress case loses money in every run, with a median loss of RM 7.6 million by month 24. "0% of runs lose money" below does not mean low risk. Each run redraws today's 37 units, so good and bad units average out, and a shock that hits all units at once (the stress test) loses money every time.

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
| **Total raise** (lines rounded to RM 0.1 m) | **RM 20 m** |

**Return at month 24 (median multiple; deposits back, furniture sold at 30% of cost):**

| Case | On RM 12.5 m drawn | On all RM 20 m | Runs that lose money |
|---|---|---|---|
| High (top-quarter host) | 4.06× | 2.91× | 0% |
| Our plan (lease 15% below asking, our cost levers, average demand) | 2.00× | 1.63× | 0% |
| Base (average host) | 1.49× | 1.31× | 0% |
| Low (average host, lease at asking, high costs) | 0.72× | 0.82× | 98% |

**How the money is released.** The RM 20 million is committed at the start and paid out in stages:
- **Stage 1, RM 0.14 m: 2 units.** At month 7, both units must break even in months 4–6 (season-adjusted). Chance of passing: 30% for an average host, 62% for a top-quarter host. If they fail, we wind down, and the most we lose is RM 118,900.
- **Stage 2, RM 0.46 m: 10 units,** the best-ranked first. The next stage is paid only if they break even.
- **Stage 3, RM 12.5 m + RM 0.9 m contingency: up to 430 units,** paid as new listing files yield new YES units. Today's file has 37. At today's YES rate (37 of 13,534 listings), 430 units need about 157,000 listings screened.
- **Stage 4, RM 6.6 m: new cities,** only after stage 3 units earn at least the base case.

**Limits:**
- Drawing with repeats assumes each new unit is as good as today's average YES unit. The best units come first, so later units earn less: the 5th-best unit is expected to make RM 353 a month in the base case, the 10th-best RM 183 and the 20th-best RM 129.
- Signing 24 leases a month is untested.
- **How ZZKS aims to beat the average host:** lease below asking (our maximum-rent figure is the negotiating line); furnish at the low end of the cost range; run cleaning and pricing for a cluster of units; pick buildings where Airbnb guests already stay.
- The stop rule caps the loss on each unit: 3 months in a row below break-even, we leave the lease.

## 5. What can go wrong

- **Our data:** the rents are asking rents, not agreed rents; the listings are from 2023, raised to today by a national index; Airbnb figures are area averages, not our units; we have no data on floor, view or condition.
- **Rules:**
  - Councils differ. Petaling Jaya bans most residential units (built into the screen). Subang Jaya needs a licence. KL's rules are disputed. Selayang's are unpublished.
  - A building's management can lawfully ban short stays. Selangor has studied a 180-night yearly cap since 2025; national guidelines were still being finalised in October 2026.
  - **Response:** before any lease we confirm the council rule and get the building's written consent. Serviced residences are the safest type, but only 7 of the 37 YES units are one; the pilot starts with those.
- **Demand:** a weak season or new supply in the building. Response: a unit 3 months in a row below break-even, after month 3, leaves its lease.
- **Execution:** owners may refuse our maximum rent; cleaning and furnishing may cost more. Response: the low case already uses high costs and the asking rent.
- **Model:**
  - The lease model misses by about RM 274 a month on new buildings (RM 223 in Cheras and Kajang). The tool shows a range (8 in 10 rents fall inside it), not one number.
  - **Our biggest limit:** we assume every unit earns its area's typical Airbnb income for its bedroom count. Our data has no floor, view or condition, so cheap units look better than they are. If income rises even a little with a unit's rent, the YES share falls from 3 in 1,000 to about 1 in 1,000.
  - 26 of the 37 YES units have 4 or 5 bedrooms. Their income is raised up to 1.78× (a factor from few, mostly landed, Airbnb listings), but furniture is costed at the same RM 15,000, a 2–3-bedroom price. Both favour large units. The 37 units sit in only 25 buildings, so one building ban can close several.
  - The lease cost in the decision is the asking rent, which is known. The tested rent model tells us whether that rent is fair, which is our bargaining tool.
  - The result depends mostly on host skill: 3 in 1,000 listings pass for an average host, 20 in 100 for a top-quarter host.
  - For all these reasons we treat the 37 as **viewing candidates, not proven deals**. The pilot is the real test.

---

## Appendix (outside the 5 pages): AI use, main prompts and the work of each member

### A. AI disclosure

- We used Claude Code (an AI coding agent) to write the code, run the analysis and draft text.
- The ZZKS logo was made with Qwen's image generator.
- The team owns the design and every number in this proposal; we checked them against the code outputs.

### B. Main prompts

**Main prompts** (short form; the full list is in docs/prompts_log.md):

| # | Prompt | What it produced |
|---|---|---|
| 1 | Check our plan against every requirement in the brief, in a separate context | 6 gaps found |
| 2 | Recast Project 3 as an operator: one decision per listing | Lease at RM X: YES / close call / NO |
| 3 | Clean the listings; remove re-posts before any split; reproduce the brief's medians | 5,225 re-posts removed; RM 1,800 / RM 1,000 |
| 4 | Score the owner's two simple rules in RM, on random and by-building tests | Building rule RM 224 (known) vs RM 340 (new buildings) |
| 5 | Compare regression, forest, boosting and a neural network; keep the simplest within 1 SE; seal 20% | LightGBM RM 274 vs rule RM 373 |
| 6 | Calibrate the rent range on unseen buildings; measure furnishing within the same building | 8 in 10 rents in range; +24%, not +80% |
| 7 | Find Airbnb income without scraping; test a model against a simple rule | 27 AirROI markets; simple rule kept |
| 8 | Build the screen from the cost of a wrong lease | 37 YES of 13,534 listings |
| 9 | Score the screen against the 3× rule and leasing everything | −RM 239 vs −RM 3,609 vs −RM 16,418 a year |
| 10 | Simulate 430 units in low, base, plan, high and stress cases | Need RM 12.5 m + RM 0.9 m; 0.82×–2.91× |
| 11 | Hand-check the top YES buildings (Sean) | Council and room-let fixes; YES 215 → 37 |
| 12 | Check the shuffling and the intervals (Sean) | Spelling leak in 56 buildings fixed; intervals by building |

### C. Work of each member (equal contribution)

- **Zane Lau (CEO):** the business and proposal idea, with Kaiden.
- **Kaiden See (COO):** data-analysis decisions with Sean, and the business and proposal idea with Zane.
- **Sean Foong (CTO):** data-analysis decisions, with Kaiden.
- **Zakri Cockrell (CMO):** presentation, report structure and design.
