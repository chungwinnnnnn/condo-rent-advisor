# Deck v4 outline and pitch script (8-minute version; rewritten 12 Dec 2026, review round 5)

Deck: `reports/slides/deck_v4.html`, built by `build_deck_v4.py` from `deck_v4_src.html`. Every figure is filled from the same outputs as deck v3 (`build_deck_v3.py`'s fill), so the two decks agree. If an output changes, rebuild both and re-read this script.
Timing: **895 spoken words** at 130 words a minute = 6:53 (target 7:00 or less on paper, leaving room for the 27-second demo video and slide changes inside the 8 minutes). Times are cumulative.
Word count method: words of the paragraphs under "Script" only (slide headings, this header, the table and the Q&A excluded); a word is any whitespace-separated token with a letter or digit, so "RM 1,338" is two words and "3-room" one.
Demo video: `tool_demo.mp4` was re-recorded on 12 Dec (after review round 6) with an asking rent of RM 1,487 (the median ask on slide 7), on the current tool: NO, offer up to RM 919, loses RM 419 a month; pipeline 705 YES in 293 buildings, median payback 33 months. Length 26.7 seconds.

Slides after Questions: 14 References, then four backup slides, shown only if asked: 15 Data sources, 16 Model flow, 17 ROI step by step, 18 Risks.

| # | Slide | Time | Words | Title on screen |
|---|---|---|---|---|
| 1 | Cover | 0:00–0:17 | 37 | A selective Airbnb rental arbitrage company |
| 2 | Problem | 0:17–0:54 | 79 | Most condos lose money on Airbnb once the rent is paid |
| 3 | Solution and Deal Desk demo | 0:54–1:31 | 81 | We lease only units our screen passes, at our price |
| 4 | Test and model | 1:31–2:05 | 73 | We tested our model on sealed buildings |
| 5 | Model selection | 2:05–2:22 | 37 | Our model predicts rent best. The simple rule fails on new buildings |
| 6 | Decision rule | 2:22–3:06 | 97 | YES needs profit at typical income and odds that cover the furniture |
| 7 | Unit economics | 3:06–3:45 | 83 | We make money by paying the owner less, not by charging guests more |
| 8 | Market and competition | 3:45–4:21 | 78 | The market is RM 2.2 bn. Managers earn a fee on every unit; we carry the loss |
| 9 | Go-to-market | 4:21–4:54 | 71 | We test 10 units first, then scale in Seri Kembangan and Cheras |
| 10 | Risks | 4:54–5:38 | 97 | Our biggest risk is one shock that hits every unit |
| 11 | Team | 5:38–5:57 | 41 | Our team has run rentals, fit-outs, a top venue and tech startups |
| 12 | Ask | 5:57–6:53 | 121 | We raise RM 20 million to lease and run 300 condo-type units |

## Script

**1. Cover (0:00–0:17)**

Good morning. We are ZZKS, a selective Airbnb rental arbitrage company. We are asking for RM 20 million, drawn in stages, to lease only the Kuala Lumpur and Selangor condo-type units our screen expects to make money.

**2. Problem (0:17–0:54)**

Rental arbitrage means we lease a unit from its owner, furnish it and let it by the night. The problem is that most condos lose money once the rent is paid. Our screen says no to about 93 of every 100 condo listings in KL and Selangor. It is also getting harder: in 2025 Airbnb listings grew 24.8%, while revenue per listing grew only about 2%. Picking the unit matters more than ever, and that is what we do.

**3. Solution and Deal Desk demo (0:54–1:31)**

Because we carry the loss, we must refuse most units. This is our Deal Desk. Staff type in the area, bedrooms and asking rent. For this Cheras 3-room asking RM 1,487, the answer is no: it loses about RM 419 a month, and the most we would pay is RM 919. It shows where the money goes. This one unit would pay only if we hosted like the top quarter of local hosts. The pipeline lists the units worth a viewing.

**4. Test and model (1:31–2:05)**

Can you trust the screen? We removed re-posts before any split and sealed 2,770 listings in 549 buildings away from training. We read that set once more in a tuning check, so the result is slightly optimistic. In Cheras and Kajang our model misses by RM 223 a month, against RM 283 for the building rule owners use. For Airbnb income, no model beat the simple rule, so we kept the simple rule.

**5. Model selection (2:05–2:22)**

We compared nine methods on buildings each model had not seen. LightGBM misses by RM 304 a month, against RM 391 for the building rule. XGBoost was as good, at RM 310; we kept the simpler choice.

**6. Decision rule (2:22–3:06)**

A good estimate is not yet a decision. We simulate 4,000 years for each unit. We say yes only if the unit makes money at a typical income and the chance of repaying the furniture beats the loss divided by the loss plus the gain. Our 705 picks make RM 849 each in a typical first year, and none loses at typical income. The three-times rule picks better units but finds only 184. The two-times rule has the biggest total, but 31% of its picks lose. Even our picks lose money in 47% of simulated first years.

**7. Unit economics (3:06–3:45)**

Guests pay the market rate. We make money by paying the owner less. For a typical Cheras 3-room, the most we would pay is RM 919, our break-even. The owner asks RM 1,487; even 10% off, RM 1,338, loses money, so we walk away. A typical yes unit makes RM 159 a month after furniture and repays it in 33 months. So we sign 3-year leases, with a 2-year option to renew: a 2-year lease alone would make only RM 13 a month.

**8. Market and competition (3:45–4:21)**

Holiday homes in Malaysia earned RM 2.2 billion in 2025; KL, Selangor and Johor are about RM 1.07 billion. Our obtainable market is RM 13.2 million: base-case guest income in year two from the best 300 of our 705 yes units. About 145 management companies run 6,277 KL listings for a fee, while the owner carries the loss. Individual hosts use one rule: income of 2.5 to 3 times the rent. We price every unit before we sign.

**9. Go-to-market (4:21–4:54)**

We test 10 units first, led by serviced residences, for RM 0.46 million. We scale only if months 4 to 6 reach area-median income, which happens in 89% of base-case runs. Then we sign 24 units a month from month 7 to month 19, most of them in Seri Kembangan and Cheras. By month 24, 176 of the 300 are still running. RM 4.8 million is for expansion into Johor Bahru.

**10. Risks (4:54–5:38)**

Our biggest risk is one shock that hits every unit, such as weak demand or average hosting. If one income level hits all 300 units, the base case falls from 1.12 times to 0.99 times, and 57% of runs lose instead of 9%. The gate then stops about half the runs at 10 units, which caps the loss. Our budget includes RM 1.2 million of risk reserves for rule changes. Leases are company tenancies with the owner's written consent to sublet and an exit clause. We have not modelled Selangor's proposed 180-night cap or 8% service tax.

**11. Team (5:38–5:57)**

Zane runs a vacation rental portfolio and delivered fit-outs at Knight Frank. Sean built planning and optimisation software at Dassault Systèmes. Kaiden founded Tenang and Kemudi and was a startup CTO. Zakri took La Barra Shanghai to the city's top nightclub.

**12. Ask (5:57–6:53)**

We raise RM 20 million. Most of it furnishes the units and pays deposits, staff and marketing. RM 1.2 million is held as risk reserves, RM 1 million builds direct booking and pricing, and RM 4.8 million is kept for a Johor Bahru option. We call the money in stages: RM 0.46 million first for a 10-unit test, the rest only as each gate is met. At month 24, before tax, on the full RM 20 million, the low case returns 0.85 times, the base case 1.12 times, our plan 1.24 times and the top quarter 1.76 times. On the money called, the base case returns 1.24 times and is cash-positive by month 23; 9% of base-case runs lose. Thank you.

## Q&A lines (current numbers; slide numbers are deck v4)
- "How good is the model, exactly?" Slide 5 and backup 16: nine methods on hidden buildings; LightGBM RM 304 a month, XGBoost RM 310, the building rule RM 391. Sealed Cheras + Kajang: RM 223 against RM 283. The sealed set was read once more in a tuning check and its buildings appeared in earlier checks, so the result is slightly optimistic.
- "Where does the money go?" Slide 12, by purpose: furniture RM 10.4 m (sized at RM 25,000 a unit for the low case; the base case uses RM 15,000), deposits and advance rent RM 1.3 m, staff, setup, software and insurance RM 1.3 m, marketing RM 0.8 m, cash buffer RM 2.2 m, risk reserves RM 1.2 m (stress contingency RM 0.2 m and RM 1.0 m for a ban), direct booking, pricing and data RM 1.0 m, and RM 4.8 m for Johor Bahru expansion, used only after KL meets the base case, less RM 3.0 m of net guest income. The lines include RM 3.2 m to grow to 430 units, used only if the first 300 perform like top-quarter hosts. In the base case RM 9.8 m is called; if the 10-unit test fails, only RM 0.46 m.
- "What if the 10-unit test fails?" We stop at 10 units; only RM 0.46 m is called and the stop rule still runs. The test passes in 60% / 89% / 94% / 100% of runs (low / base / plan / top quarter).
- "Why 0.85× on RM 20 m but 0.58× on the money called?" On RM 20 m, money never called counts as returned. On the money called the low case loses more, and it is cash-positive only by month 49, an extrapolation; 27% of low-case runs never are.
- "Why is the top quarter cash-positive by month 3?" Cash-positive means cumulative cash, after everything spent so far, stays above zero. In the top quarter, units earn enough that the scale-up pays for itself from month 3, before the RM 9.8 m is fully called.
- "Why grow to 430 only if the first 300 do very well? Why are returns shown for 300?" Units 301 to 430 sign in months 19 to 24, so by month 24 they have cost furniture and deposits but earned little: month-24 cash falls in every case (base −RM 1.4 m, top quarter −RM 0.2 m). The model stops at month 24, so their later value is not estimated. So we show returns for 300 units and call the growth money only if the first 300 perform like top-quarter hosts.
- "Why RM 4.8 m for Johor Bahru without a costed plan?" We have not modelled Johor yet, and we say so. The money is used only after KL meets the base case, and we size the Johor plan from KL's real results. If KL does not meet the base case, the money is never called and is returned.
- "What if the owner does not renew?" We sign 3 years fixed, with a 2-year renewal option that only we can use, at the same rent. The typical YES unit repays its furniture in 33 months, inside the fixed term; 97% of YES units have repaid it (net of resale) by month 36, against 47% by month 24. Over 60 months the base case returns 3.10× the money called (1% of runs lose) and the low case 1.38× (35% lose); if owners refused to renew after 2 years, 1.76× and 0.76×. Notebooks 03 and 14.
- "With 3-year leases, what does a ban cost?" Without the exit clause, a ban at month 20 would need about RM 2.3 m of reserve; with it, no extra reserve. That is why every lease has the exit clause.
- "Why are the risk reserves only RM 1.2 m?" RM 0.2 m covers the stress test. RM 1.0 m covers a ban at month 20, when all units are live and each lease runs to its end. A ban at month 12 needs no reserve, because only 154 units are signed by then.
- "What if a law change bans short stays while we are tied to the leases?" We have considered that. Our tenancy agreements will include an exit clause so that we can end the lease if a legislative change stops short stays.
- "What if one shock hits every unit?" Slide 10: base case 0.99× on RM 20 m against the headline 1.12×; 57% of runs lose against 9%; the funding need rises to RM 12.5 m. The gate passes in only 49% of those runs, which caps the loss.
- "Did the 12 Dec cost update make the screen look good?" With the 9 Dec costs the screen passes 35 units, against 705 today. Reverting one change at a time: cleaning 349, nights a stay 390, furniture resale 423, lease discount 504, utilities 619, internet 694 (reports/cost_sensitivity.md).
- "Why are the top picks 4-room units?" AirROI income rises steeply with bedrooms; 9 of the 10 Stage 1 units have four rooms, so the test checks that 4-room units earn what AirROI says before we scale into 3-rooms (192 of the best 300 have three rooms).
- "Are returns after tax?" No, before tax. 8% service tax above RM 500,000 a year would take about RM 1.3 m by month 24 (base about 1.05× on RM 20 m; notebook 17, not in the headline model). Corporate tax is not modelled either.
- "What else can go wrong?" Backup 18: 2023 asking rents, area-level Airbnb income, bans and Selangor's 180-night cap, owners refusing short stays, 705 YES units in 293 buildings (we lease the best 300), average hosting; 8% service tax above RM 500,000 a year is not modelled.
- "Does the model flatter the result?" Backup 18: partly, and we say so. Refitting income to AirROI's own 90th percentile takes the base case to 1.04× on RM 20 m with 16% of runs losing; the top quarter falls to 1.29× with every unit at its 75th percentile; a ban at month 18 needs about RM 2.2 m of reserve, not RM 1.0 m; our 103 units would add 64% to Seri Kembangan's listings and our 35 would add 60% to Rawang's 58. These come from notebook 17 (reports/review_estimates.md), one change at a time on notebook 03's model.
- "How many listings do you need to screen?" None to start: the March 2023 file already holds 705 YES units (about 5 in 100), though those listings are more than three years old; live listings must be re-screened. 300 assumes about 4 in 10 owners accept our rent.
