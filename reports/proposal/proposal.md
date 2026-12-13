<!-- Master copy: the team Google Doc "DMD Final Project: Rental Arbitrage". This file is a plain-text export of it (12 Dec 2026, after the final review round). Edit the Google Doc, then re-export. -->

<!-- Cover page (page 1 of the Google Doc; Section 1 starts on page 2) -->

# ZZKS

Investor proposal · December 2026

**A selective Airbnb rental arbitrage company.**

We raise RM 20 million, drawn in stages, to lease only the Kuala Lumpur and Selangor condo-type units our screen expects to make money.

**Kaiden See · Sean Foong · Zakri Cockrell · Zane Lau**

Data, Models and Decisions · Asia School of Business

## 1. Executive summary
Rental arbitrage means leasing a condominium on a long-term lease, furnishing it and letting it by the night on Airbnb. In Kuala Lumpur and Selangor, most units lose money once the lease is paid: our modelled hand-check unit, 900 sq ft in Cheras paying RM 1,341 a month, loses about RM 540 a month at a typical Cheras Airbnb's income, and the typical listing would need to out-earn two in three local Airbnbs to break even. ZZKS therefore leases only the few units that pass a data-driven screen. For every listing, the company makes one decision: whether to sign a 3-year lease, with a 2-year renewal option only ZZKS can use, when the owner asks RM X (YES, close call or NO), and the highest rent it should accept. The screen is built into an in-house tool, the ZZKS Deal Desk, which shows each listing's verdict, profit range, payback and highest rent to offer.

The market is large but crowded. Holiday homes in Malaysia earned RM 2.2 billion in 2025 (DOSM). In the same year, Malaysian Airbnb listings grew 24.8% while revenue per listing grew only 2.05% (Airbtics), so the choice of unit now matters more than before. About 145 management firms run 6,277 Kuala Lumpur listings (Airbtics; AirROI counts 296 firms); they charge owners a fee and leave the loss with them. ZZKS carries the loss itself, which is why its edge lies in the units it declines.

ZZKS seeks RM 20 million, called in stages (Section 4). The core RM 9.8 million leases, furnishes and operates the best 300 of the 705 condo-type units its screen passes; the first RM 0.46 million tests 10 units before more is called. At month 24, an average host returns 1.24 times the money called (1.12 times on the full RM 20 million, uncalled money returned) and is cash-positive by month 23 (before tax); the low case returns 0.58 times (0.85 times), and every run loses money. With one income level for every unit, the base case returns 0.99 times on RM 20 million.

## 2. Data sources and assumptions
**Long-term rents (the cost side).** The lease estimates use 19,991 mudah.my rental listings for Kuala Lumpur and Selangor from March 2023 (Kaggle, CC BY 4.0). After placeholder and extreme values were removed, 5,252 re-posts of the same unit were removed before any test, so no unit sits in both training and test data. The cleaned data reproduces the brief's medians exactly (RM 1,800 fully furnished and RM 1,000 not furnished) and leaves 13,592 listings in about 2,700 buildings (13,534 of them condo-type). Cheras and Kajang, including Bandar Mahkota Cheras, hold 2,156 of these, enough to test the area separately.

**Airbnb income (the revenue side).** No open dataset of Malaysian Airbnb results exists; Inside Airbnb covers no Malaysian city. Income therefore comes from AirROI pages for 27 markets in Kuala Lumpur and Selangor up to October 2026, which give the nightly rate, occupancy, seasonality and income by bedroom count. Each listing area is matched to a market through OpenStreetMap area centre points. An area without its own page borrows the page of the nearest town or its city council (102 of the 705 YES units). Where no page fits, about 4 in 10 listings and mostly in Kuala Lumpur, income is estimated and the unit can receive a close call at most.

**Other inputs.** Every 2023 rent is raised by 6.2%, the rise in the DOSM rent index to October 2026. All costs are cited or labelled as assumptions. Base case: the Airbnb host fee (15.5%); cleaning at RM 69 a stay, the median fee company-run KL listings charge guests (AirROI, a proxy for cost), with stays of 4 nights (KL: 4.6 to 5.1, Airbtics, AirROI); utilities RM 300 (assumed) and internet RM 89 a month; maintenance at 3% of income; furniture at RM 15,000 (SpeedHome), used up over 3 years and resold at 30%; a lease 10% below asking; and 3.5 months' rent up front (2.5 refundable, 1 in advance). The low case uses RM 250 cleaning, RM 450 utilities, RM 139 internet, RM 25,000 furniture and the full asking rent.

## 3. Methodology and validation
Three estimates support the decision, each tested on unseen data against a simple rule an operator can use today; the verdict itself uses the asking rent, and the lease model's fair rent flags under-priced listings.

| Part | Method | Simple rule | Result (error in RM a month) |
| ----- | ----- | ----- | ----- |
| What the lease costs | Boosted trees (LightGBM), tested on unseen buildings | Building's RM/sq ft × size | RM 274 vs RM 373 average miss; typical miss RM 170 vs RM 267 (Cheras + Kajang: RM 223 vs RM 283) |
| Where to look for under-priced units | Random forest ranking listings | Area average | Ranking score 0.69 vs 0.49 (0.5 = coin toss) |
| What Airbnb pays in an area | Regression on distance to KLCC | Average of other markets | RM 343 vs RM 346: no better, so the simple rule is kept |

**Test design.** The lease model was tested on both a random split and a split by building. For buildings already in the data, the simple building rule performs as well as the model (RM 224 against RM 232 in Cheras and Kajang, over 10 repeated tests); the model adds value only for new buildings, so the tool blends the two. LightGBM was selected on development data alone (RM 304, against RM 310 for XGBoost). The sealed test was read twice and its buildings had appeared in earlier checks, so its result is slightly optimistic.

**From estimates to a decision.** For each unit, 4,000 possible years are simulated, drawing income (with seasonality), costs and the lease from their ranges. A unit receives YES only if it makes a profit in a normal month and has a high enough chance of repaying its furniture within 12 months. The required chance is the loss if wrong ÷ (loss if wrong + gain if right), where the loss if wrong is 70% of the furniture cost plus two months' lease to exit. A typical YES unit makes RM 159 a month after furniture wear, has a 32% chance of repaying its furniture in the first year and repays it in 33 months, inside the 3-year lease; over a 2-year lease alone it would make about RM 13 a month.

**The decision in money (not yet a test).** No unit has run yet, so each leasing policy is scored on the same simulated first years that built the screen.

| Policy | Units it would lease | Typical first year a unit | Chance of a loss | Expected first year, all its units |
| ----- | ----- | ----- | ----- | ----- |
| ZZKS screen: YES | 705 | +RM 849 | 47% | +RM 11.3 m |
| Published rule: income ≥ 3 × lease (top of 2.5–3×) | 184 | +RM 3,076 | 42% | +RM 3.5 m |
| Lease every listing | 12,752 | −RM 10,298 | 69% | −RM 0.2 m |

Typical is the median year; totals use the average (RM 16,024 a YES unit), which rests on units earning above their area's median. A 2× rule totals more (RM 17.2 m, 1,289 units), but 31% of its picks lose money at a typical income; the 3× rule picks better units but finds only a quarter as many.

**Errors found by the team.** Sean's hand check found that 176 of the first 215 YES units were in Petaling Jaya council areas, which license short stays only in serviced apartments and SOHO-type units, and that some listings were single rooms; 56 buildings under two spellings had also leaked into the new-building test. After these fixes and the 12 December cost update, 705 of the 13,534 condo-type listings pass (5 in 100), in 293 buildings; 262 are in Cheras and Kajang areas, almost all in Cheras (Kajang: 6 of 685).

## 4. Financial projections and use of funds
The financial model simulates the best 300 of the 705 YES units among the March 2023 listings, ranked by expected profit, over 300 runs per case. Stage 1 signs 10 units at month 0; only if their operating cash in months 4–6 reaches the base case at area-median income (RM 30,781) do the other 290 sign, from month 7 at 24 a month (an untested assumption). This gate passes in 60%, 89%, 94% and 100% of runs (low, base, plan, high). One coordinator serves 25 units, and marketing is 7% of guest income (US SBA guide, 7–8%). The money needed for Kuala Lumpur and Selangor, RM 9.8 million, is the 90th-percentile cash need in the low case, gate open, plus 20%. A stress test (an assumed 18% fall in income per listing, marketing at 10%, 18 leases a month, the weaker half of the units) needs RM 10.0 million, which sets the contingency at RM 0.2 million.

| Use of funds | Amount |
| ----- | ----- |
| Furniture (RM 25,000 a unit, low-case sizing) | RM 10.4 m |
| Marketing (7% of guest income) | RM 0.8 m |
| Cash buffer (20% + rounding) | RM 2.2 m |
| Staff, setup, software, insurance | RM 1.3 m |
| Deposits and advance rent | RM 1.3 m |
| Risk reserves | RM 1.2 m |
| Direct booking, pricing and data | RM 1.0 m |
| Johor Bahru expansion | RM 4.8 m |
| Less guest income, net of rent and running costs | −RM 3.0 m |
| Total raise (lines rounded to RM 0.1 m) | RM 20 m |

Return at month 24 on the RM 20 m raise (median of the gated run; deposits and money not called returned, furniture sold at 30% of cost; on the money called in brackets):

| Case | Multiple on RM 20 m (money called) | Runs that lose money | Cash-positive (median month) |
| ----- | ----- | ----- | ----- |
| High (top-quarter host, lease 15% below asking, low costs) | 1.76× (2.55×) | 0% | 3 |
| Company plan (base + 5 points of occupancy, untested) | 1.24× (1.50×) | 2% | 20 |
| Base (average host, lease 10% below asking) | 1.12× (1.24×) | 9% | 23 |
| Low (average host, lease at asking, high costs) | 0.85× (0.58×) | 100% | 49 |

**When investors are repaid.** Investors receive all free cash until the money called is returned. Cash-positive is the month cumulative cash, after all money spent so far, turns positive; the low case reaches it only by about month 49, if leases renew on the same terms, and 27% of its runs never do, so its 0.85× is a wind-down value. All returns are before tax.

**Lease term.** ZZKS signs 3-year leases with a 2-year renewal option that only it can use, at the same rent; the month-24 figures above are the same under any lease of 2 years or more. Over 60 months, the base case returns 3.10 times the money called (1% of runs lose) and the low case 1.38 times (35% lose); if owners refused to renew after 2 years, these would be 1.76 times and 0.76 times. By month 36, 97 in 100 YES units have repaid their furniture, net of resale, against 47 by month 24.

**Staged release.** Of the RM 20 million committed at the outset, RM 9.8 million is called for Kuala Lumpur: RM 0.46 m for Stage 1 and the rest only if the gate passes; otherwise ZZKS stops at 10 units and returns the uncalled money. The other RM 10.2 million is called only on a trigger: the risk reserves (RM 1.2 m), for the stress test and for a ban at month 20 with owners holding us to the leases until they end; the RM 1.0 m for direct booking and pricing; growth to 430 units (RM 3.2 m, included in the lines above), if the first 300 perform like top-quarter hosts; units added in months 19–24 lower month-24 cash in every case, so returns are shown for 300 units; and RM 4.8 m for expansion into Johor Bahru (about 7,700 listings, AirDNA, July 2026), used only after Kuala Lumpur meets the base case and sized from its results.

**Reading these numbers.** A low share of losing runs does not mean low risk. Each unit draws its own income, so good and bad units average out. Hosting skill is shared by every unit, so the case where one income level hits every unit is the fairer picture of a median host: the gate passes in 49% of base-case runs, the base case returns 0.87× on the money called, 57% of runs lose money and the funding need rises to RM 12.5 million, still inside the raise. If short stays are banned at month 12 and owners hold us to the leases, re-letting by the month at 85% of asking ends the base case with a loss of RM 1.9 million. With no month-to-month noise, the stop rule exits only true losers, so every case is optimistic. Later units earn less (median RM 298 a month in the best 300, RM 250 in the best 430), so the plan stops at 300.

## 5. Key risks and mitigation
**Data.** The rents are asking rents rather than agreed rents; the listings date from 2023 and are adjusted by a national index; and the Airbnb figures are area averages rather than results for specific units.

**Regulation.** Council rules differ. Petaling Jaya bans most residential units (already built into the screen), Subang Jaya may require a licence, Kuala Lumpur's rules are disputed and Selayang's are unpublished. Building management can lawfully ban short stays, Selangor has studied a 180-night yearly cap since 2025, and national guidelines were still being finalised in October 2026. Before any lease, ZZKS will confirm the council rule and obtain the building's and the owner's written consent, in a company tenancy with an exit clause. With 3-year leases this clause matters: without it, a ban at month 20 would need about RM 2.3 m of reserve instead of RM 1.0 m. Only 14 of the best 300 are serviced residences, the safest type, in six buildings; Stage 1 takes one in each.

**Demand and execution.** A weak season or new supply can cut income, and our own units add to it: 103 in Seri Kembangan would add about 64% to its 161 Airbnb listings, which the model does not price in. After month 3, any unit below break-even for three months exits. The best 300 need 43% of YES owners to accept our rent. Returns are before tax: 8% service tax above RM 500,000 a year of guest income would take about RM 1.1 m by month 24 (base about 1.06× on RM 20 m, our estimate); corporate tax and management pay are not modelled.

**The model.** The screen is sensitive to costs: putting back all six 12 December cost changes leaves 35 YES units, and any one leaves 349 to 694 (Appendix E). Each unit earns its area's typical Airbnb income for its bedroom count, drawn from a spread whose top end is about 26% above AirROI's own 90th percentile; refitted to it, the base case falls to 1.03× on RM 20 m and 27% of runs lose (top quarter 1.29×, not 1.76×, with every unit at its 75th percentile). If income rises even slightly with rent, the YES share falls from 5.2 to 1.9 in 100. Four- and five-bedroom units make up 91 of the best 300, 43% of their profit and 9 of the 10 Stage 1 units; their uplift (up to 1.78×) rests on few, mostly landed listings, so Stage 1 tests them before scaling into three-bedroom units. A ban at month 18, not 20, costs most: about RM 2.2 m of reserve, cutting the Johor Bahru line to about RM 3.5 m. The YES units are viewing candidates, not proven deals.

## 6. Conclusion
Most condominiums in Kuala Lumpur and Selangor lose money as Airbnb rentals, so ZZKS earns its return from the units it declines. The screen passes 5 in 100 listings, none of which loses money at a typical income (31% of a 2× rule's picks do), although any one pick still has a 47% chance of a first-year loss. The data cannot show whether ZZKS can host above the median; the first RM 0.46 million and 10 units test it before more capital is called.

## Appendix A. AI disclosure
The team used Claude Code, an AI coding agent, throughout the project. The agent downloaded and cleaned the data, wrote and ran the analysis code, built the screening tool, and drafted text and slides for the team to edit. The team set the owner and the decision; chose the data sources, the test design and the decision rule; approved each step before the next began; and is responsible for every number in this proposal. To check the agent's work, the team reproduced the brief's medians, re-ran every number from code with a fixed seed, and hand-checked the top-ranked buildings against real Airbnb listings and council rules. The team logged 47 agent mistakes, the last five found by separate-context reviewer agents in the final review; the largest (Petaling Jaya licensing and rooms listed as units) removed 402 of 1,107 YES units.

## Appendix B. Main prompts
Short form, in the order the analysis was built; the full log is in the project repository (docs/prompts_log.md).

| # | Prompt | What it produced |
| ----- | ----- | ----- |
| 1 | Check the plan against every requirement in the brief, in a separate context | 6 gaps found |
| 2 | Recast Project 3 as an operator: one decision per listing | Lease at RM X: YES / close call / NO |
| 3 | Size the market and the competition from public sources | RM 2.2 bn (DOSM); listings +24.8% vs revenue per listing +2.05%; about 145 firms (Airbtics) |
| 4 | Clean the listings; remove re-posts before any split; reproduce the brief's medians | 5,252 re-posts removed; RM 1,800 / RM 1,000 |
| 5 | Find Airbnb income, a price index and area locations without scraping; cross-check against other sources | 27 AirROI markets matched to areas by OSM centre points; rents +6.2% (DOSM); AirDNA, Airbtics and bnbcalc as a check |
| 6 | Score the owner's two simple rules in RM, on random and by-building tests | Building rule RM 252 (known) vs RM 389 (new buildings) |
| 7 | Compare regression, forest, boosting and a neural network; tune on development data only; seal 20% | LightGBM RM 274 vs rule RM 373; tuning adds nothing |
| 8 | Check the shuffling and the building names (Sean) | Spelling leak in 56 buildings fixed; repeated tests |
| 9 | Predict under-priced listings without seeing the rent (random forest) | Ranking score 0.69 vs 0.49 |
| 10 | Test a demand model against the average of other markets | No better; simple rule kept |
| 11 | Calibrate the rent range on unseen buildings; measure furnishing within the same building | 8 in 10 rents in range; +24%, not +80% |
| 12 | Build the screen from cited costs and the cost of a wrong lease | 215 YES units |
| 13 | Hand-check the top YES buildings (Sean) | Council and room-let fixes; YES 215 → 37 (9 Dec costs); 1,107 → 705 (12 Dec costs) |
| 14 | Score the screen against the 3× rule and leasing everything | First year, all picks: +RM 11.3 m vs +RM 3.5 m vs −RM 0.2 m |
| 15 | Turn the screen into a tool an operator can use on a typed-in listing | Deal Desk tool; verdicts match the screen |
| 16 | Simulate 300 and 430 units in low, base, plan, high and stress cases; pick the size | Units 301–430 lower month-24 cash in every case: need RM 9.8 m + RM 0.2 m; 0.85×–1.76× on RM 20 m; 301–430 gated; RM 4.8 m for Johor Bahru expansion |
| 17 | Size a pilot with a stop rule before the full raise | First stage RM 0.46 m, 10 units, gate at month 6; stop rule after 3 months below break-even |

## Appendix C. Work of each member (equal contribution)
* Kaiden See: shaped the business idea with Zane and the data-analysis decisions with Sean: the selective-leasing model, market sizing and the rule behind each YES or NO.

* Sean Foong: led the data-analysis decisions with Kaiden: cleaning, the split by building, model choice against simple rules, and the hand checks that caught the agent's largest mistakes.

* Zakri Cockrell: structured and designed the report and the pitch: the order of the argument, the slide design and visuals, and plain wording of every number for investors.

* Zane Lau: shaped the business idea and proposal with Kaiden: the arbitrage model, the customer and competitor case, and the staged funding ask.

## Appendix D. Agent mistakes identified
All 47 mistakes made by the AI agent and caught during the project, in the order found. The full log, with the effect of each, is in docs/agent_mistakes_log.md.

| # | Mistake | How it was found | Fix |
| ----- | ----- | ----- | ----- |
| 1 | Size parser read "850 sq.ft." as "850..", dropping all 19,991 rows | Cleaning log showed 0 clean rows | Parser takes the first number |
| 2 | Price-index series labelled from memory after a failed download | Downloaded file was 310 bytes | Label confirmed in DOSM's dictionary |
| 3 | Plan presented team choices as brief requirements; agent was to fill this log itself | Independent review against the brief | Brief vs team choices labelled; team fills the log |
| 4 | Repeated the brief's "~20,000 listings" | Kaggle page checked | File counted: 19,991 rows |
| 5–8 | Four coding errors (date types, label slicing, type clash, name clash) | Crashes and printed output | Fixed in code |
| 9 | Tool used furnished rent as the empty rent, about 37% too high | Compared with actual empty Cheras rents | Reference level set explicitly |
| 10 | Two scripts gave different boosting errors (RM 235 vs RM 258) | Reports disagreed | Proposal quotes one script only |
| 11 | Value claim used a different model from the tool | Team walkthrough of the analysis | Recomputed from repeated tests |
| 12 | All model comparisons rested on one lucky split | Team asked how the data was sampled | Repeated tests by building |
| 13 | Result tables excluded from the repository | A commit was refused | Ignore rule narrowed to data files |
| 14 | "Sealed" test reused an earlier seed, so it was not unseen | Review against Lecture 2 | Disclosed in the proposal |
| 15 | Tool gave two opposite answers for the same unit | Browser test | One decision rule throughout |
| 16 | Draft claimed every model beats the rule in every round | Re-read against results | Wording corrected |
| 17 | Tool map tiles blocked when opened from a file | Team opened it on a laptop | Esri tiles; test counts tiles loaded |
| 18 | Chart labels clipped | Team screenshot | Labels moved inside the chart |
| 19 | Rent range covered only 77% of rents in unseen buildings | Gap review | Calibrated by building: 80% coverage |
| 20 | Slide repeated the overclaim in #16 | Slide review | Reworded |
| 21 | Changing the Doc font removed all bold | Rendered PDF | Bold re-applied |
| 22 | "Use this area" did nothing after a search | Automated browser test | Event handling fixed |
| 23 | Numbers clipped on three slides; demo video out of date | Screenshot of every slide | Layout fixed; video re-recorded |
| 24 | Current area could not be re-selected in the tool | Team, using the tool | Every pin opens the confirm card |
| 25 | Report overstated a partial-furnishing loss (RM 500) | Compared tool chart with report | Recomputed per unit |
| 26 | Gain chart scaled against itself, so it showed nothing | Team screenshot | One shared scale |
| 27 | Scenario presets overwrote the owner's furniture quote | Browser test | Presets leave the quote unchanged |
| 28 | 56 buildings under two spellings leaked into the new-building test | Team asked for a check of the shuffling | Names merged; all tests rerun |
| 29 | Interval resampled single listings, so it was too narrow | Same check | Whole buildings resampled |
| 30 | Early random forest lacked random input subsets | Team asked about the shuffling | Setting matched to later tests |
| 31 | 77 listings had a number as their area; 65 buildings sat in two areas | Re-check of the cleaning | Each building takes one real area |
| 32 | Building rule mixed furnishing levels, inflating empty rents | Tool checked against one building | Rule built on empty-equivalent rents |
| 33 | Reviewer agent wrongly claimed smaller AirROI markets had no figures, leaving 16 usable | Another agent opened the page | Claim corrected; vote changed |
| 34 | Units losing money could show as a close call | Tool demo screenshot | A loss at base case is always NO |
| 35 | Cap on areas without a market page never ran (inside a comment) | Agent re-read the tool code | Code fixed; test extended |
| 36 | Screen compared with an invented "1.5 × lease" rule | Market research | Published 3× rule used |
| 37 | Noisy AirROI bedroom factors inflated large units (up to 3.28×) | Top buildings all in two areas | Capped at 1.78; must rise with rooms |
| 38 | Figures from search summaries not on the cited pages | Each source page opened | Removed; sources listed as checked |
| 39 | Two named developments treated as place names, never YES | First run on the real file | Exceptions added |
| 40 | No council check: 176 of 215 YES units in Petaling Jaya | Team asked for a hand check | Council rule added; YES 215 → 40 (9 Dec costs) |
| 41 | Single rooms listed as whole units ranked at the top | Same hand check | Low rents capped at close call; YES 40 → 37 (9 Dec costs) |
| 42 | Retired figures came back when the report was regenerated | Merging with the team’s Google Doc edits | Google Doc made the master; six figures rechecked |
| 43 | Room-let rule missed Suriamas room lets | Reviewer agent | Rule tightened; YES 722 → 705 |
| 44 | Tool payback added back the whole furniture cost (26 vs 33 months) | Reviewer agent re-ran the tool | Pipeline fixed; tile shows 33 months |
| 45 | Supply growth taken off revenue per listing (−18% double count) | Reviewer agent | Labelled an assumption |
| 46 | Money run ignored the Stage 1 gate | Reviewer agent | Gate modelled; base 1.26× → 1.12× |
| 47 | Pitch script stale (7:22, old numbers) | Reviewer agent | Script rewritten (about 6:50) |

## Appendix E. Cost sensitivity of the screen
YES units among the 13,534 condo-type listings when one 12 December cost change is put back to its 9 December value. The cleaning figure of RM 69 is the fee that company-run listings charge guests, used here as a proxy for the cleaning cost. The count is 35 rather than the 37 in Appendices B and D because the stricter room-let rule of 12 December also applies.

| Cost change put back to its 9 December value | YES units |
| ----- | :---: |
| None (12 December base) | 705 |
| Cleaning RM 69 → RM 100 a stay | 349 |
| Stay 4 → 2.5 nights | 390 |
| Utilities RM 300 → RM 350 a month | 619 |
| Internet RM 89 → RM 99 a month | 694 |
| Furniture resale 30% → 0% | 423 |
| Lease 10% below asking → at asking | 504 |
| All six put back | 35 |
| Stay of 3 nights (other costs as 12 December) | 521 |

### 

## References
Data

* Ariewijaya (2023). *Rent pricing Kuala Lumpur, Malaysia* (mudah.my listings), Kaggle, CC BY 4.0. https://www.kaggle.com/datasets/ariewijaya/rent-pricing-kuala-lumpur-malaysi

* AirROI (2026). Airbnb market data, Kuala Lumpur and Selangor markets. https://www.airroi.com/airbnb-data/malaysia/wilayah-persekutuan-kuala-lumpur/kuala-lumpur and https://airroi.com/airbnb-data/malaysia/selangor

* Department of Statistics Malaysia (2026). Consumer Price Index by subclass (04110, actual rentals). https://open.dosm.gov.my/data-catalogue/cpi_5d

* OpenStreetMap contributors. Area centre points and rail lines, ODbL. https://www.openstreetmap.org

* Inside Airbnb, data coverage (no Malaysian city). https://insideairbnb.com/get-the-data/

Market and competitors

* DOSM via Malay Mail (7 Jul 2026). Malaysia's holiday homes generated RM2.2b in 2025. https://www.malaymail.com/news/malaysia/2026/07/07/malaysias-holiday-homes-generated-rm22b-in-2025-first-official-dosm-data-shows/226686

* Airbtics (2026). Short-term rental market report 2025, Malaysia. https://airbtics.com/short-term-rental-market-report-2025-malaysia

* Airbtics (updated Oct 2026). Top Airbnb management companies in Kuala Lumpur. https://airbtics.com/top-airbnb-management-companies-in-kuala-lumpur-malaysia

* Cross-checks of Kuala Lumpur figures: AirDNA, https://www.airdna.co/vacation-rental-data/app/my/default/kuala-lumpur/overview; Airbtics, https://airbtics.com/annual-airbnb-revenue-in-kuala-lumpur-malaysia/; bnbcalc, https://www.bnbcalc.com/markets/my/kuala-lumpur

* Truvi (updated 30 Jul 2026). Airbnb arbitrage (income-to-lease rule of 2.5–3×). https://truvi.com/blog/airbnb-arbitrage/

* Johor Bahru (expansion market): AirDNA (Jul 2026, 7,715 active listings), https://www.airdna.co/vacation-rental-data/app/my/johor/johor-bahru/overview; bnbcalc, https://www.bnbcalc.com/markets/my/johor; Airbtics, https://airbtics.com/annual-airbnb-revenue-in-johor-bahru-malaysia


Costs

* Airbnb (2026). What are Airbnb service fees? Help Centre article 1857 (most hosts pay 15.5%). https://www.airbnb.com/help/article/1857

* Airbtics (data Oct 2023 to Sep 2024). Starting an Airbnb in Malaysia (furnishing RM 6,697–11,894 by bedroom count). https://airbtics.com/starting-an-airbnb-malaysia/; SpeedHome (updated 2 Nov 2026). How much furnishing a unit is going to cost you (two bedrooms, mid-range RM 15,000–22,000). https://speedhome.com/blog/how-much-furnishing-a-unit-is-going-to-cost-you/; SpeedHome (updated 11 Nov 2026). What is 2+1 deposit in Malaysia? https://speedhome.com/blog/what-is-2-1-deposit-malaysia/; PropertyGuru (updated 2 Feb 2026). Demystifying the 3 types of rental deposits. https://www.propertyguru.com.my/property-guides/demystifying-the-3-types-of-rental-deposits-5115

* AirROI (2026). Kuala Lumpur management companies (median cleaning fee that company-run listings charge guests; 296 firms with 5+ listings; Dec 2025 to Nov 2026). https://www.airroi.com/airbnb-data/malaysia/wilayah-persekutuan-kuala-lumpur/kuala-lumpur/management-companies

* Malaysia4U (updated 29 Jul 2026). Airbnb Malaysia Review 2026 (cleaning about RM 100 a stay in KL). https://malaysia4u.com/review/airbnb; RinggitPlus (2026). Unifi Home 100 Mbps (RM 89 promotional, RM 99 retail). https://ringgitplus.com/en/internet/home-broadband/Unifi-Home-100-Mbps.html

* Buildium (updated 11 Jul 2022). 4 steps for setting your property management marketing budget (US SBA guidance, 7–8%). https://www.buildium.com/blog/setting-your-property-management-marketing-budget-4-steps/

* Airbtics. Kuala Lumpur tourism statistics (average stay 4.6 days, Oct 2023 to Sep 2024). https://airbtics.com/tourism-statistics-kuala-lumpur-my; AirROI Kuala Lumpur page above (average stay 5.1 nights, Nov 2025 to Oct 2026).

* TNB tariff from July 2025, https://www.tnb.com.my/assets/newsclip/23062025a.pdf; GetCostIdea (modified 22 Nov 2026). Average utility costs in Kuala Lumpur (one-bedroom condo: electricity RM 120–220, water RM 10–30 a month). https://getcostidea.com/average-utility-costs-in-kuala-lumpur/; RM 300 for a guest unit is our assumption. PwC (2026). Malaysian Tax Booklet 2026/27: service tax (8%; accommodation operators register above RM 500,000 a year). https://www.pwc.com/my/en/publications/mtb/service-tax.html

Regulation

* Majlis Bandaraya Petaling Jaya (approved 27 Nov 2019, in force 1 January 2020; file dated 2024). Garis panduan rumah penginapan. https://www.mbpj.gov.my/sites/default/files/garis_panduan_rumah_penginapan_mbpj_2024.pdf

* The Star (9 Jan 2026). Cap on short-term rental stays still under review in Selangor. https://www.thestar.com.my/metro/metro-news/2026/01/09/cap-on-short-term-rental-stays-still-under-review-in-sgor

* The Star (26 Oct 2026). Guidelines to regulate short-term rental accommodation being finalised. https://www.thestar.com.my/news/nation/2026/10/26/guidelines-to-regulate-short-term-rental-accommodation-being-finalised

* The Star (24 May 2026). KL's short-term rental crisis: looped and closed. https://www.thestar.com.my/news/focus/2026/05/24/kl039s-short-term-rental-crisis-looped-and-closed

* AirROI. Selangor short-term rental regulations. https://www.airroi.com/airbnb-data/malaysia/selangor/regulations
