# Q&A prep: the investor questions from the brief (p.2), plus likely follow-ups

| Question | Short answer | Evidence |
|---|---|---|
| How large is the problem? | ~13,600 live listings on one portal in KL+Selangor, turning over 4–6×/yr; a furnishing mistake costs up to RM 7,200 per unit | `notebooks/03_money.py` |
| Why trust your numbers? | Tested on listings and whole buildings the model never saw; reproduces the brief's medians; real mistakes logged; seeded-error test | Proposal §3, §5 |
| How much money do you need? | RM 60,000 now for a 6-month pilot; a second RM 60,000 only after 5 paying agencies and 500 checks | Proposal §4 |
| When do we get it back? | Within year 1 in the high case. In the low case we stop after the pilot, so the most you lose is RM 60,000 | Proposal §4 |
| What can go wrong? | Asking ≠ agreed rents; vacancy unknown; 2023 data; furniture-cost quotes | Proposal §5 |
| Why not just use a portal's free estimate? | They give one number with no range and no furnishing answer | Tool |
| Your model barely beats a simple rule: why pay? | True where a building has neighbours. We sell new-building pricing plus the furnishing break-even | Model table |
| Is the furnishing premium causal? | Same building, size and rooms; remaining differences (renovation, floor) are not observed | Limits |
| Why a neural network if it doesn't win? | We tested it to show complexity didn't help; we use the explainable model | Model table |
