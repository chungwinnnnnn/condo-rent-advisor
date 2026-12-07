# Iteration 4, D (data moat): SemakSewa + analysis plan

**Name:** SemakSewa ("check the rent").
**Vision:** neutral one-page owner brief for agency rental desks at every vacancy: asking rent vs building's 10th-90th range, cost of each empty week, whether furnishing pays back. Free for single landlords; agencies pay per vacancy, half price if they report agreed rent and days empty (the dataset no portal has). Launch in the 30 busiest Cheras/Kajang buildings.

**Analysis plan** (seed 42; dedupe before split; random + by-building tests; B1/B2; RM errors)
- Reused unchanged: 01 (cleaning, B1/B2), 04, 05, 06 (sealed test RM 218 vs 293), 07.
- Changed: 02 writes range limits into tool parameters; 03 replaces the RM 30-60 rent-check case with per-vacancy vs annual plan, low/high, staged seed.
- New:
  - **N1 range calibration** from by-building CV error spread. Pass: 75-85% of sealed listings inside range, both designs. Report range width (RM) for the owner's 3 units.
  - **N2 premium bootstrap + stability:** within-building premium, resample whole buildings 1,000x; by area, size, age, rent band. Pass: each group inside the overall 90% range. Report RM/month and payback months per owner unit.
  - **N3 over-ask rate:** share of listings > RM 200 above the same building's leave-one-out median (B1; model for thin buildings). Report Cheras/Kajang rate and median RM gap.
  - **N4 cost of an empty week** (arithmetic; vacancy unmeasurable): over-ask gain over 24 months ÷ weekly rent = weeks empty that wipe it out; low/high.

**Cut:** the renter link; one sentence as future work.
