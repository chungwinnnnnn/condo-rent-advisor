# Deck v4 outline and pitch script (8-minute version, 12 Dec)

Deck: `reports/slides/deck_v4.html`, built by `build_deck_v4.py` from `deck_v4_src.html`. Every figure is filled from the same outputs as deck v3 (`build_deck_v3.py`'s fill), so the two decks agree. If an output changes, rebuild both and re-read this script.
Timing: 864 spoken words at 130 words a minute = 6:39 (target 7:00 or less on paper, because numbers read aloud take longer; leaving room for the demo video and slide changes inside the 8 minutes). Times are cumulative.

Slides after Questions: References, then three backup slides (model ladder, use of funds, the five risks), shown only if asked.

| # | Slide | Time | Words | Title on screen |
|---|---|---|---|---|
| 1 | Cover | 0:00–0:17 | 36 | A selective Airbnb rental arbitrage company |
| 2 | Problem and ask | 0:17–0:55 | 83 | Most condos lose money on Airbnb once the rent is paid |
| 3 | Solution and Deal Desk demo | 0:55–1:42 | 101 | We lease only condos our screen passes, at our price |
| 4 | Test and model | 1:42–2:16 | 74 | We tested our model on buildings it never saw |
| 5 | Decision rule and policy comparison | 2:16–2:50 | 75 | We say YES only when the chance of profit outweighs the cost of a mistake |
| 6 | Unit economics | 2:50–3:31 | 88 | We make money by paying the owner less, not by charging guests more |
| 7 | Market and competition | 3:31–4:11 | 86 | Managers earn a fee on every unit. We carry the loss |
| 8 | Go-to-market | 4:11–4:46 | 76 | We start in Puchong and Rawang, where most YES units are |
| 9 | Risks | 4:46–5:26 | 87 | Our biggest risk is one shock that hits every unit |
| 10 | Team | 5:26–5:45 | 41 | Our team has run rentals, fit-outs, a top venue and tech startups |
| 11 | Ask | 5:45–6:39 | 117 | We raise RM 20 million to lease and run 300 condos |

## Script

**1. Cover (0:00–0:17)**

Good morning. We are ZZKS, a selective Airbnb rental arbitrage company. We are asking for RM 20 million, drawn in stages, to lease only the Kuala Lumpur and Selangor condos our screen expects to make money.

**2. Problem and ask (0:17–0:55)**

Rental arbitrage means we lease a condo from its owner, furnish it and let it by the night. The problem is that most condos lose money once the rent is paid. Our screen says no to 99.5 of every 100 condo listings in KL and Selangor. It is also getting harder. In 2025 Airbnb supply grew 24.8% but revenue grew only about 2%, so income per listing fell about 18%. Picking the unit matters more than ever, and that is what we do.

**3. Solution and Deal Desk demo (0:55–1:42)**

Our answer is to say no to almost everything. Our owner is ZZKS: for every listing we decide whether to lease, and at what rent. Because we carry the loss, we must refuse most units. This is our Deal Desk. Staff type in the area, bedrooms and asking rent. For this Cheras 3-room asking RM 1,500, the answer is no: it loses about RM 431 a month, and the most we would pay is RM 919. It shows where the money goes. This one unit pays only if we host like the top quarter of local hosts (about RM 872 a month). The pipeline lists the 722 units worth a viewing.

**4. Test and model (1:42–2:16)**

Can you trust the screen? We removed re-posts before any split. We sealed 2,770 listings in 549 buildings and kept them out of all training, so the test is on buildings the model never saw. In Cheras and Kajang our model misses by RM 223 a month on average, against RM 283 for the building rule owners use today. For Airbnb income, no model beat the simple rule, so we kept the simple rule.

**5. Decision rule and policy comparison (2:16–2:50)**

A good estimate is not yet a decision. We simulate 4,000 years for each unit, and we say yes only when the chance of repaying the furniture beats the loss if we are wrong, divided by the loss plus the gain. Across all the units each policy picks, our screen expects about RM 11.6 million in the first year, the common rule of three times the rent RM 3.5 million, and leasing every unit loses about RM 0.2 million. Per unit, the three-times rule picks better units, but it finds only a quarter as many.

**6. Unit economics (2:50–3:31)**

Guests pay the market rate. We make money by paying the owner less. For a typical Cheras 3-room, owners ask RM 1,487. The most we would pay and still say yes is RM 919, so we walk away. When a unit passes, a typical one makes RM 159 a month after furniture in the base case, with RM 15,000 of furniture repaid in 33 months. Nearly half of our picks still lose money in a given first year, so our edge is the portfolio and what we refuse.

**7. Market and competition (3:31–4:11)**

Holiday homes in Malaysia earned RM 2.2 billion in 2025. KL and Selangor are about RM 0.84 billion. Our obtainable market is RM 14.1 million: our base-case guest income in the second year from the best 300 of our 722 yes units. Who else is here? About 145 management companies run 6,277 KL listings. They earn a fee on every unit, and the owner carries the loss. Individual hosts use one rule: income of 2.5 to 3 times the rent. We carry the loss, so we price every unit.

**8. Go-to-market (4:11–4:46)**

We start in Seri Kembangan and Cheras, where most of our best units are: 100 and 86 of the 300. The first lease stage funds 10 units, RM 0.43 million. We then sign about 24 units a month until month 13, and call more only if real income in months 4 to 6 meets the base case. By month 24, 176 of the 300 are still running. Units 301 to 430 come only if we host like the top quarter. Johor Bahru is a year-2 option, only if KL meets the base case and investors vote; Penang is ruled out by its new licensing rules.

**9. Risks (4:46–5:26)**

Our biggest risk is one shock that hits every unit at once, such as weak demand or average hosting. If one income level hits all 300 units, the base case returns 0.91 times, 55% of runs lose money and we would need RM 12.6 million, still inside the raise. Our answer is staged draws: 10 units first, and more only if months 4 to 6 meet the base case. What our data cannot show: agreed rents, since we only have 2023 asking rents; Airbnb income by building; and our hosting skill.

**10. Team (5:26–5:45)**

Zane runs a vacation rental portfolio and delivered fit-outs at Knight Frank. Kaiden founded Tenang and Kemudi and was a startup CTO. Sean built planning and optimisation software at Dassault Systèmes. Zakri took La Barra Shanghai to the city's top nightclub.

**11. Ask (5:45–6:39)**

We raise RM 20 million to lease and run 300 condos. RM 9.6 million runs KL; the rest is contingency, a regulation reserve, direct booking and data, a gated extension to 430 units and a Johor Bahru option, each called only if its trigger happens. The first stage is RM 0.43 million for 10 units. On the full RM 20 million at month 24, the return is 0.88 times in the low case, where most runs lose money, 1.26 times in the base case, 1.42 times on our plan and 2.09 times if we host like the top quarter. In the base case operating cash repays the capital by month 18. On RM 20 million, the low case loses about RM 2.5 million and the base case makes about RM 5.2 million. We lease only the condos our screen expects to make money. Thank you.

## Q&A lines (backup slides 14 to 16 support them)
- "How good is the model, exactly?" Backup 14: nine methods on hidden buildings; LightGBM RM 304 a month, XGBoost RM 310, the building rule RM 391. The sealed set was read once for the result and once in a tuning check, so its result is slightly optimistic.
- "Where does the money go?" Backup 15: low case, RM 24.5 m of uses less RM 4.5 m net guest income = RM 20 m. Furniture at RM 25,000 a unit is our high-end assumption (Airbtics gives RM 6,697 to 11,894). The RM 6.6 m growth reserve stays uncalled until year 3.
- "What else can go wrong?" Backup 16: 2023 asking rents, area-level Airbnb income, council bans and the Selangor cap under review, 722 YES units in 305 buildings (we lease the best 300), average hosting.
- "Why is the low case not lower than 0.82×?" Slide 11 footnote: the RM 7.5 m not called by month 24 (RM 6.6 m growth reserve plus RM 0.9 m contingency) stays with investors and counts as returned.
- "Is there a smaller start?" The first stage is 10 units for RM 0.43 m; more is called only if months 4 to 6 meet the base case. The gate is not modelled in the 300-unit run.
- "How many listings do you need to screen?" None: today's file already holds 722 YES units (5 in 100); 300 assumes about 4 in 10 owners accept our rent.

## To add in the full update (Sean, 12 Dec)
Backup slides, filled from the rerun outputs:
1. Datasets used and the one job each does.
2. High-level flow of the models and the decision taken at each step.
3. ROI calculation: every number used, and a worked example showing the figure at each stage.
