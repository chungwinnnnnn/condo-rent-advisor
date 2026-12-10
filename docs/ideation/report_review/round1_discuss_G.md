# Round 1 discussion, G

## 1. Their changes
**V**
- KEEP: 1, 3, 6 (only with staging), 7, 8.
- MODIFY 2: stage table, 4 rows at most.
- MODIFY 4: keep the DOSM and Airbtics figures, and add "furnishing adds only 24% to long-term rent".
- MODIFY 9: merge with D3.
- DROP 5: "145 firms" is not from a listed source.

**D**
- KEEP: the whole table (checked), and changes 1–6 and 8–10.
- MODIFY 7: add #9 (empty rents 37% too high).

## 2. Conflicts
- **RM 3,700 (V):** my version wins. That figure compares against the 3× rule's 165 extra picks, not the table's 184.
- **Headline error:** D wins (RM 274 vs 373 first), with my typical miss and ±RM 100 added.
- **0% losing runs:** D4's wording, plus V's point that 70% of pilots fail the gate.
- **Agent mistakes:** merge D7 and mine.

## 3. Final top 10
| # | Change | Lines |
|---|---|---|
| 1 | Appendix C members + AI disclosure; merged Appendix B | 0 |
| 2 | Ask first; staged release (V1, V2) | +5 |
| 3 | Fix D's table; RM 3,947 for the 165 extra picks; sealed test opened twice; regression ties in Cheras + Kajang (RM 219) | +1 |
| 4 | "Mistakes our agent made, how we caught them" | +1 |
| 5 | Why 0% losing runs; gate passes 30% | +1 |
| 6 | Errors: RM 274 vs 373; Cheras + Kajang 223 vs 283; typical 141 vs 199; ±RM 100 37% vs 25% | +0.5 |
| 7 | Typical YES unit: RM 155, 35%, 26 months | +1 |
| 8 | Worst case: stress −RM 7.6 m; pilot at most RM 118,900 | +1 |
| 9 | Market and why now; furnishing 24% clause | +2 |
| 10 | Room-count bias, concentration in 25 buildings, 7 of 37 serviced | +1 |

Adds about 13.5 lines. Cuts:

| Cut | Lines |
|---|---|
| File tags | −4 |
| Cost bullets on one line | −5 |
| "Methods tried" | −3 |
| Line 113 | −1 |
| "10-unit" bullet | −1 |
| Stop-rule sentence | −1 |
| **Total** | **−15** |

Net about −1.5 lines.

## 4. Appendix B: merge (D's spine + my rows 2 and 7)
| # | Prompt | Produced |
|---|---|---|
| 1 | Check our plan against the brief separately | 6 gaps |
| 2 | Recast Project 3: one decision per listing | YES / close / NO |
| 3 | Clean; drop re-posts before splitting | 5,225 re-posts; medians match |
| 4 | Owner's two rules in RM | Baselines |
| 5 | Random vs by-building, 10 rounds | Rule RM 224 vs 340 |
| 6 | Model ladder; one-SE choice; sealed test | RM 274 vs 373 |
| 7 | Range on unseen buildings; furnishing premium | 80% coverage; +24% |
| 8 | Airbnb income without scraping | 27 markets; rule kept |
| 9 | Screen from the cost of a wrong lease | 37 YES |
| 10 | Screen vs 3× rule | −RM 239 vs −3,609 |
| 11 | Money: low/high, 430 units, stress | RM 12.5 m + 0.9 m |
| 12 | Hand check; shuffling check (Sean) | YES 215 → 37 |

**For the team:** Suriamas (5 rooms, RM 850) is still YES despite log #41.
