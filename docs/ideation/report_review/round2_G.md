# Round 2, G (grader)

## 1. Grade: 84/100 (was 73; 59/70 written parts, scaled)
- **Business case 20/25 (was 17):** the ask comes first, with staged release, the market and why now. Still weak: 430 units rest on 37, and no investor terms.
- **Analysis 22/25 (was 20):** all-area error in RM with median and ±RM 100/200, both test designs, and the regression tie. Missing: the within-building furnishing premium (it is in Appendix B only), and the rent model's role appears only at the end of §5.
- **Judgement 17/20 (was 14):** the team-caught mistakes and the honest limits are good. Still a multiple mismatch, two items said twice, one overstated "at most", and "draft" in the title.

## 2. Remaining changes (ranked)
1. **Multiples disagree.** §1 quotes 0.72×–2.00× on money drawn, but Appendix B row 10 says "0.82×–2.91×". The "On all RM 20 m" column also shows the low case *better* (0.82× vs 0.72×) only because idle cash dilutes it. Delete that column, and change row 10 to "Need RM 12.5 m + RM 0.9 m; 0.72×–4.06× on money drawn". *Space: 0.*
2. **Cut duplicates (margin).** Delete §4 line 107: the stop rule is already in §5 "Demand". In §4 line 69, replace "income per listing 18% lower (Airbnb supply +24.8% and revenue +2.05% in 2025, Airbtics)" with "income per listing 18% lower (the supply-versus-revenue gap in §1)". In line 66, shorten the marketing source to "(US SBA guide, 7–8%)". *Space: about −2 lines.*
3. **Rent model's role first (flow).** In §3 line 29, add after the first sentence: "The rent model does not set our lease cost (the asking rent does); it tells us whether the asking rent is fair and sets our negotiating line." Delete §5 line 122. *Space: 0.*
4. **Furnishing premium in the body (Project 3 and CLAUDE.md rule 6).** At the end of §2 line 25, add: "Within the same building, furnishing adds 24% to long-term rent, not the raw 80%, so furniture pays only if the unit earns more as an Airbnb." *Space: +1 line, paid for by change 2.*
5. **Worst-case wording.** "A failed pilot loses at most RM 118,900 (worst 1 in 100 runs)" overstates the result. Use: "In 99 of 100 low-case runs, a failed pilot loses less than RM 118,900 of the RM 140,000." *Space: 0.*
6. **Title.** Use "# ZZKS: a selective Airbnb rental company (business proposal, December 2026)". *Space: 0.*

Net: about −1 line. Recheck with page_count.cjs.

## 3. Appendix B check
- **Concise:** yes. There are 12 one-line rows, the results are real, and every row matches a repo output.
- **Order:** almost the brief's order. Row 7 (Airbnb income, a second data source) belongs with the data, so move it to after row 3 and renumber. The order then reads: owner and decision → data → second source → baselines and splits → model ladder → ranges and premium → screen → screen in money → money → checking the agent.
- **Fix:** row 10's multiples (change 1).
- **Optional:** row 12, write "intervals by building (RM 61–104)" so the result is concrete (log #29).
