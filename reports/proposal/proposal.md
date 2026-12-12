<!-- Master copy: the team Google Doc "DMD Final Project: Rental Arbitrage". This file is a plain-text export of it (12 Dec 2026). Edit the Google Doc, then re-export. -->

**ZZKS: Selective Airbnb Rental Arbitrage in Kuala Lumpur and Selangor**

Data, Models and Decisions · Final Project · Asia School of Business

Kaiden See, Sean Foong, Zakri Cockrell, Zane Lau · December 2026

## 1. The problem and the proposal

Rental arbitrage means leasing a condominium on a long-term lease, furnishing it and letting it by the night on Airbnb. In Kuala Lumpur and Selangor, most units lose money once the lease is paid: our modelled hand-check unit, 900 sq ft in Cheras leased at RM 1,341 a month, loses about RM 540 a month at a typical Airbnb's income, even with the rent negotiated 10% down, and the typical listing would need to out-earn two in three local Airbnbs to break even. ZZKS therefore leases only the few units that pass a data-driven screen. For every listing, the company makes one decision: whether to sign a 2-year lease at the asking rent of RM X (YES, close call or NO), and the highest rent it should accept. The screen is built into an in-house tool, the ZZKS Deal Desk: staff type in a listing and see the verdict, monthly profit with its range, payback and the highest rent to offer.

The market is large but crowded. Holiday homes in Malaysia earned RM 2.2 billion in 2025 (DOSM). In the same year, Airbnb supply grew 24.8% while revenue grew only 2.05% (Airbtics), so the choice of unit now matters more than before. About 145 management firms run 6,277 Kuala Lumpur listings (Airbtics); they charge owners a fee and leave the loss with them. ZZKS carries the loss itself, which is why its edge lies in the units it declines.

ZZKS seeks RM 20 million, called in stages (Section 4). The core RM 9.6 million leases, furnishes and operates the best 300 of the 722 condominiums its screen passes, and the first RM 0.43 million funds 10 units. On the full RM 20 million, the money returned at month 24 is 1.26 times for an average host, 1.42 times under the company's plan and 0.88 times in the low case (99% of runs lose money); an average host repays the capital from operating cash by month 18.

## 2. The data

Long-term rents (the cost side). The lease estimates use 19,991 mudah.my rental listings for Kuala Lumpur and Selangor from March 2023 (Kaggle, CC BY 4.0). After text fields were converted and placeholder and extreme values removed, 5,252 re-posts of the same unit were removed before any test, so no unit sits in both training and test data. The cleaned data reproduces the brief's medians exactly (RM 1,800 fully furnished and RM 1,000 not furnished) and leaves 13,592 listings in about 2,700 buildings (13,534 of them condo-type). Cheras and Kajang, including Bandar Mahkota Cheras, hold 2,156 of these, enough to test the area separately.

Airbnb income (the revenue side). No open dataset of Malaysian Airbnb results exists; Inside Airbnb covers no Malaysian city. Income therefore comes from AirROI pages for 27 markets in Kuala Lumpur and Selangor up to October 2026, which give the nightly rate, occupancy, seasonality and income by bedroom count. Each listing area is matched to a market through OpenStreetMap area centre points. An area without its own page borrows the page of the nearest town or its city council (105 of the 722 YES units). Where no page fits, about 4 in 10 listings and mostly in Kuala Lumpur, income is estimated and the unit can receive a close call at most.

Other inputs. Every 2023 rent is raised by 6.2%, the rise in the DOSM rent index to October 2026. All costs are cited or labelled as assumptions. Base case: the Airbnb host fee (15.5%); cleaning at RM 69 a stay, the median fee of company-run KL listings (AirROI), with stays of 4 nights (Airbtics: 4.6 in KL); utilities RM 300 and internet RM 89 a month; maintenance at 3% of income; furniture at RM 15,000, used up over 3 years and resold at 30%; a lease 10% below asking; and a deposit of 3.5 months' rent. The low case uses RM 250 cleaning, RM 450 utilities, RM 139 internet, RM 25,000 furniture and the full asking rent.

## 3. The analysis and its test

The decision rests on three estimates, each tested against a simple rule an operator can use today, on data the model had not seen.

| Part | Method | Simple rule | Result (error in RM a month) |
| ----- | ----- | ----- | ----- |
| What the lease costs | Boosted trees (LightGBM), tested on unseen buildings | Building's RM/sq ft × size | RM 274 vs RM 373 average miss; typical miss RM 170 vs RM 267; 32% vs 22% within ±RM 100, 56% vs 40% within ±RM 200 (Cheras + Kajang: RM 223 vs RM 283) |
| Where to look for under-priced units | Random forest ranking listings | Area average | Ranking score 0.69 vs 0.49 (0.5 = coin toss); fewer wasted viewings |
| What Airbnb pays in an area | Regression on distance to KLCC | Average of other markets | RM 343 vs RM 346: no better, so the simple rule is kept |

Test design. The lease model was tested on both a random split and a split by building. For buildings already in the data, the simple building rule performs as well as the model (RM 224 against RM 232 in Cheras and Kajang, over 10 repeated tests); the model adds value only for new buildings, so the tool blends the two. LightGBM was selected on development data alone (RM 304, against RM 310 for XGBoost). The sealed test was read twice and its buildings had appeared in earlier checks, so its result is slightly optimistic.

From estimates to a decision. For each unit, 4,000 possible years are simulated (seed 42), drawing income (with seasonality), costs and the lease from their ranges. A unit receives YES only if it makes a profit in a normal month and has a high enough chance of repaying its furniture within 12 months. The required chance is the loss if wrong ÷ (loss if wrong + gain if right), where the loss if wrong is 70% of the furniture cost plus two months' lease to exit. A typical YES unit makes RM 159 a month (after furniture wear: RM 15,000 over 3 years, 30% resold), has a 32% chance of repaying its furniture in the first year and repays it in 33 months.

The decision tested in money. Until the first units produce real Airbnb results, each leasing policy is scored on the same simulated first years.

| Policy | Units it would lease | Typical first year a unit | Chance of a loss | Expected first year, all its units |
| ----- | ----- | ----- | ----- | ----- |
| ZZKS screen: YES | 722 | +RM 849 | 47% | +RM 11.6 m |
| Published rule: income ≥ 3 × lease (top of 2.5–3×) | 184 | +RM 3,076 | 42% | +RM 3.5 m |
| Lease every listing | 12,752 | −RM 10,298 | 69% | −RM 0.2 m |

Per unit, the operators' 3× rule picks better units (a typical first year of RM 3,076 against RM 849), but it finds only a quarter as many. Nearly half of YES units still lose money in a given first year: the screen wins on the portfolio, not on every unit.

Errors found by the team. Sean's hand check found that 176 of the first 215 YES units were in Petaling Jaya council areas, which license short stays only in serviced apartments, and that some listings were single rooms; 56 buildings under two spellings had also leaked into the new-building test. After these fixes and the 12 December cost update, 722 of the 13,534 condo-type listings pass (5 in 100), in 305 buildings; 273 are in Cheras and Kajang areas, almost all in Cheras (Kajang: 6 of 685).

## 4. The money

The financial model simulates 300 units over 300 runs per case: the best 300 of today's 722 YES units, ranked by expected profit, signed in a random order. Leases are signed at 24 a month (an untested assumption), so all units are live by month 13, with one coordinator per 25 units and marketing at 7% of guest income (US SBA guide, 7–8%). The money needed for Kuala Lumpur and Selangor, RM 9.6 million, is the 90th-percentile cash need in the low case plus 20%. A stress test adds, at the same time, 18% lower income per listing, marketing at 10%, 18 leases a month and only the weaker half of the 300 units. It needs RM 10.4 million, which sets the contingency at RM 0.8 million.

| Use of funds | Amount |
| ----- | ----- |
| Furniture (RM 25,000 a unit, low case) | RM 7.5 m |
| Marketing (7% of guest income) | RM 0.5 m |
| Buffer (20% + rounding) | RM 1.6 m |
| Staff, setup, software, insurance | RM 0.7 m |
| Lease deposits (refundable) | RM 1.0 m |
| Contingency (stress test) | RM 0.8 m |
| Regulation reserve (ban at month 12) | RM 1.6 m |
| Direct booking, pricing and data | RM 1.0 m |
| Extension to 430 units (gated) | RM 3.9 m |
| Johor Bahru option (year 2) | RM 3.1 m |
| Less guest income, net of rent and running costs | −RM 1.7 m |
| Total raise (lines rounded to RM 0.1 m) | RM 20 m |

Return at month 24 on the RM 20 m raise (median; deposits and money not called returned, furniture sold at 30% of cost; on the RM 9.6 m called in brackets):

| Case | Multiple | Runs that lose money | Capital repaid from operating cash (median month) |
| ----- | ----- | ----- | ----- |
| High (top-quarter host) | 2.09× (3.27×) | 0% | 6 |
| Company plan (base + 5 points of occupancy, untested) | 1.42× (1.87×) | 0% | 15 |
| Base (average host, lease 10% below asking) | 1.26× (1.54×) | 0% | 18 |
| Low (average host, lease at asking, high costs) | 0.88× (0.74×) | 99% | 43 |

When investors are repaid. Investors receive all free cash until their capital is returned; later profit sharing is set in the term sheet. Operating cash repays the capital called by month 18 for an average host and by month 15 under the company plan. In the low case, it takes until about month 43 if operations continue and leases renew on the same terms (16% of runs by month 36, 71% by month 48). The low case's 0.88× is thus a wind-down value at month 24; operating on recovers the capital later.

Staged release. The RM 20 million is committed at the outset and called in four stages. Stage 1 (RM 0.43 m) funds 10 units, which must meet the base case in months 4–6, season-adjusted, or the company winds down. Stage 2 (the rest of the RM 9.6 m) scales to 300 units, which assumes that about 4 in 10 owners of today's 722 YES units accept our rent (untested). Stage 3 (RM 3.9 m) grows to 430 units only if the first 300 run like a top-quarter host: in the model, units 301–430 cost RM 0.4 m by month 24 for an average host and add RM 3.4 m only for a top-quarter host. Stage 4 (RM 3.1 m) is an option to enter Johor Bahru (about 7,700 listings, growing 17% a year) in year 2, only if Kuala Lumpur meets the base case and investors vote; Penang was rejected because of its new short-stay licensing rules (August 2026). The contingency, the regulation reserve and the RM 1.0 m for direct booking and pricing are called only when needed; the reserve covers a ban at month 12 with owners holding us to the leases, which raises the low-case need, with its buffer, to RM 11.2 m.

Reading these numbers. A 0% share of losing runs does not mean low risk. Each unit draws its own income, so good and bad units average out; if one income level hits every unit at once, the base case returns 0.91×, 55% of runs lose money and the funding need rises to RM 12.6 million, still inside the raise. If short stays are banned at month 12 and owners hold us to the leases, re-letting by the month at 85% of asking ends the base case with a loss of RM 1.5 million. With no month-to-month noise, the model's stop rule exits only true losers, so every case is optimistic. Later units also earn less, because the best are leased first: the median unit makes RM 738 a month among the best 37, RM 301 among the best 300 and RM 250 among the best 430, which is why the plan stops at 300 unless hosting proves better.

## 5. What can go wrong

Data. The rents are asking rents rather than agreed rents; the listings date from 2023 and are adjusted by a national index; the Airbnb figures are area averages rather than results for specific units; and there is no information on floor, view or condition.

Regulation. Council rules differ. Petaling Jaya bans most residential units (already built into the screen), Subang Jaya may require a licence, Kuala Lumpur's rules are disputed and Selayang's are unpublished. Building management can lawfully ban short stays, Selangor has studied a 180-night yearly cap since 2025, and national guidelines were still being finalised in October 2026. Before any lease, ZZKS will confirm the council rule and obtain the building's written consent. Serviced residences are the safest type, but only 16 of the best 300 units (36 of the 722 YES units) are serviced residences; the first stage starts with these.

Demand and execution. A weak season or new supply in a building can cut income; after month 3, any unit below break-even for three consecutive months exits its lease. Owners may refuse the maximum rent, and cleaning and furnishing may cost more than planned; the low case already assumes high costs and the full asking rent.

The model. The lease model misses by about RM 274 a month on new buildings (RM 223 in Cheras and Kajang), so the tool shows a range that holds 8 in 10 rents. The largest limitation is the assumption that every unit earns its area's typical Airbnb income for its bedroom count. Without floor, view or condition data, cheap units look better than they are; if income rises even slightly with a unit's rent, the YES share falls from 5.3 to 2.0 in 100. In addition, 136 of the 722 YES units (95 of the best 300) have four or five bedrooms. Their income uplift (up to 1.78 times) rests on few, mostly landed listings, and their furniture is costed at a two-to-three-bedroom price. The 722 units sit in 305 buildings, so one building ban can close several. Finally, host skill drives the result: 5 in 100 listings pass for an average host, against 35 in 100 for a top-quarter host. The YES units are therefore viewing candidates, not proven deals.

## 6. Conclusion

Most condominiums in Kuala Lumpur and Selangor lose money as Airbnb rentals, so ZZKS earns its return from the units it declines. The screen passes 5 in 100 listings and, in simulation, expects about RM 11.6 million from a first year across its picks, against RM 3.5 million for the operators' 3× rule. Whether ZZKS can operate like a top-quarter host is a question the data cannot answer; the first RM 0.43 million and 10 units test it before further capital is called.

## Appendix A. AI disclosure

The team used Claude Code, an AI coding agent, throughout the project. The agent downloaded and cleaned the data, wrote and ran the analysis code, built the screening tool, and drafted text and slides for the team to edit. The team set the owner and the decision; chose the data sources, the test design and the decision rule; approved each step before the next began; and is responsible for every number in this proposal. To check the agent's work, the team reproduced the brief's medians, re-ran every number from code with a fixed seed, and hand-checked the top-ranked buildings against real Airbnb listings and council rules. The team logged 41 agent mistakes; the largest (Petaling Jaya licensing and rooms listed as units) removed 385 of 1,107 YES units.

## Appendix B. Main prompts

Short form, in the order the analysis was built; the full log is in the project repository (docs/prompts_log.md).

| # | Prompt | What it produced |
| ----- | ----- | ----- |
| 1 | Check the plan against every requirement in the brief, in a separate context | 6 gaps found |
| 2 | Recast Project 3 as an operator: one decision per listing | Lease at RM X: YES / close call / NO |
| 3 | Size the market and the competition from public sources | RM 2.2 bn (DOSM); supply +24.8% vs revenue +2.05%; about 145 firms (Airbtics) |
| 4 | Clean the listings; remove re-posts before any split; reproduce the brief's medians | 5,252 re-posts removed; RM 1,800 / RM 1,000 |
| 5 | Find Airbnb income, a price index and area locations without scraping; cross-check against other sources | 27 AirROI markets matched to areas by OSM centre points; rents +6.2% (DOSM); AirDNA, Airbtics and bnbcalc as a check |
| 6 | Score the owner's two simple rules in RM, on random and by-building tests | Building rule RM 252 (known) vs RM 389 (new buildings) |
| 7 | Compare regression, forest, boosting and a neural network; tune on development data only; seal 20% | LightGBM RM 274 vs rule RM 373; tuning adds nothing |
| 8 | Check the shuffling and the building names (Sean) | Spelling leak in 56 buildings fixed; repeated tests |
| 9 | Predict under-priced listings without seeing the rent (random forest) | Ranking score 0.69 vs 0.49 |
| 10 | Test a demand model against the average of other markets | No better; simple rule kept |
| 11 | Calibrate the rent range on unseen buildings; measure furnishing within the same building | 8 in 10 rents in range; +24%, not +80% |
| 12 | Build the screen from cited costs and the cost of a wrong lease | 215 YES units |
| 13 | Hand-check the top YES buildings (Sean) | Council and room-let fixes; YES 1,107 → 722 (12 Dec costs) |
| 14 | Score the screen against the 3× rule and leasing everything | First year, all picks: +RM 11.6 m vs +RM 3.5 m vs −RM 0.2 m |
| 15 | Turn the screen into a tool an operator can use on a typed-in listing | Deal Desk tool; verdicts match the screen |
| 16 | Simulate 300 and 430 units in low, base, plan, high and stress cases; pick the size | Units 301–430 lose money unless top-quarter: need RM 9.6 m + RM 0.8 m; 0.88×–2.09× on RM 20 m; 301–430 gated; Johor Bahru option, Penang rejected |
| 17 | Size a pilot with a stop rule before the full raise | First stage RM 0.43 m, 10 units; stop rule after 3 months below break-even |

## Appendix C. Work of each member (equal contribution)

* Kaiden See: shaped the business idea with Zane and the data-analysis decisions with Sean: the selective-leasing model, market sizing and the rule behind each YES or NO.

* Sean Foong: led the data-analysis decisions with Kaiden: cleaning, the split by building, model choice against simple rules, and the hand checks that caught the agent's largest mistakes.

* Zakri Cockrell: structured and designed the report and the pitch: the order of the argument, the slide design and visuals, and plain wording of every number for investors.

* Zane Lau: shaped the business idea and proposal with Kaiden: the arbitrage model, the customer and competitor case, and the staged funding ask.

## Appendix D. Agent mistakes identified

All 41 mistakes made by the AI agent and caught during the project, in the order found. The full log, with the effect of each, is in docs/agent_mistakes_log.md.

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
| 40 | No council check: 176 of 215 YES units in Petaling Jaya | Team asked for a hand check | Council rule added; YES 215 → 40 |
| 41 | Single rooms listed as whole units ranked at the top | Same hand check | Low rents capped at close call; YES 40 → 37 |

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

* Airbtics (2026). Top Airbnb management companies in Kuala Lumpur. https://airbtics.com/top-airbnb-management-companies-in-kuala-lumpur-malaysia

* Cross-checks of Kuala Lumpur figures: AirDNA, https://www.airdna.co/vacation-rental-data/app/my/default/kuala-lumpur/overview; Airbtics, https://airbtics.com/annual-airbnb-revenue-in-kuala-lumpur-malaysia/; bnbcalc, https://www.bnbcalc.com/markets/my/kuala-lumpur

* Truvi. Airbnb arbitrage (income-to-lease rule of 2.5–3×). https://truvi.com/blog/airbnb-arbitrage/

* Johor Bahru (year-2 option): AirDNA, https://www.airdna.co/vacation-rental-data/app/my/johor/johor-bahru/overview; bnbcalc, https://www.bnbcalc.com/markets/my/johor; Airbtics, https://airbtics.com/annual-airbnb-revenue-in-johor-bahru-malaysia

* Penang (rejected): Malay Mail (21 Aug 2026). Penang introduces new licensing laws for short-term rentals. https://www.malaymail.com/news/malaysia/2026/08/21/airbnb-crackdown-penang-introduces-new-licensing-laws-for-short-term-rentals/232183; NST (Aug 2026). Penang tightens short-term rental rules. https://www.nst.com.my/amp/news/nation/2026/08/1515917/penang-tightens-short-term-rental-rules-gives-operators-2-month

Costs

* Airbnb Help Centre, article 1857: host service fee (15.5% for most hosts, 2026).

* Airbtics. Starting an Airbnb in Malaysia (furnishing RM 6,697–11,894 by bedroom count), https://airbtics.com/starting-an-airbnb-malaysia/; SpeedHome and PropertyGuru tenancy guides (deposits, furnishing).

* AirROI (2026). Kuala Lumpur management companies (median cleaning fee of company-run listings, Dec 2025 to Nov 2026). https://www.airroi.com/airbnb-data/malaysia/wilayah-persekutuan-kuala-lumpur/kuala-lumpur/management-companies

* Malaysia4U. Airbnb Malaysia Review 2026 (average cleaning fee per stay, about RM 100); Unifi fibre price list (internet).

* US Small Business Administration guidance on marketing budgets (7–8% of revenue), as reported by Buildium.

* Airbtics. Annual Airbnb revenue in Kuala Lumpur (average stay 4.6 nights). https://airbtics.com/annual-airbnb-revenue-in-kuala-lumpur-malaysia

* TNB tariff from July 2025, https://www.tnb.com.my/assets/newsclip/23062025a.pdf; GetCostIdea, average utility costs in Kuala Lumpur, https://getcostidea.com/average-utility-costs-in-kuala-lumpur/ (utilities RM 300 a month).

Regulation

* Majlis Bandaraya Petaling Jaya (2019, in force 1 January 2020). Garis panduan rumah penginapan. https://www.mbpj.gov.my/sites/default/files/garis_panduan_rumah_penginapan_mbpj_2024.pdf

* The Star (9 Jan 2026). Cap on short-term rental stays still under review in Selangor. https://www.thestar.com.my/metro/metro-news/2026/01/09/cap-on-short-term-rental-stays-still-under-review-in-sgor

* The Star (26 Oct 2026). Guidelines to regulate short-term rental accommodation being finalised. https://www.thestar.com.my/news/nation/2026/10/26/guidelines-to-regulate-short-term-rental-accommodation-being-finalised

* The Star (24 May 2026). KL's short-term rental crisis: looped and closed. https://www.thestar.com.my/news/focus/2026/05/24/kl039s-short-term-rental-crisis-looped-and-closed

* AirROI. Selangor short-term rental regulations. https://www.airroi.com/airbnb-data/malaysia/selangor/regulations
