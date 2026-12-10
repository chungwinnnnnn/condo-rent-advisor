**ZZKS: Selective Airbnb Rental Arbitrage in Kuala Lumpur and Selangor**

Investor proposal · Data, Models and Decisions (Final Project 3), Asia School of Business

Kaiden See, Sean Foong, Zakri Cockrell, Zane Lau · December 2026

## 1. The problem and our proposal

Rental arbitrage means leasing a condo, furnishing it and letting it by the night. In KL and Selangor, most units lose money once the lease is paid. ZZKS leases only the few that do not.
- **The ask:** RM 20 million to lease, furnish and run 430 condos, released in stages (§4). The first RM 0.14 million funds a 2-unit pilot.
- **The return:** on the RM 12.5 million the model draws, money back ÷ money in at month 24 is 2.00× in our plan, 1.49× for an average host and 0.72× in the low case, where 98% of runs lose money.
- **The downside:** in 99 of 100 low-case runs, a failed pilot loses less than RM 118,900. At full size, the stress case loses a median RM 7.6 million.
- **The market:** holiday homes in Malaysia earned RM 2.2 billion in 2025 (DOSM). In 2025, Airbnb supply grew 24.8% but revenue only 2.05% (Airbtics), so unit choice now matters more. 145 management firms run 6,277 KL listings (Airbtics); they charge a fee and the owner carries the loss. We carry the loss, so we lease only units that pass our screen.
- **The decision:** for every listing, should ZZKS sign a 2-year lease at RM X? **YES, close call or NO**, plus the most rent we would pay.
- **Why a tool:** a typical 900 sq ft Cheras unit leased at RM 1,341 a month loses about RM 1,000 a month at a typical Airbnb's income. To break even it must out-earn 7 in 10 local Airbnbs.

## 2. The data

**Long-term rents (our cost).** 19,991 mudah.my rental listings for KL and Selangor, March 2023 (Kaggle, CC BY 4.0).
- **Cleaning:** we converted rents and sizes stored as text, dropped placeholder and extreme values, and removed 5,225 re-posts **before** any test, so no unit sits in both training and test data.
- **Check:** the cleaned data reproduces the brief's medians exactly: RM 1,800 fully furnished, RM 1,000 not furnished.
- **Result:** 13,534 high-rise listings in about 2,700 buildings; 2,104 in Cheras and Kajang, enough to test there separately.
- **Furnishing premium:** within the same building, a fully furnished unit rents about 24% (RM 242 a month) more than an empty one, not the raw 80% gap.

**Airbnb income (our revenue).** AirROI pages for 27 markets in KL and Selangor, to October 2026: nightly rate, occupancy, seasonality and income by bedrooms. No open dataset of Malaysian Airbnb results exists (Inside Airbnb covers no Malaysian city).
- **Coverage:** an area without its own page borrows the nearest town's or its council's (6 of the 37 YES units). Where no page fits (about 4 in 10 listings, mostly KL), income is estimated and the unit can get a close call at most.

**Other inputs.** The DOSM rent index rose 6.2% from March 2023 to October 2026, so every lease is raised by 6.2%. Costs are cited: Airbnb host fee 15.5%, cleaning per stay, utilities and internet, maintenance at 3% of income, furnishing RM 9,000–25,000 and a 3.5-month deposit.

## 3. The analysis and its test

The decision has three parts. We tested each against a simple rule an operator can use today, on data the model never saw. The rent model tells us whether an asking rent is fair and sets our negotiating line.

| Part | Our method | Simple rule | Result (error in RM a month) |
|---|---|---|---|
| What the lease costs | Boosted trees (LightGBM), tested on unseen buildings | Building's RM/sq ft × size | **RM 274 vs RM 373** average miss; typical miss RM 170 vs RM 267; 32% vs 22% within ±RM 100, 56% vs 40% within ±RM 200 (Cheras + Kajang: RM 223 vs RM 283) |
| Where to look for under-priced units | Classifier ranking listings | Area average | Ranking score 0.69 vs 0.49 (0.5 = coin toss); fewer wasted viewings |
| What Airbnb pays in an area | Regression on distance to KLCC | Average of other markets | RM 343 vs RM 346: **no better, so we keep the simple rule** |

**Test design.** As the brief asks, we used a random split and a split by building.
- **Known buildings:** the simple building rule matches the model (RM 224 vs RM 232 in Cheras + Kajang, 10 repeated tests). The model helps only for new buildings, so the tool blends the two.
- **Model choice:** we picked LightGBM on development data alone (RM 304; XGBoost RM 310). Plain multiple regression is close (RM 314) and ties in Cheras + Kajang (RM 219 vs RM 223). The sealed test was read once to report the choice and once in a tuning check; its buildings had been used in earlier checks.

**From estimates to a decision.** For each unit we simulate 4,000 possible years (seed 42), drawing Airbnb income from the market's spread, seasonality, costs within their low–high range and the negotiated lease.
- **YES** needs a profit in a normal month and a high enough chance of repaying the furniture within 12 months. The bar is loss if wrong ÷ (loss if wrong + gain if right), where loss if wrong is 70% of the furniture plus 2 months' lease to exit.
- **What YES means:** a typical YES unit makes RM 155 a month, has a 35% chance of repaying its furniture in year one and pays it back in 26 months. It is a positive bet across many units, not a safe profit on any one.

**The decision tested in money.** Until the pilot gives real Airbnb results, we score each policy on the same simulated first years.

| Policy | Units it would lease | Typical first year a unit | Chance of a loss |
|---|---|---|---|
| Our screen: YES | 37 | −RM 239 (about break-even) | 49% |
| Published rule: income ≥ 3 × lease | 184 | −RM 3,609 | 57% |
| Lease every listing | 12,752 | −RM 16,418 | 79% |

The 165 extra units the 3× rule takes lose RM 3,947 in a typical year, against RM 239 for ours: about RM 3,700 saved a unit, if cheaper units also earn less on Airbnb.

**Agent mistakes the team caught.**
- **No council check:** Sean's hand check of the top YES buildings found 176 of the first 215 YES units in Petaling Jaya council areas, which license short stays only in serviced apartments and similar units. It also found single rooms advertised as whole units.
- **A leak in the new-building test:** 56 buildings appeared under two spellings, so some test buildings had been seen in training, and one lucky split flattered the simple rule. We merged the names and moved to repeated tests.

After the fixes, **37 of 13,534 listings pass** (3 in 1,000), in 25 buildings. Only 1 of the 2,104 in Cheras and Kajang passes.

## 4. The money

- **Model:** 430 units, 300 simulated runs per case. Each run draws 430 units, with repeats, from today's 37 YES units, so we assume future YES units resemble today's.
- **Operations:** 24 leases signed a month (untested), so all units are live by month 18; one coordinator per 25 units; marketing at 7% of guest income (US SBA guide, 7–8%).
- **Funding need:** RM 12.5 million, the 90th-percentile cash need in the low case (lease at asking, furniture RM 25,000 a unit, cleaning RM 250 a stay) plus 20%.
- **Stress test:** the low case plus income per listing 18% lower (the supply-versus-revenue gap in §1), marketing at 10%, 18 leases a month and only the weaker half of today's YES units. It needs RM 13.4 million, so the contingency is RM 0.9 million.

| Use of funds | Amount |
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

**Return at month 24 on the RM 12.5 m drawn** (median; deposits returned, furniture sold at 30% of cost):

| Case | Multiple | Runs that lose money |
|---|---|---|
| High (top-quarter host) | 4.06× | 0% |
| Our plan (lease 15% below asking, our cost levers, average demand) | 2.00× | 0% |
| Base (average host) | 1.49× | 0% |
| Low (average host, lease at asking, high costs) | 0.72× | 98% |

**Release in stages.** The RM 20 million is committed upfront and paid out in stages:
- **Stage 1, RM 0.14 m: 2 units,** serviced residences first (§5). Both must break even in months 4–6 (season-adjusted) to pass the month-7 gate: a 30% chance for an average host, 62% for a top-quarter host. If they fail, we wind down.
- **Stage 2, RM 0.46 m: 10 units,** best-ranked first, paid only if stage 1 passes; stage 3 is paid only if these break even.
- **Stage 3, the rest of the RM 12.5 m plus the RM 0.9 m contingency: up to 430 units,** funded as new listing files yield YES units. At today's rate (37 of 13,534), 430 units need about 157,000 listings screened.
- **Stage 4, RM 6.6 m: new cities,** only after stage 3 units earn at least the base case.

**Reading these numbers.** "0% of runs lose money" does not mean low risk. Each run redraws today's 37 units, so good and bad units average out; a shock that hits every unit at once, as in the stress test, loses money in every run. Later units will also earn less, because the best come first: the 5th-best unit is expected to make RM 353 a month in the base case, the 10th-best RM 183 and the 20th-best RM 129. To beat the average host, we lease below asking (our maximum rent is the negotiating line), furnish at the low end of the cost range, run cleaning and pricing across clusters of units, and choose buildings where guests already stay.

## 5. What can go wrong

- **Data:** asking rents, not agreed rents; 2023 listings raised by a national index; Airbnb figures are area averages, not our units; no floor, view or condition.
- **Rules:** Petaling Jaya bans most residential units (built into the screen); Subang Jaya may need a licence; KL's rules are disputed; Selayang's are unpublished. Building management can lawfully ban short stays. Selangor has studied a 180-night yearly cap since 2025, and national guidelines were still being finalised in October 2026. **Response:** before any lease we confirm the council rule and get the building's written consent. Serviced residences are the safest type, but only 7 of the 37 YES units are one; the pilot starts with those.
- **Demand:** a weak season or new supply in the building. **Response:** after month 3, a unit below break-even for 3 months in a row exits its lease.
- **Execution:** owners may refuse our maximum rent; cleaning and furnishing may cost more. The low case already uses high costs and the asking rent.
- **Model:**
  - The lease model misses by about RM 274 a month on new buildings (RM 223 in Cheras and Kajang). The tool shows a range that holds 8 in 10 rents, not one number.
  - **Our biggest limit:** every unit is assumed to earn its area's typical Airbnb income for its bedroom count. With no floor, view or condition data, cheap units look better than they are. If income rises even slightly with a unit's rent, the YES share falls from 3 in 1,000 to about 1 in 1,000.
  - 26 of the 37 YES units have 4 or 5 bedrooms. Their income is raised up to 1.78× (a factor from few, mostly landed, listings), while furniture stays at the RM 15,000 base, a 2–3-bedroom price. Both favour large units. The 37 units sit in only 25 buildings, so one building ban can close several.
  - Host skill drives the result: 3 in 1,000 listings pass for an average host, 20 in 100 for a top-quarter host.
  - We therefore treat the 37 as **viewing candidates, not proven deals**.

## 6. Conclusion

Most condos in KL and Selangor lose money as Airbnb rentals, so ZZKS earns its return from the units it turns down. Our screen passes 3 in 1,000 listings and, in simulation, loses about RM 3,700 a unit a year less than the operators' 3× rule. Whether ZZKS can run units like a top-quarter host is the question the data cannot answer. The staged release lets investors test it with a RM 0.14 million pilot before committing the rest.

---

## Appendix (outside the 5 pages): AI use, main prompts and the work of each member

### A. AI disclosure

We used Claude Code, an AI coding agent, throughout the project. The team chose the business question, made every design decision and is responsible for every number in this proposal.
- **What the agent did:** downloaded and cleaned the data, wrote and ran the analysis code, built the screening tool, and drafted text and slides for us to edit.
- **What the team did:** set the owner and the decision; chose the data sources, the test design and the decision rule; and approved each step before the next began.
- **How we checked the agent:** we reproduced the brief's medians, re-ran every number from code with a fixed seed, and hand-checked the top-ranked buildings against real Airbnb listings and council rules. We logged 41 agent mistakes; the largest (Petaling Jaya licensing and rooms listed as units) cut the result from 215 YES units to 37.

### B. Main prompts

Short form, in the order we built the analysis; the full log is in our repository (docs/prompts_log.md).

| # | Prompt | What it produced |
|---|---|---|
| 1 | Check our plan against every requirement in the brief, in a separate context | 6 gaps found |
| 2 | Recast Project 3 as an operator: one decision per listing | Lease at RM X: YES / close call / NO |
| 3 | Clean the listings; remove re-posts before any split; reproduce the brief's medians | 5,225 re-posts removed; RM 1,800 / RM 1,000 |
| 4 | Find Airbnb income and a price index without scraping | 27 AirROI markets; rents +6.2% to 2026 |
| 5 | Score the owner's two simple rules in RM, on random and by-building tests | Building rule RM 252 (known) vs RM 389 (new buildings) |
| 6 | Compare regression, forest, boosting and a neural network; tune on development data only; seal 20% | LightGBM RM 274 vs rule RM 373; tuning adds nothing |
| 7 | Check the shuffling and the building names (Sean) | Spelling leak in 56 buildings fixed; repeated tests |
| 8 | Predict under-priced listings without seeing the rent (logistic step) | Ranking score 0.69 vs 0.49 |
| 9 | Test a demand model against the average of other markets | No better; simple rule kept |
| 10 | Calibrate the rent range on unseen buildings; measure furnishing within the same building | 8 in 10 rents in range; +24%, not +80% |
| 11 | Build the screen from the cost of a wrong lease | 215 YES units |
| 12 | Hand-check the top YES buildings (Sean) | Council and room-let fixes; YES 215 → 37 |
| 13 | Score the screen against the 3× rule and leasing everything | −RM 239 vs −RM 3,609 vs −RM 16,418 a year |
| 14 | Turn the screen into a tool an operator can use on a pasted listing | Deal Desk tool; verdicts match the screen |
| 15 | Simulate 430 units in low, base, plan, high and stress cases | Need RM 12.5 m + RM 0.9 m; 0.72×–4.06× on money drawn |
| 16 | Size a pilot with a stop rule before the full raise | RM 0.14 m, 2 units; gate passed 30% / 62% |

### C. Work of each member (equal contribution)

- **Kaiden See:** shaped the business idea with Zane and the data-analysis decisions with Sean: the selective-leasing model, market sizing and the rule behind each YES or NO.
- **Sean Foong:** led the data-analysis decisions with Kaiden: cleaning, the split by building, model choice against simple rules, and the hand checks that caught the agent's largest mistakes.
- **Zakri Cockrell:** structured and designed the report and the pitch: the order of the argument, the slide design and visuals, and plain wording of every number for investors.
- **Zane Lau:** shaped the business idea and proposal with Kaiden: the arbitrage model, the customer and competitor case, and the staged funding ask.
