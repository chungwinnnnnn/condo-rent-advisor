# Good practices and further considerations

[Brief] = required by the brief · [Ours] = our own good practice. Status as of 2 Dec 2026.

## Data
| Practice | Why | Status |
|---|---|---|
| Verify columns on first load [Ours] | Agents assume column names | Done |
| Reproduce the brief's medians (RM 1,800 / RM 1,000) [Ours] | Proves the cleaning is right | Done, exact |
| Log rows removed by each cleaning rule [Ours] | Every number traceable | Done (`clean()` returns a log) |
| Remove duplicate ads and re-posted units before any split [Ours] | Copies in train and test flatter accuracy | Done; 5,225 removed |
| Sensitivity check on the duplicate rule [Ours] | The rule is a judgement call | Done: premium 24.2% vs 25.1% |
| Count listings in the owner's areas [Ours] | Is there enough data for this owner? | Done: 2,150 in Cheras/Kajang |
| Cite data licence (CC BY 4.0) [Ours] | Attribution required | To do in proposal |
| Second source with a stated reason it fits [Brief p.1] | Data is from 2023 | Done: DOSM rent CPI +6.2% |

## Model and test
| Practice | Why | Status |
|---|---|---|
| Hold-out test set [Brief] | Honest accuracy | Done (20%, seed 42) |
| Compare with a simple rule the owner can use [Brief] | Is the model worth it? | Done (B1, B2) |
| Error in RM/month [Brief] | Owner's units | Done (MAE, median, ±RM 100/200) |
| Split by building [Ours, answers a p.4 direction] | "Building with no other listings" | Done |
| Results for the owner's areas only [Ours] | Average accuracy can hide local accuracy | Done |
| Simple vs complex model [Brief p.1 optional] | Explainability vs accuracy | Done (linear vs boosting) |
| Rent range, and check its coverage [Ours] | Agents disagree, so give a range | Done; **too narrow (66–72% vs 80%)**, needs calibration |
| Convert log-rent predictions back to RM correctly [Ours] | Common silent error | Done (smearing correction) |
| Fixed seeds, code in repo [Ours] | Reproducible | Done |

## Furnishing
| Practice | Why | Status |
|---|---|---|
| Within-building comparison, not raw gap [Ours] | Raw gap confounded by building type | Done: +24% full, +7% partial |
| Confidence intervals [Ours] | How sure | Done |
| Finer tiers from facility text [Ours] | Richer decision | Done (aircon matters a little; washer not) |
| Cited furniture costs, low/high [Ours] | Payback needs real costs | **To do** |

## Further considerations (not yet done)
1. **Time drift:** the CPI adjustment is national. Spot-check 20–30 current Cheras/Kajang listings by hand.
2. **Asking vs agreed rent:** listings overstate agreed rents. Make the low case assume agreed = 90–95% of asking (assumption).
3. **Vacancy:** a high rent or an unfurnished unit may stay empty longer. The data can't show it. Use scenarios and an interview.
4. **Selection:** units that do not rent stay listed and are over-represented, so asking rents skew high.
5. **Furniture depreciation and damage:** reduces the furnishing payoff; include replacement in the high-cost case.
6. **Tenant segment:** furnished units suit expats and students, empty units suit families. This is a judgement point, not a data point.
7. **Missing unit features:** floor, view, condition and renovation are not in the data. This is the biggest source of remaining error.
8. **Outliers in the owner's units:** if a unit is unusual (penthouse, very old), the model is less reliable. Say so.
9. **Market sizing source:** DOSM household and housing data, or NAPIC residential stock, must be cited.
10. **Per-member checking:** each key number verified by someone other than the person who produced it.

## Added for the arbitrage company (9 Dec 2026) [Ours]
| Practice | Why | Status |
|---|---|---|
| Stages A–E, each tested on its own against a simple rule | The final verdict has no labelled outcome, so only its parts can be tested | Done (notebooks 11–14) |
| A part that does not beat its rule is replaced by the rule | Stage C model RM 343 vs rule RM 346: no real gain | Done; stated as a limit |
| Shared random draws between Python and the tool | The browser tool must give the same verdict as the notebook; the draws are exported with a sha256 hash | Done: 200/200 verdicts identical (`tests/test_arbitrage_tool.cjs`) |
| Stability check on the number of draws | 4,000 vs 10,000 draws must not flip more than 1% of verdicts | Done: 0.00% |
| Hand check of one unit before trusting the simulation | Catches formula errors | Done: Cheras unit −RM 1,059 a month, difference RM 0 |
| Areas without their own market data are capped at "close call" | Borrowed demand figures should not produce a confident YES | Done |
| The pilot as the true test set, with a stop rule fixed in advance | Prevents moving the goalposts after the money is spent | Done: gate at months 4–6, maximum loss RM 123k |
| Deck numbers filled by code from the analysis outputs | No hand-typed numbers that drift from the notebooks | Done (`reports/slides/build_deck_v3.py` asserts every placeholder) |
