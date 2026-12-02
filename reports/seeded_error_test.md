# Seeded-error test

We planted six typical mistakes in a copy of our pipeline, then ran our checks. Honest model error for reference: **RM 261/month**.

| # | Planted mistake | Effect if missed | Check that should catch it | Result | Caught |
|---|---|---|---|---|---|
| S1 | Same listings in training and test set | MAE RM 232 vs true RM 261 | Overlap check: units found in both sets | 2,000 overlapping units flagged | Yes |
| S2 | 5% of sizes in sq m instead of sq ft | RM/sq ft for those units x10.8 | Range check: RM/sq ft 0.5-10 and size >= 200 sq ft | 681 of 681 flagged | Yes |
| S3a | Extra zero in 50 rents (range check only) | Cheras/Kajang average rent +RM 61 | Range check: rent RM 300-15,000 and RM/sq ft 0.5-10 | 42 of 50 flagged | **No** |
| S3b | Same typos, after adding a building check | - | Plus: RM/sq ft > 3x the building's median | 47 of 50 flagged; 2 other listings flagged for review | **No** |
| S4 | Rent per sq ft (computed from rent) used as an input | MAE RM 27 vs true RM 261 | Too-good-to-be-true check: test error far below the best honest model | MAE 11% of honest model | Yes |
| S5 | Error reported on log(rent), not RM | reported 'error' 0.15 (looks tiny) | Units check: every error must be in RM/month and between RM 50 and RM 1,000 | 0.15 is not an RM value | Yes |
| S6 | Raw RM gap (all buildings) presented as the value of furniture | RM 800/month claimed vs ~RM 240 within building | Method check: compare units in the same building | Within-building estimate is 70% smaller | Yes |

**5 of 7 checks fully caught their planted mistake.**
- S3a showed our range check misses a typo when the wrong rent is still plausible for a large unit.
- We added a building comparison (S3b). It catches 47 of 50; the last 3 sit in buildings with 1-2 listings, where there is nothing to compare with. Limit: a single odd listing in a thin building can slip through.
- Checks in the pipeline: range rules and duplicate removal (`clean.py`); errors only in RM; within-building method for furnishing; overlap and too-good-to-be-true checks before quoting any test result.