# ZZKS pitch: script and Q&A preparation (deck v4)

Deck: `reports/slides/deck_v4.html` (public link: https://claude.ai/artifact/XsYKXvmqVQvgSCTXuTCqgT). Numbers as of 12 Dec 2026 (705 YES run).
The spoken script is the one in `outline_v4.md` (891 words, about 6:51 at 130 words a minute, plus the 27-second demo). Here each slide adds:
**why the slide is there**, **where each number comes from**, and **the questions to expect, with answers**.
If an output changes, re-read this file against the rebuilt deck.

How to use it: one person owns each section in Q&A. Answer with the number first, then the reason, then the limit. Never defend a number harder than the data allows; the brief rewards honest judgement (20%).

---

## The story in one paragraph (for anyone asked "so what is it?")

Most Kuala Lumpur and Selangor condos lose money on Airbnb once the owner's rent is paid. ZZKS leases a unit only when a data screen says it will make money, and only at or below the highest rent the screen allows. The screen combines a rent model (what the lease should cost), Airbnb income by area (what guests pay), cited costs, and a simulation of 4,000 possible years per unit. Of 13,534 condo listings, 705 pass. We raise RM 20 million in stages: 10 units first, scale only if they earn like the area median, and keep reserves for bans and shocks. Base case at month 24: 1.12 times the RM 20 million (1.24 times the money actually called); low case 0.85 times.

---

## 1. Cover (0:00–0:17)

**Say:** Good morning. We are ZZKS, a selective Airbnb rental arbitrage company. We are asking for RM 20 million, drawn in stages, to lease only the Kuala Lumpur and Selangor condo-type units our screen expects to make money.

**Why this slide:** States the business, the owner (our company), the one decision (lease or not, at what rent) and the ask in the first 15 seconds, as the brief asks.

**Key words to be ready to define**
- *Rental arbitrage:* lease long-term from an owner, let short-term to guests, keep the difference.
- *Selective:* the value is in saying NO; we lease about 5 in every 100 listings.
- *Drawn in stages:* investors commit RM 20 m, but only RM 0.46 m is called for the 10-unit test; the rest is called if gates are met.

**Likely questions**
- *"Why condo-type only?"* Landed houses are few in the listings data, and AirROI's income for large units is often landed houses; condos match the lease data we model. Condo-type listings are 13,534 of the 13,592 clean listings.

---

## 2. Problem (0:17–0:54)

**Say:** Rental arbitrage means we lease a unit from its owner, furnish it and let it by the night. The problem is that most condos lose money once the rent is paid. Our screen says no to about 93 of every 100 condo listings in KL and Selangor. It is also getting harder: in 2025 Airbnb listings grew 24.8%, while revenue per listing grew only about 2%. Picking the unit matters more than ever, and that is what we do.

**Why this slide:** Sets up the pain: a typical unit loses money, and supply is outgrowing demand. That makes selection the product.

**Numbers behind it**
- 92.9 NO per 100: notebook 14 on 13,534 condo-type listings (705 YES, 258 close call, 12,571 NO).
- +24.8% listings vs +2.05% revenue per listing: Airbtics Malaysia 2025 market report (national figures, not KL only).
- Hand-check unit: a 900 sq ft Cheras unit leased at RM 1,341 loses about RM 540 a month at typical Airbnb income, even with 10% off the rent (report Section 1).

**Likely questions**
- *"If 93% lose, why does anyone do it?"* Hosts use rules of thumb (income 2–3× rent) on optimistic income figures; managers earn a fee whether the owner profits or not. Our 2× rule check: 31% of its picks lose at typical income (slide 6).
- *"Is 24.8% supply growth KL?"* No, Malaysia-wide (Airbtics). We use it as a direction, not in any calculation.
- *"Your data is from 2023."* Yes: March 2023 asking rents, raised 6.2% by the DOSM rent index to 2026. Airbnb income is current (AirROI to Oct 2026). Live listings must be re-screened before signing.

---

## 3. Solution and Deal Desk demo (0:54–1:28)

**Say:** Because we carry the loss, we must refuse most units. This is our Deal Desk. Staff type in the area, bedrooms and asking rent. For this Cheras 3-room asking RM 1,487, the answer is no: it loses about RM 419 a month, and the most we would pay is RM 919. It shows where the money goes. This one unit would pay only if we hosted like the top quarter of local hosts. The pipeline lists the units worth a viewing.

**Why this slide:** Shows the decision as a product: one input, one verdict, one number to negotiate with. The demo proves the model is usable by staff, not a spreadsheet only the analyst understands.

**What the video shows (27 s)**
1. Cheras (Kuala Lumpur), 3 bedrooms, RM 1,487 (the median Cheras 3-room ask, the same unit as slide 7).
2. NO, "Offer up to RM 919"; profit −RM 419 a month (range −RM 1,740 to +RM 1,138); 25% chance of repaying the furniture in 12 months against a 24% cutoff, but NO anyway because it loses money at typical income.
3. Profit breakdown: income RM 2,179 less host fee, maintenance, cleaning, utilities, furniture wear, lease RM 1,338.
4. Top-quarter host: YES, offer up to RM 2,222, +RM 883 a month, payback 13 months. The point: this unit only works if we host like the best 25%, which we have not proven.
5. Pipeline tab: 705 of 13,534, median RM 159 a month per unit.

**Likely questions**
- *"Why is it NO when the chance (25%) beats the cutoff (24%)?"* Two tests: the unit must make money at typical income AND beat the cutoff. A unit that loses at the typical income is always NO, whatever the odds (team decision, checkpoint 4; logged in docs/decisions.md).
- *"Where does 'offer up to RM 919' come from?"* The highest lease at which the unit breaks even at typical (median) income with base costs. It is our walk-away price.
- *"Can I try it?"* QR code on the Questions slide (the Deal Desk link must be shared publicly first).
- *"Does staff paste a listing?"* No: they type the area, bedrooms and asking rent. No listing site is scraped.

---

## 4. Test and model (1:28–2:02)

**Say:** Can you trust the screen? We removed re-posts before any split and sealed 2,770 listings in 549 buildings away from training. We read that set once more in a tuning check, so the result is slightly optimistic. In Cheras and Kajang our model misses by RM 223 a month, against RM 283 for the building rule owners use. For Airbnb income, no model beat the simple rule, so we kept the simple rule.

**Why this slide:** The brief's core test: a test set the model never saw, compared with a simple rule the owner could use today, with error in RM. It also shows judgement: where a model did not beat the rule (Airbnb income), we used the rule.

**DMD concepts on the slide and what we did**
- *Data cleaning:* rents and sizes stored as text converted; placeholder and extreme values removed; 5,252 re-posts of the same unit removed. 19,991 → 13,592 listings. The cleaned data reproduces the brief's medians exactly (RM 1,800 fully furnished, RM 1,000 not furnished).
- *Duplicates before the split:* otherwise the same unit sits in training and test, and the test looks better than it is (leakage).
- *Sealed test set, split by building:* 20% of buildings (549) held out; no listing from a test building is in training, so the test mimics pricing a building we have never seen. 56 buildings under two spellings ("BSP 21" / "BSP21") were merged first, after Sean found they leaked.
- *Simple baseline:* building RM/sq ft × unit size (fallback: area median). That is what an owner or agent does today.
- *Error in RM:* average absolute miss per month (MAE). 67% of Cheras + Kajang predictions are within ±RM 200, against 50% for the rule.

**Numbers behind it** (reports/sealed_test.md)
- Sealed, all areas: LightGBM RM 274 vs building rule RM 373 vs area rule RM 423.
- Sealed, Cheras + Kajang (2,156 listings in the clean data): RM 223 vs RM 283.
- Airbnb income (reports/airbnb_demand.md): leave-one-out over 26 markets, average of the other markets RM 346 a month vs best model (distance to KLCC) RM 343. Less than 5% better, so the rule stays. Distance to the centre and long-term rents barely predict Airbnb income (R² 0.04).
- "Where to hunt" (footnote): random forest ranks listings likely to be under-priced, AUC 0.69 vs 0.49 for the area rule (0.5 = coin toss); it cuts wasted viewings from RM 8,065 to RM 7,376 per 100 listings.

**Likely questions**
- *"Why is it 'slightly optimistic'?"* The sealed set was read twice (result plus a tuning check), and its buildings appeared in earlier exploratory checks. A clean one-time read would likely be a few RM worse. We say it rather than hide it.
- *"Why test by building and not randomly?"* A random split puts other units of the same building in training, so the model "knows" the building's price. We will screen new buildings, so the by-building test is the honest one. Random-split errors are lower (reported in the proposal).
- *"Why no model for Airbnb income?"* Only 27 markets: too few rows for forests or boosting (they would overfit). Simple and multiple regression were tested and did not beat the average-of-markets rule. Stated as a limit.
- *"Is asking rent the real rent?"* No, asking ≠ agreed. That is why we assume 10% below asking in the base case and the full ask in the low case.

---

## 5. Model selection (2:02–2:19)

**Say:** We compared nine methods on buildings each model had not seen. LightGBM misses by RM 304 a month, against RM 391 for the building rule. XGBoost was as good, at RM 310; we kept the simpler choice.

**Why this slide:** Shows the course's method ladder (simple → multiple regression → random forest → boosting → neural network) tested fairly, and why the chosen model was chosen.

**What the scale means:** Each bar is the average miss, in RM a month, between the predicted and the actual asking rent: shorter is better. RM because the owner understands money, and the lease is our biggest cost. The thick bar is the miss on buildings the model never saw (5-round cross-validation by building, each building hidden once). The thin striped bar is the miss on buildings it learned from. The gap between them is overfitting: the building rule misses RM 175 on buildings it knows and RM 391 on new ones (+123%), which is why the title says the rule fails on new buildings.

**Full table** (development data, 10,822 listings in 2,193 buildings)

| Method | Learned from | Never saw | ± across rounds | Gap |
|---|---|---|---|---|
| Rule: area median | RM 380 | RM 449 | 28 | +18% |
| Rule: building RM/sq ft × size | RM 175 | RM 391 | 34 | +123% |
| Simple linear (size only) | RM 500 | RM 505 | 34 | +1% |
| Multiple linear (log rent) | RM 285 | RM 314 | 14 | +10% |
| Random forest | RM 207 | RM 344 | 16 | +66% |
| Extra trees | RM 246 | RM 359 | 11 | +46% |
| LightGBM (chosen) | RM 201 | RM 304 | 19 | +51% |
| XGBoost | RM 169 | RM 310 | 17 | +84% |
| Neural network | RM 222 | RM 341 | 22 | +54% |

**Likely questions**
- *"Multiple linear regression is only RM 10 worse. Why not the simpler model?"* We used the one-standard-error rule: pick the simplest method whose error is within one standard error of the best. The threshold was RM 313 (RM 304 + the standard error of LightGBM's 5 rounds, about RM 9). Multiple linear, at RM 314, sits just outside it, so LightGBM stays. It is close; on the sealed test LightGBM's lead is larger in Cheras + Kajang (RM 223 vs the rule's RM 283; linear was not re-run on the sealed set). Honest answer: linear regression would be a reasonable choice too; the screen's verdicts would change little.
- *"Why is simple linear worse than the rule?"* Size alone ignores location; a 900 sq ft unit in KLCC and in Semenyih get the same rent.
- *"Why do forests overfit more than linear?"* They can memorise building-level patterns; linear regression cannot. That is exactly what the gap column shows.
- *"Did you tune the models?"* Yes, notebook 11: grids on inner cross-validation for forests, LightGBM, XGBoost and the neural network. No tuned model beat the default LightGBM by more than one standard error, so we kept it (sealed RM 274 vs RM 275).
- *"Neural network?"* Tested; RM 341, no better than forests, harder to explain. Not chosen.

---

## 6. Decision rule (2:19–3:04)

**Say:** A good estimate is not yet a decision. We simulate 4,000 years for each unit. We say yes only if the unit makes money at a typical income and the chance of repaying the furniture beats the loss divided by the loss plus the gain. Our 705 picks make RM 849 each in a typical first year, and none loses at typical income. The three-times rule picks better units but finds only 184. The two-times rule has the biggest total, but 31% of its picks lose. Even our picks lose money in 47% of simulated first years.

**Why this slide:** Turns predictions into a yes/no with the course's cost-of-mistakes cutoff, and benchmarks the decision itself against the rules hosts actually use.

**How the rule works**
- *Monte Carlo simulation:* for each unit, 4,000 possible first years (seed 42), drawing Airbnb income from the area's spread (25th percentile = 0.45 × median, 75th = 1.94 ×) and seasonality, costs between low and high cases, and the lease from the rent model's range.
- *Chance p:* share of simulated years in which 12 months of cash repay the furniture.
- *Cutoff = L ÷ (L + G):* L = loss if wrong = 70% of the furniture (we resell 30%) + 2 months' lease to exit; G = gain if right = average 12-month profit in the years that pay back. YES only if p > cutoff AND the unit makes money at the median income.
- Why that cutoff: a YES is worth taking when p × G > (1 − p) × L, which rearranges to p > L ÷ (L + G) (Lecture 4: set the cutoff by the cost of each mistake, not at 50%).
- Room lets filter: a "unit" priced far below its building's same-bedroom median is probably a single room, so it is capped at close call (this check moved 17 units out of YES).

**Reading the table** (notebook 14, first year)
- *Typical unit:* median first-year profit of one pick. *Expected (mean), all units:* units × average first-year profit. The mean is pulled up by a few high-income draws, which is why the 2× rule's total looks large (+RM 17.2 m) although its typical pick loses RM 239.
- *Lose at typical income:* share of picks with a loss at median income. *Chance a first year loses:* across all simulated years of the picks.
- 2.5× rule (footnote): 497 units, typical +RM 1,481, total +RM 7.7 m, 3% lose.

**Likely questions**
- *"47% of first years lose money. How is that a good screen?"* Year 1 carries the furniture wear and income is volatile. The point is that the typical pick makes money and the expected value is positive; the 47% is why we stage the money, run a stop rule, and show a low case. We put the number on the slide on purpose.
- *"The 3× rule picks better units. Why not use it?"* It finds only 184 units, too few for 300, and every extra unit it rejects is one we would have priced and made money on. Our screen also gives a maximum lease to negotiate with; the rule only says yes or no at the asking rent.
- *"Why 4,000 draws?"* The plan set a stability test: move to 10,000 draws only if more than 1% of verdicts flip. 4,000 passed it.
- *"Why not just take the highest expected value?"* That would pick the 2× rule (+RM 17.2 m expected), where a third of units lose at typical income. Expected value alone hides the downside; we also require profit at the typical income.

---

## 7. Unit economics (3:04–3:41)

**Say:** Guests pay the market rate. We make money by paying the owner less. For a typical Cheras 3-room, the most we would pay is RM 919, our break-even. The owner asks RM 1,487; even 10% off, RM 1,338, loses money, so we walk away. A typical yes unit makes RM 159 a month after furniture and repays it in 33 months. That needs the 2-year lease to renew: over the first lease alone it makes only RM 13 a month.

**Why this slide:** Shows where the margin comes from (the lease price, not a better guest price), and shows the weakness openly: thin margins that depend on renewal.

**Numbers behind it**
- Cost lines (base case, cited): Airbnb host fee 15.5%; cleaning RM 69 a stay, 4 nights a stay (Airbtics 4.6 in KL); utilities RM 300; internet RM 89; maintenance 3% of income; furniture RM 15,000, used up over 36 months, 30% resold; lease 10% below asking; deposit and advance rent 3.5 months.
- RM 159 = median base-case profit of the 705 YES units (10th–90th: RM 34–441).
- 33 months to repay RM 15,000 of furniture; first 24-month lease only (furniture sold at 30% at month 24): RM 13 a month.
- Backup 17 walks one unit line by line (Bukit Cheras Apartment: income RM 2,179, profit RM 298, return 20% a year on RM 17,674 money in).

**Likely questions**
- *"RM 159 a month is tiny. Why bother?"* Per unit it is thin; the business is volume (300 units) and selection. And the return on money in is what matters: about RM 17,700 per unit earns 20% a year in the backup example. The thin margin is exactly why the stop rule and staged money exist.
- *"What if the owner won't renew?"* Then a typical unit roughly breaks even over 2 years. We would ask for a renewal option in each lease; it is a stated risk.
- *"Why not raise nightly prices?"* We assume market-median income; claiming a price premium would be an untested assumption. Upside from better hosting is shown only as the top-quarter case.
- *"Are costs realistic?"* Each is cited (References slide). Cost sensitivity (reports/cost_sensitivity.md): with the older 9 Dec costs only 35 units passed; the biggest single drivers are lease discount and utilities. Costs are checked in the first 10 units before scaling.

---

## 8. Market and competition (3:41–4:16)

**Say:** Holiday homes in Malaysia earned RM 2.2 billion in 2025; KL and Selangor are about RM 0.84 billion. Our obtainable market is RM 13.2 million: base-case guest income in year two from the best 300 of our 705 yes units. About 145 management companies run 6,277 KL listings for a fee, while the owner carries the loss. Individual hosts use one rule: income of 2.5 to 3 times the rent. We price every unit before we sign.

**Why this slide:** Sizes the opportunity (TAM, SAM, SOM) and positions us: managers earn fees without risk; hosts use crude rules; we price risk unit by unit.

**Numbers behind it**
- TAM RM 2.2 bn: DOSM 2025 holiday-homes revenue, Malaysia (71,101 units), via Malay Mail Jul 2026.
- SAM RM 0.84 bn: TAM × KL and Selangor's share of units (27,302 ÷ 71,101). An estimate; it assumes equal revenue per unit.
- SOM RM 13.2 m: guest income in year 2 of our base case (notebook 03).
- 145 managers / 6,277 listings: Airbtics. Rule of thumb 2.5–3×: Truvi ("below 2x, you're very likely losing money").
- Next market: Johor Bahru, about 7,700 listings (AirDNA, Jul 2026). Penang ruled out: new licensing and strata limits (Malay Mail, Aug 2026).

**Likely questions**
- *"SOM is under 2% of SAM. Isn't that small?"* By design: we only take units that pass. Scale comes from more cities (JB option) and fresh listings, not from lowering the bar.
- *"Why not be a manager, earning fees without the risk?"* Managers compete on fees and win units regardless of profitability; our edge only pays if we take the margin. Arbitrage also gives us control of pricing, furnishing and the guest experience.
- *"Couldn't a manager copy your screen?"* The screen is reproducible, but the asset is the per-building track record we build from real results in the first units; we say so on the Ask slide.

---

## 9. Go-to-market (4:16–4:54)

**Say:** We test 10 units first, led by serviced residences, for RM 0.46 million. We scale only if months 4 to 6 reach area-median income, which happens in 89% of base-case runs. Then we sign 24 units a month from month 7 to month 19, most of them in Seri Kembangan and Cheras. By month 24, 176 of the 300 are still running. RM 4.8 million stays unallocated, earmarked for a Johor Bahru option, sized only after KL meets the base case.

**Why this slide:** Shows the plan is staged and testable: a small paid experiment first, a measurable gate, then scale.

**Numbers behind it** (notebook 03, base case)
- Stage 1: the 6 serviced-residence buildings in the best 300 plus the 4 best others. Why serviced residences: they usually sit on commercial land where councils allow short stays (MBPJ licenses only serviced apartments, SOHO and similar), so a ban is less likely.
- Gate: months 4–6 operating cash of RM 30,781 or more (area-median income). Passes in 60% / 89% / 94% / 100% of runs (low / base / plan / top quarter).
- 24 signings a month is an assumption (staff capacity and owner acceptance; about 4 in 10 owners accepting our rent).
- Stop rule: a unit is ended after 3 months in a row below break-even (season-adjusted, so a slow April is not a failure). 124 of 300 hit it by month 24.

**Likely questions**
- *"124 of 300 stopped. Isn't that a disaster?"* It is the stop rule doing its job: units that underperform are ended early instead of bleeding for 2 years. The leases still run to their end (the unit is re-let monthly at 85% of asking), and that cost is in the numbers. Without month-to-month noise in the simulation, the rule exits only true losers, so this is optimistic.
- *"What if the gate fails?"* We stop at 10 units; only RM 0.46 m is called.
- *"Why Seri Kembangan and Cheras?"* That is where the best 300 YES units cluster (103 and 82). A risk: our 103 units would add 64% to Seri Kembangan's 161 Airbnb listings, which could push prices down (backup 18).

---

## 10. Risks (4:54–5:38)

**Say:** Our biggest risk is one shock that hits every unit, such as weak demand or average hosting. If one income level hits all 300 units, the base case falls from 1.12 times to 0.99 times, and 57% of runs lose instead of 9%. The gate then stops about half the runs at 10 units, which caps the loss. A RM 1.0 million reserve covers a ban at month 20. Leases are company tenancies with the owner's written consent to sublet and a break clause. We have not modelled Selangor's proposed 180-night cap or 8% service tax.

**Why this slide:** The base case assumes units do well or badly independently, which diversifies risk. In reality a demand slump or our own average hosting hits all units at once. Showing that case is the most important honesty point in the pitch.

**Numbers behind it**
- Shared shock (notebook 16): one income draw for every unit. Base 0.99× on RM 20 m, 57% of runs lose, funding need rises to RM 12.5 m; the gate passes in 49% of those runs.
- Regulation reserve RM 1.0 m: sized on a ban at month 20 with all units live, each lease held to its end and re-let monthly at 85% of asking. A ban at month 12 needs no reserve (only 154 units signed).
- Petaling Jaya: the MBPJ short-stay guideline is built into the screen: in PJ council areas only service residences and studios can be YES; flats and condos are NO. Added after Sean's hand check found 176 of the first 215 YES units were PJ flats and condos the council does not license (mistakes log #40).
- Not modelled: Selangor 180-night cap (under review, The Star Jan 2026); 8% service tax above RM 500,000 a year (PwC), about RM 1.1 m by month 24, which would take the base case to about 1.06×.

**Likely questions**
- *"What is your worst case?"* Low case 0.85× on RM 20 m (0.58× on the money called); 100% of low-case runs lose money. With a shared shock, base 0.99×. Maximum committed loss is limited by the gate: if the 10-unit test fails, only RM 0.46 m is at risk.
- *"What if Airbnb is banned in KL?"* The reserve covers leases to their end with monthly re-lets; a later ban (month 18) would need about RM 2.2 m, more than the RM 1.0 m reserve (our review estimate, backup 18). The break clause in each lease limits this.
- *"Does the model flatter the result?"* Partly, and we say so: income spread may be wider than AirROI's 90th percentile (refitting gives base 1.03×, 27% of runs losing); no monthly noise makes the stop rule look sharper than it is.

---

## 11. Team (5:38–5:57)

**Say:** Zane runs a vacation rental portfolio and delivered fit-outs at Knight Frank. Kaiden founded Tenang and Kemudi and was a startup CTO. Sean built planning and optimisation software at Dassault Systèmes. Zakri took La Barra Shanghai to the city's top nightclub.

**Why this slide:** Investors back people. Each role maps to a risk: hosting and fit-out (Zane), operations and startups (Kaiden), the model and tool (Sean), guest demand and marketing (Zakri).

**Likely questions**
- *"Who runs day-to-day operations?"* Kaiden as COO. The cost model has cleaning bought per stay (RM 69) and staff at RM 3,000 a month per 25 units.
- *"Have you hosted before?"* Zane runs a vacation rental portfolio; that experience is why the base case assumes an average host, not the top quarter.

---

## 12. Ask (5:57–6:51)

**Say:** We raise RM 20 million. RM 9.8 million is called for KL, starting with the 10-unit test. RM 10.2 million is committed on a trigger: the contingency, the regulation reserve, direct booking and data, the extension to 430 units, which would sign in months 19 to 24, and the unallocated Johor Bahru money. Each part is called only if its trigger is met. At month 24, before tax, on the full RM 20 million, the low case returns 0.85 times, the base case 1.12 times, our plan 1.24 times and the top quarter 1.76 times. On the money called, the base case returns 1.24 times and is cash-positive by month 23; 9% of base-case runs lose. Thank you.

**Why this slide:** The ask, its uses, and the return in four cases with assumptions stated (brief: low and high cases).

**Use of funds**
- Called for KL RM 9.8 m: furniture RM 7.4 m (sized at RM 25,000 a unit for the low case; the base case uses RM 15,000) + other KL costs net of guest income RM 2.4 m. RM 9.8 m = low-case peak need + 20% buffer.
- Committed on a trigger RM 10.2 m: stress contingency RM 0.2 m; regulation reserve RM 1.0 m; direct booking, pricing and data RM 1.0 m; extension to 430 units RM 3.2 m (only if the first units run like a top-quarter host); Johor Bahru option RM 4.8 m unallocated.

**The four cases** (notebook 03, 300 runs a case, month 24, before tax)

| Case | What it assumes | On RM 20 m | On money called | Cash-positive by |
|---|---|---|---|---|
| Low | full asking rent, high costs, RM 25,000 furniture | 0.85× | 0.58× | month 49 (extrapolated; 27% never) |
| Base | average host, median income, base costs, 10% off asking | 1.12× | 1.24× | month 23 |
| Our plan | base + 5 points of occupancy (untested) | 1.24× | 1.50× | month 20 |
| Top quarter | top-quarter host, 15% off asking, low costs | 1.76× | 2.55× | month 3 |

**Likely questions**
- *"Why is the multiple on RM 20 m lower than on money called?"* Money never called is counted as returned at 1.0×, which dilutes the multiple. On the money actually called, the base case returns 1.24×.
- *"1.12× in 2 years is not exciting for an investor."* Month 24 is a wind-down value: deposits back, furniture sold at 30%. Units still running keep earning after month 24 (base: about RM 490,000 operating cash a month in months 22–24). The return shown is conservative by construction.
- *"How are investors repaid?"* From operating cash until their capital is returned; later profit sharing is set in the term sheet.
- *"Why does the extension to 430 lower month-24 cash?"* Units 301–430 sign in months 19–24, so by month 24 they have cost furniture and deposits but earned little; their later value is beyond the model's 24 months. It is called only if the first units run like a top-quarter host.
- *"Why is 'our plan' untested?"* +5 points of occupancy comes from better hosting (pricing, direct booking); we have no data proving we can do it, so it is labelled and the base case does not rely on it.

---

## 13. Questions slide

The QR code opens the Deal Desk (https://claude.ai/artifact/UXYnGJ5wgCK6oyHw9q9MSr). Before the pitch: share the Deal Desk publicly on claude.ai and test the QR code with a phone that is not signed in.

## Backup slides (show only if asked)

- **15 Data:** six sources, one job each. If asked "why AirROI?": no open Malaysian Airbnb dataset exists (Inside Airbnb has no Malaysian city); AirROI gives income, occupancy and seasonality for 27 KL and Selangor markets; AirDNA, Airbtics and bnbcalc are cross-checks.
- **16 Model flow:** six steps; each kept only if it beat a simple rule on unseen data.
- **17 ROI step by step:** one unit line by line, then the company totals. Use it for "show me the maths".
- **18 Risks:** six risks with mitigations and our own review estimates.

## Questions on method and process (any slide)

- *"How did you use AI?"* Claude Code (an AI coding agent) cleaned the data, wrote and ran the analysis, built the tool and drafted text. The team set the decision, chose the data, tests and decision rule, checked every number (seed 42), and logged 47 agent mistakes (proposal Appendix D). Example mistake caught: the agent's first YES list ignored council rules; Sean's hand check found 176 of 215 YES units in Petaling Jaya, where short stays are restricted.
- *"Is it reproducible?"* Yes: every number comes from code in the repository, seed 42; the deck is built from the analysis outputs, so the slides cannot drift from the numbers.
- *"What would change your mind?"* If the 10 test units earn below area median in months 4–6, we stop. If agreed rents are well above 90% of asking, fewer units pass.
- *"What is the single biggest assumption?"* That our units earn the area median Airbnb income. Income comes by area, not by building; we hand-check each building's Airbnb listings before signing, and the 10-unit test measures it.
