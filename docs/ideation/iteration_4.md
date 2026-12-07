# Iteration 4: the final product vision

## Final vote
| Voter | Name | Price | Renters |
|---|---|---|---|
| A marketplace | SemakSewa | P1 | R2 |
| B investor | SemakSewa | P2 | R2 |
| C customer pain | SewaTepat | P1 | R1 |
| D data moat | SewaTepat | P1 | R2 |
| Main session | **SewaTepat** (tie-break: the name is the answer the owner wants, "the right rent") | **P1** | R1 |
| **Result** | **SewaTepat 3-2** | **P1 4-1** | **R2 3-2** |

## SewaTepat ("the right rent")
**One line:** a neutral, data-backed one-page owner brief that agency rental desks print at every vacancy: what rent the unit can really ask, what each empty week costs, and whether furnishing pays back.

**The business owner and the one decision.** The paying customer is an estate agency's rental desk. At every vacancy the owner asks it "what rent, and should I furnish?". The decision on the brief is the course brief's: *list empty at RM X or furnished at RM Y*. The agency uses neutral numbers to talk an over-asking owner down without looking like it works for the tenant.

**Product.**
1. *Asking rent vs range*: the owner's price against the building's calibrated 10th-90th range, with the basis ("this building has 14 listings" or "model estimate, new building").
2. *What an empty week costs*: weekly rent, and how many extra empty weeks wipe out the over-ask.
3. *Empty or furnished*: Empty RM X vs Furnished RM Y (within-building premium ~24% with its bootstrap range), furniture payback, break-even empty weeks.
4. *Why trust this*: tested error vs the simple rule, share within ±RM 200, data limits.
Print button → agency-branded brief. Single landlords get one free check.

**Price.** RM 79 per vacancy brief; RM 49 if the agency reports the agreed rent and days empty afterwards (that outcome data is what no portal has). Annual desk plan (RM 3,000 for up to 60 vacancies) is tested in the pilot, not pitched.

**Launch.** The 30 busiest Cheras/Kajang buildings; model covers thinly listed and new buildings.

**Money.** Seed RM 250k: RM 60k pilot (6 months, 5 agencies); RM 190k only if ≥10 agencies pay and ≥60% come back within 3 months. Low case: stop after the pilot (max RM 60k lost). High case: ~RM 1m revenue/yr, payback ~24-30 months.

**Renters.** Tested and set aside: renters bring reach, not money (they move every 1-2 years, can check portals free, and landlords pay agents). One sentence in the pitch: the free "is this rent fair?" link is future work. The report's judgement section explains why we tested Sean's renter hypothesis and dropped it.

**Analysis plan (rerun on the existing cleaned data).** Reuse cleaning, baselines B1/B2, repeated CV (random + by building), sealed test, validation checks, Shapley. New: N1 range calibration (75-85% coverage on sealed test), N2 premium bootstrap and stability by area/size/age/rent band, N3 over-ask rate, N4 empty-week break-even. Money notebook rewritten for the per-vacancy price.

**Biggest risks.** No vacancy data, so "price inside the range fills faster" is an assumption the pilot measures; no count of agencies with rental desks (phone 20 in pilot week); 2023 asking rents; PropertyGuru could copy the calculation (our defence is outcome data volume).
