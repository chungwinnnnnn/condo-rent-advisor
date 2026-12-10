# Round 1, G (grader)

## 1. Grade: 73/100 (51/70 written parts, scaled)
- **Business case 17/25:** the problem is honest and money has low/high cases. But there is no market size, RM 6.6 m of RM 20 m is idle, and 430 units rest on 37.
- **Analysis 20/25:** the core design is sound. The report has no median error and no ±RM 100. It hides that multiple regression ties boosting in Cheras + Kajang (RM 219 vs 223).
- **Judgement 14/20:** the limits are strong. But the agent's mistakes are not called the agent's, two claims do not match the outputs, the body has file tags, and the member lines are empty.

## 2. Changes (ranked)
1. **Appendix:** add member lines (rule 6), the AI disclosure (rule 7) and the prompts in §3 below. *Cost 0.*
2. **§3 checks → "Mistakes our AI agent made, and how we caught them."** Add: "The agent used the wrong reference level, which made 'empty' rents 37% too high. We caught it against real empty Cheras units. 56 buildings had two spellings, so some 'new' test buildings had been seen. We merged them and reran every test." (log #9, #28). *+2 lines.*
3. **§3 table:** add "typical miss RM 141 vs RM 199; 37% vs 25% within ±RM 100" (model_comparison.csv). *+1 line.*
4. **§3 methods:** "opened the sealed test once" is wrong (rent_tuning T5). Replace with: "We opened the sealed test once to choose, and once more only to report. Plain multiple regression came close (RM 314 vs 304) and ties in Cheras + Kajang (RM 219), so boosting gains little." *+1 line.*
5. **§4, after returns:** "One unit's first year is close to a coin flip (49%). Across 430 units the average counts: RM 19,444 a unit. Without them, read the low case." *+2 lines.*
6. **§3 "saves RM 3,700":** this matches the 3× rule's 165 extra picks, not the table's 184 (a gap of RM 3,370). Replace with: "The 165 units the 3× rule adds lose RM 3,947 in a typical year, against RM 239 for ours." *Cost 0.*
7. **§2:** "Furnishing adds 24% to long-term rent within the same building, not the raw 80%, so it rarely pays for long-term tenants. Airbnb guests require it." *+1 line.*
8. **Pay for 1–7:** delete every [file] tag, put the cost bullets on one line, and delete line 113 and the "10-unit model" bullet. *About −9 lines.*
9. **Use of funds:** the rounded lines add up to RM 20.1 m. Add "(rounded)" and define the multiple: "money back at month 24 ÷ money raised". RM 20 m multiples are derived, not in money_summary. *Cost 0.*
10. **§3:** "176 … Petaling Jaya flats" → "176 of 215 were in Petaling Jaya, nearly all ordinary apartments, condos or flats" (log #40). *Cost 0.*

## 3. Appendix B, main prompts
| # | Prompt | What it produced |
|---|---|---|
| 1 | Check our plan against the brief in a separate context | 6 gaps |
| 2 | Recast Project 3 as an operator: one decision per listing | Lease at RM X: YES / close / NO |
| 3 | Clean the data; remove re-posts before splitting; reproduce the medians | 5,225 re-posts; RM 1,800 / 1,000 |
| 4 | Find Airbnb income without scraping | AirROI, 27 markets; DOSM +6.2% |
| 5 | Score the owner's two rules in RM | RM 283 and RM 350 |
| 6 | Random and by-building tests; seal 20% | 2,770 sealed listings |
| 7 | Model ladder; simplest within 1 SE | LightGBM RM 223 vs 283 |
| 8 | Calibrate ranges; within-building furnishing premium | 80% coverage; +24% |
| 9 | Screen with a cost-of-mistakes cutoff | 37 YES of 13,534 |
| 10 | Screen vs 3× rule vs lease everything | −RM 239 / −3,609 / −16,418 |
| 11 | Simulate 430 units, low to high, plus stress | RM 12.5 m; 0.82×–2.91× |
| 12 | Hand-check top YES buildings | YES 215 → 37 |

## 4. For the team
- **RM 20 m vs 37 YES units.** 430 units need about 157,000 listings screened, and the file has 19,991. Suggest "committed in stages": RM 0.46 m for 10 units, then the next draw only if months 4–6 break even.
- The base case's 0% loss rests on a few very good units (change 5).
- The deck's SOM is RM 1.4 m a year, small against RM 20 m. Include TAM/SAM?
- Confirm with the instructor that an operator still counts as Project 3.
