# Lecture concepts used in this project

Only concepts that fit the problem are used. L1 = Session 3 "What AI changes", L2 = Session 4 "When to trust AI's
numbers", L3 = Session 11 "Yes or no, and how sure?", L4 = Session 12 "Where do we draw the line?".

| Lecture concept | Where it appears in our project | Evidence |
|---|---|---|
| **L1** AI reads; to forecast, build a mathematical model (take home 2) | The agent wrote the code, but the rent forecast is a fitted, tested model, not an AI guess | `notebooks/02_models.py` |
| **L1** Condo of the same size, RM 240k apart: quality is missing; AI can grade quality from a photo | Our biggest unexplained error is unit condition, which the data lacks. Next step: have AI grade each listing's photos 1–5 and add it as an input | Proposal §5 |
| **L1** Capture is the moat (take home 3) | The pilot collects **agreed rents and days empty** from partner agencies: data no portal publishes | Business case |
| **L1** Garbage in, garbage out; a global crowd for a local decision (take home 4) | Asking ≠ agreed rents; DOSM index is national, not Cheras; duplicates removed before testing | `clean.py`, limits |
| **L1** Sycophancy: AI agreeing is not evidence; check before sign-off (Deloitte) | Agent's numbers checked against actual medians; 13 real agent mistakes logged | `docs/agent_mistakes_log.md` |
| **L2** Build your own benchmark; trust AI's numbers only if it passes | The brief's medians (RM 1,800 / RM 1,000) are our first benchmark: the cleaning must reproduce them | Prelim findings |
| **L2** Practise 60%, check 20%, seal 20%; open the sealed test once | Sealed 20% of buildings; chose the model on the rest; opened once. Honest caveat: earlier runs had seen those buildings, so the truly sealed test is fresh 2026 listings | `notebooks/06_sealed_test.py` |
| **L2** Brief it, give it a handbook (skill), check its work | `CLAUDE.md` is the agent's handbook page: the analysis rules it must follow in every session | `CLAUDE.md` |
| **L2** Goodhart: a measure that becomes a target | We report several error measures (average, median, share within ±RM 200) and the decision KPI, not one score | Model tables |
| **L2** Which mistake costs more? cost = RM per miss × misses + RM per false alarm × false alarms | Same logic for furnishing: losing money on furniture vs missing extra rent | `decision.chance_full_pays` |
| **L3** A number or yes/no? Regression vs classification | Rent = regression. "Will full furnishing pay?" = yes/no with a probability | Tool |
| **L3** Least squares; a line is two numbers (slope) | Simple linear regression: rent = a + b × size (b ≈ RM per extra sq ft) | Model table, step 1 |
| **L3** Logs count steps of ×10; work on the log scale | We model log(rent): each input changes rent by a **percentage**, e.g. full furnishing +25% | Multiple linear model |
| **L3** Add a second input; multiple regression | Size → + rooms, furnishing, area, type, facilities: error falls from RM 500 to RM 263 | Model table |
| **L3** Logistic regression, odds, logit, cutoff | Logistic model of whether comparable listings are fully furnished (AUC 0.76 vs 0.68 for area averages) | `02_models.py` |
| **L3** Known only after the sale? Leave it out (leakage) | Rent per sq ft is computed from rent: using it as an input gives a fake RM 27 error (seeded test S4) | `reports/seeded_error_test.md` |
| **L3** Interpolation vs extrapolation | Tool fades map pins with fewer than 40 listings and says "thin data, less sure" | Tool |
| **L4** A perfect fit can be a bad model: overfitting | Error on learned data vs unseen buildings: building rule RM 177 → RM 399; XGBoost +82%; multiple linear only +11% | `reports/sealed_test.md` |
| **L4** One split can be lucky; rotate what you hide (cross-validation) | One split said the rule's new-building error was RM 297; 10 rounds say RM 345 ± 58 | `reports/resampling_summary.md` |
| **L4** Then learn from all the data | Tool's model is refitted on all 13,626 listings after testing | `02_models.py` |
| **L4** Cross-entropy loss; gradient descent; learning rate | Used inside the logistic regression, neural network and boosting (learning rate 0.03–0.05) | Model code |
| **L4** Accuracy can mislead; precision and recall | Not central: our classifier is a market description, not a targeting decision | – |
| **L4** A probability is not a decision: draw the line by what each mistake costs (take home 4) | Tool: chance full furnishing pays; furnish only if chance > loss if wrong ÷ (loss if wrong + gain if right) | Tool, proposal §3 |

## Added for the arbitrage company (9 Dec 2026)

The owner is now our own company; the one decision is "lease this unit for Airbnb at RM X: YES / close call / NO".

| Lecture concept | Where it appears now | Evidence |
|---|---|---|
| **L3–L4** Method ladder, each step vs a simple rule | Stage A lease rent: rules → simple → multiple → RF/ET → boosting → NN, then tuning (no switch: RM 274 vs 275). Stage B: area base rate → logistic → RF → LightGBM → NN. Stage C stops at simple/multiple regression on purpose: 26 markets would overfit anything bigger | `notebooks/11`–`13`, `reports/rent_tuning.md`, `price_edge.md`, `airbnb_demand.md` |
| **L4** Precision and recall where it is a targeting decision | Stage B "where to hunt for under-priced units" is a targeting decision: cutoff set by RM 120 a viewing vs RM 480 a missed deal; RM 7,376 vs RM 8,065 per 100 listings | `reports/price_edge.md` |
| **L4** Draw the line by what each mistake costs | YES if chance of repaying the furniture in 12 months > loss ÷ (loss + gain); loss = 70% of furniture + 2 months' lease to exit; plus a negative base profit is always NO | `notebooks/14_arbitrage_screen.py`, mistakes log #34 |
| **L4** Leave-one-out for tiny data | Stage C tested by leaving each Airbnb market out in turn; the model did not beat the average (RM 343 vs 346), so the average is used | `reports/airbnb_demand.md` |
| **L2** Seal the test; the truly fresh test is the future | The verdict cannot be tested on 2023 data (no Airbnb results for our units). The pilot is the sealed test: months 4–6 decide whether we raise more | `notebooks/03_money.py`, deck slide 8 |
| **L1** Capture is the moat | The pilot captures actual nightly rates, occupancy, cleaning cost and agreed leases per building | Deck slide 9 |
| **L2** Goodhart | The gate uses break-even, and the ±20% forecast check is reported beside it, not used as the target | `reports/money_summary.txt` |
