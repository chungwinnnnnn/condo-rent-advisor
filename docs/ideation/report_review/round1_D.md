# Round 1, D (data scientist)

## 1. Wrong or stale numbers

| § | Draft says | Correct | Source |
|---|---|---|---|
| 2 | Borrowed-market areas "can never get a YES" | 6 of 37 YES use a borrowed market (5 nearest town, 1 same council). Only *estimated* areas (about 4 in 10 listings, mostly KL) are capped at close call | screen CSV `rule`; airbnb_demand C4 |
| 2 | AirROI "up to September 2026" | October 2026 (26 of 27 markets) | secondary_data |
| 3 | "opened the sealed test once" | Opened a second time to report only; its buildings were scored in earlier tests (#14, "disclosed in §5", now missing) | rent_tuning T5; log #14 |
| 3 | Random split: rule RM 224 vs model RM 242 | Single lucky split (#12). Repeated CV: RM 224 vs RM 232 | resampling_summary |
| 3 | "176 of 215 were Petaling Jaya flats" | 176 in PJ council areas; 175 apartments, condos or flats | log #40 |
| 5 | Model misses "RM 223 on new buildings" | RM 274 across KL+Selangor (RM 223 is Cheras+Kajang only; 36 of 37 YES are elsewhere) | sealed_test |
| 5 | "pilot targets serviced residences" | Only 7 of 37 YES are serviced residences | screen CSV |
| 4 | "each extra unit adds less (1.97× at 10, 2.10× at 20)" | The multiples rise; the evidence is the shrunk profit of the n-th unit: RM 353 (5th), 183 (10th), 129 (20th) | money_summary |

Checked and correct: 19,991; 5,225; RM 1,800/1,000; 13,534; 2,104; 37/25; −RM 1,059; 70%; G table; RM 12.5 m/13.4 m/0.9 m/6.6 m; use of funds; 2.91/1.63/1.31/0.82×; 4.06/2.00/1.49/0.72×; 98%; −RM 7.6 m; 157,000; 26 of 37 with 4+ rooms (the brief's "33" is not in the CSV: 24 four-room, 2 five-room).

## 2. Proposed changes (ranked)

1. **§3 table row 1 and §5 model bullet: lead with all-area error.** "RM 274 vs RM 373 on unseen buildings, KL and Selangor (Cheras + Kajang: 223 vs 283)"; §5: "misses by about RM 274 a month on new buildings". Space 0.
2. **§3 decision rule: say what YES means.** Add: "A typical YES unit makes RM 155 a month, has a 35% chance of repaying its furniture in year one and pays it back in 26 months: a bet worth taking on average, not a likely profit." +1 line.
3. **§5: furnishing bias.** Replace the 26-of-37 bullet: "26 of the 37 YES units have 4–5 rooms. Their income is raised 1.78× from few, mostly landed, listings, but furniture is costed at RM 15,000, a 2–3-bedroom price. Both favour large units." +0.5 line.
4. **§4 limits: the 0% loss figure.** Add: "0% of runs losing money does not mean low risk: every run redraws the same 37 units, so good and bad units cancel. A shock to all units at once (the stress test) loses money in every run." Replace the 1.97×/2.10× clause with the RM 353/183/129 figures. +1 line.
5. **§2 coverage sentence:** "Areas whose income is only estimated (about 4 in 10 listings, mostly KL) can get at most a close call." Space 0.
6. **§3 test honesty:** "...chose the model before opening the sealed test; a second look only reported a tuned version. Those buildings were used in earlier checks, so fresh listings are the real unseen test." +0.5 line.
7. **§3 checks → agent mistakes the team caught.** "Sean asked for a hand check of the top YES buildings. It found two agent mistakes: the screen ignored council licensing (176 of 215 YES units in Petaling Jaya council areas) and took single rooms for whole units. His questions also found that one building under two spellings leaked into the 'unseen' test." Keep it to rows whose "found by" is Sean (#12, 28–30, 40–41); do not claim session self-checks. +1 line.
8. **§5 rules:** "Only 7 of the 37 YES units are serviced residences; the pilot starts with those." Space 0.
9. **§3 random split:** use repeated-CV RM 224 vs 232. Space 0.
10. **Pay for 1–9:** delete all bracketed file references and "(notebook 03)" (rule 4), about −4 lines; "Ranking score 0.69 vs 0.49" → "0.69 vs 0.49 (0.5 = coin toss)".

## 3. Appendix B, main prompts

| # | Prompt | What it produced |
|---|---|---|
| 1 | List the brief's requirements; check our plan in a separate context | Checklist; 6 gaps |
| 2 | Download Kaggle data, clean, reproduce the brief's medians | 19,991 → 13,626; 5,225 re-posts; RM 1,800/1,000 |
| 3 | Build the owner's simple rules (building RM/sq ft; area median) | Baselines in RM |
| 4 | Test random vs by-building splits, repeated 10 times | Rule RM 224 (known building) vs RM 340 (new) |
| 5 | Compare regression → forest → boosting → neural net; one-SE rule; open sealed test | LightGBM RM 274 vs rule 373 |
| 6 | Calibrate an 80% rent range on unseen buildings | −24% to +34%, 80% coverage |
| 7 | Find Airbnb income without scraping; test a model vs a rule | 27 AirROI markets; RM 343 vs 346, rule kept |
| 8 | Build YES/close/NO from cost of a wrong lease | 37 YES of 13,534; maximum lease |
| 9 | Score the screen against the 3× rule in RM | −RM 239 vs −RM 3,609 typical year |
| 10 | Money: low/base/plan/high, 430 units, stress test | RM 12.5 m need; RM 0.9 m contingency |
| 11 | Hand-check top YES buildings (Sean) | F7, F8; YES 215 → 37 |
| 12 | Check the shuffling and the bootstrap (Sean) | Spelling leak and listing-level bootstrap fixed |

## 4. For the team

- **Suriamas is still a YES** though log #41 names it a room let; hand check calls Desaria Villa (5 of 37 YES) doubtful. Drop, or say so.
- The rent model does not decide YES (asking rent does); decide whether §3 says this up front.
- Log #14 says the sealed-test caveat is "disclosed in §5"; re-add it or fix the log.
- RM 20 m rests on 37 resampled units; I support a staged framing (pilot first, amount unchanged).
- Members' lines are empty.
