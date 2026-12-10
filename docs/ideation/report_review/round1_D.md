# Round 1, D (data scientist)

## 1. Wrong or stale numbers

| § | Draft | Correct | Source |
|---|---|---|---|
| 2 | Borrowed-market areas "never get a YES" | 6 of 37 YES use a borrowed market; only *estimated* areas (~4 in 10 listings, mostly KL) are capped | screen CSV; airbnb_demand C4 |
| 2 | AirROI "to September 2026" | October 2026 (26 of 27) | secondary_data |
| 3 | Sealed test "opened once" | Second look, report only; buildings scored earlier (#14) | rent_tuning T5 |
| 3 | Random split RM 224 vs 242 | Single lucky split (#12); repeated CV 224 vs 232 | resampling_summary |
| 3 | "176 of 215 were PJ flats" | 176 in PJ council areas; 175 apartments, condos, flats | log #40 |
| 5 | Misses "RM 223 on new buildings" | RM 274 all areas; 223 is Cheras+Kajang, where 1 of 37 YES sits | sealed_test |
| 5 | "Pilot targets serviced residences" | Only 7 of 37 YES are | screen CSV |
| 4 | "Each extra unit adds less (1.97×, 2.10×)" | Multiples rise; evidence is n-th unit profit RM 353/183/129 | money_summary |

All other numbers check out. Note: 26 (not 33) of 37 YES have 4–5 rooms; payback chance median 35%.

## 2. Proposed changes (ranked)

1. **§3 row 1, §5:** "RM 274 vs RM 373 on unseen buildings (Cheras + Kajang 223 vs 283)"; §5 "about RM 274". Space 0.
2. **§3 rule, add:** "A typical YES unit makes RM 155 a month, has a 35% chance of repaying its furniture in year one, and pays back in 26 months: a good bet on average, not a likely profit." +1 line.
3. **§5, replace 26-of-37 bullet:** "26 of 37 YES units have 4–5 rooms. Their income is raised 1.78× from few, mostly landed, listings, yet furniture is costed at RM 15,000, a 2–3-bedroom price. Both favour large units." +0.5 line.
4. **§4 limits, add:** "0% losing runs does not mean low risk: each run redraws the same 37 units, so good and bad units cancel. A shock to all units (the stress test) loses in every run." Use RM 353/183/129 for "adds less". +1 line.
5. **§2:** "Areas whose income is only estimated (about 4 in 10 listings, mostly KL) get at most a close call." Space 0.
6. **§3:** "...chose the model before opening the sealed test; a second look only reported. Those buildings were used in earlier checks, so fresh listings are the true test." +0.5 line.
7. **§3 checks → mistakes the team caught:** "Sean asked for a hand check of the top YES buildings. It found two agent mistakes: no council licensing check (176 of 215 YES in Petaling Jaya council areas) and single rooms taken as whole units. His questions also found a building under two spellings leaking into the 'unseen' test." Claim only rows found by Sean (#12, 28–30, 40–41). +1 line.
8. **§5:** "Only 7 of 37 YES units are serviced residences; the pilot starts with those." Space 0.
9. **§3:** random split RM 224 vs 232. Space 0.
10. **Pay:** delete bracketed file references and "(notebook 03)" (rule 4), about −4 lines; "0.69 vs 0.49 (0.5 = coin toss)".

## 3. Appendix B, main prompts

| # | Prompt | Produced |
|---|---|---|
| 1 | List brief requirements; check plan in a separate context | 6 gaps |
| 2 | Clean Kaggle data; reproduce brief medians | 5,225 re-posts; RM 1,800/1,000 |
| 3 | Build owner's rules (building RM/sq ft; area median) | Baselines in RM |
| 4 | Random vs by-building splits, 10 rounds | Rule RM 224 vs 340 |
| 5 | Regression → forest → boosting → neural net; one-SE; sealed test | RM 274 vs 373 |
| 6 | Calibrate 80% range on unseen buildings | −24%/+34%, 80% |
| 7 | Airbnb income without scraping; model vs rule | 27 markets; rule kept |
| 8 | YES/close/NO from cost of a wrong lease | 37 of 13,534 YES |
| 9 | Screen vs 3× rule in RM | −RM 239 vs −3,609 |
| 10 | Money low/high, 430 units, stress | RM 12.5 m; +0.9 m |
| 11 | Hand-check top YES buildings (Sean) | YES 215 → 37 |
| 12 | Check shuffling, bootstrap (Sean) | Spelling leak fixed |

## 4. For the team

- **Suriamas is still YES** though log #41 calls it a room let; hand check doubts Desaria Villa (5 YES).
- Asking rent, not the rent model, decides YES; say so in §3?
- Log #14 says the sealed caveat is "in §5"; re-add or fix log.
- RM 20 m rests on 37 resampled units; I back a staged framing.
- Members' lines empty.
