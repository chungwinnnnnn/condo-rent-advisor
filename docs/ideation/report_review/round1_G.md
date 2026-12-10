# Round 1, G (grader): proposal_v2_draft.md

## 1. Grade: 73/100 (51 of the 70 written points, scaled; pitch and questions not graded)
- **Business case 17/25:** clear, honest problem and a full low/base/plan/high money case, but no market size, RM 6.6 m of RM 20 m idle, and a 430-unit raise built on 37 units.
- **Analysis 20/25:** dedup before split, random + by-building tests, sealed test, B1/B2, ranges, and the decision tested in money. Missing: median error and ±RM 100. Not reported: multiple regression ties boosting in Cheras + Kajang (RM 219 vs 223, model_comparison.csv).
- **Judgement 14/20:** limits are strong. But the agent's mistakes are not named as the agent's, two claims do not match the outputs (below), file tags are in the body, and the member lines are empty.

## 2. Changes, ranked by grade impact
1. **Appendix:** fill one line per member (README rule 6), add the AI disclosure (rule 7), and replace the prompts table with §3 below. *Cost: 0 (outside the 5 pages).*
2. **§3 "Our own checks found real errors":** retitle as "**Mistakes our AI agent made, and how we caught them**". Keep #40–41 and add: "The agent read the wrong reference level, so 'empty' rents came out 37% too high; we caught it by comparing with real empty Cheras units (log #9). 56 buildings had two spellings, so 'unseen' test buildings were partly seen; merged and all tests rerun (#28)." *Cost: +2 lines.*
3. **§3 table, row 1:** add "typical miss RM 141 vs RM 199; 37% vs 25% within ±RM 100" (model_comparison.csv, new-building, Cheras + Kajang). *Cost: +1 line.*
4. **§3 "Methods tried":** "opened the sealed test once" is wrong (rent_tuning T5 opened it a second time, to report only). Replace with: "We chose on development data alone. We opened the sealed test once to choose and once more only to report. A plain multiple regression came close (RM 314 vs 304) and does as well in Cheras + Kajang (RM 219), so the gain from boosting is small." *Cost: +1 line.*
5. **§4, after the returns table:** explain why the base case shows 0% loss runs when one YES unit has a 49% chance of a loss: "One unit's first year is close to a coin flip. Across 430 units the average counts, and the average YES unit earns RM 19,444 in year 1 because a few units do very well. If those few do not appear, read the low case." *Cost: +2 lines.*
6. **§3 "Against the 3× rule":** RM 3,700 compares the rule's 165 *extra* picks (−RM 3,947), not the table's 184 (−RM 3,609, a gap of RM 3,370). Replace with: "The 165 units the 3× rule adds, and the screen rejects, lose RM 3,947 in a typical year, against RM 239 for our picks." *Cost: 0.*
7. **§2, link to Project 3:** add "Furnishing adds only 24% to long-term rent in the same building, not the raw 80% (prelim_findings §3), so furnishing for long-term tenants rarely pays; for Airbnb guests it is required." This gives the brief's furnishing question and the reason for the pivot. *Cost: +1 line.*
8. **Pay for 1–7:** delete every [file] tag (rule 4); put the six cost bullets on one line; delete line 113 ("On the RM 12.5 million…"); delete the "10-unit model" bullet (it says "adds less" while the multiples rise). *Saves about 9 lines.*
9. **§4 use of funds:** the rounded lines add up to RM 20.1 m. Add "(lines rounded)" and define the multiple: "money back at month 24 ÷ money raised". Note: the RM 20 m multiples are derived ((20 + month-24 cash) ÷ 20) and are not printed in money_summary. *Cost: 0.*
10. **§3:** "176 … were Petaling Jaya flats" → "176 of 215 were in Petaling Jaya, nearly all ordinary apartments, condos or flats" (log #40). *Cost: 0.*

## 3. Proposed Appendix B, main prompts
| # | Prompt (short) | What it produced |
|---|---|---|
| 1 | List the brief's requirements; check our plan in a separate context | Checklist; 6 gaps found |
| 2 | Recast Project 3 as an operator: one decision per listing | Lease at RM X: YES / close call / NO |
| 3 | Clean the Kaggle file; remove re-posts before any split; reproduce the brief's medians | 5,225 re-posts; RM 1,800 / 1,000 |
| 4 | Find Airbnb income without scraping; bring 2023 rents to today | AirROI, 27 markets; DOSM +6.2% |
| 5 | Score the owner's rules (building RM/sq ft; area median) in RM | B1 RM 283, B2 RM 350 (Cheras + Kajang) |
| 6 | Test random and by-building splits; seal 20% | 2,770 sealed listings, 549 buildings |
| 7 | Compare regression, forest, XGBoost, LightGBM, neural net; keep the simplest within 1 SE | LightGBM RM 223 vs RM 283 |
| 8 | Calibrate the range on hidden buildings; furnishing premium within building | 80% coverage; +24%, not +80% |
| 9 | Build the screen with a cost-of-mistakes cutoff and the most rent we would pay | 37 YES of 13,534 |
| 10 | Score the screen against the 3× rule and leasing everything | −RM 239 vs −RM 3,609 vs −RM 16,418 |
| 11 | Simulate 430 units: low, base, plan, high and a stress case | Need RM 12.5 m; 0.82×–2.91× |
| 12 | Hand-check the top YES buildings; log the agent's mistakes | Council and room-let fixes; YES 215 → 37 |

## 4. For the team
- **RM 20 m vs 37 YES units.** 430 units need about 157,000 listings screened, and the file has 19,991. RM 6.6 m (33%) is idle. Agent advice: keep RM 20 m but frame it as **committed in stages**: RM 0.46 m for the first 10 units (money_summary curve), with the next draw only if months 4–6 reach break-even. Most investors have RM 1 m each.
- The base case's 0% loss rests on the long upper tail of Airbnb income (change 5). Expect this question.
- Market size: the deck's SOM (RM 1.4 m a year from 37 units) is small against RM 20 m. Decide whether the report gives TAM/SAM.
- Confirm with the instructor that ZZKS (an operator, not the landlord) still counts as Project 3.
- Title says "11 Dec"; drop "draft" before you submit.
