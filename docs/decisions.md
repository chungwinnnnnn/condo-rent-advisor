# Analysis decisions

Record each decision that changes a number in the proposal: what, why, who, date.

| Date | Decision | Why | Who |
|---|---|---|---|
| 2026-12-02 | Remove duplicate listings **before** the train/test split | Copies of one unit in both sets would make test error look too low | |
| 2026-12-02 | Report a second test split **by building** (no test building in training) | Answers "how good is it for a building with no other listings?" | |
| 2026-12-02 | Estimate furnishing premium **within the same building** | Raw RM 800 furnished/empty gap is confounded by building type and location | |
| 2026-12-02 | Cleaning rules: rent RM 300–15,000; size 200–5,000 sq ft; RM 0.5–10/sq ft; rooms ≤ 8 | Remove placeholders and typos; removes ~1% of rows | Sean |
| 2026-12-02 | Re-posted unit = same building, rent, size, rooms, baths, furnishing (5,225 removed) | Re-posts inflate test accuracy; premium robust (24.2% vs 25.1% without) | Sean |
| 2026-12-02 | Secondary data: DOSM rent CPI 04110, +6.2% Mar 2023 → Oct 2026 | Brings 2023 rents to today; national, so used in low/high cases only | Sean |
| 2026-12-02 | Furnishing tiers from text: empty / partial (± aircon) / full (± washer) | Only distinctions the data supports; "premium/custom" not observable | Sean |
| 2026-12-02 | Furniture cost counted as used up evenly over its life (straight line), not all within 24 months | Decided by Sean (option b). Base case then favours full furnishing; cautious case and break-even budget show the sensitivity | Sean |
| 2026-12-02 | Sean accepted all proposed decisions: tool layout (pick then shrink, quote as main input); framing = check for agents/managers with this owner as case study; ask RM 60k pilot + RM 60k on milestone; 3 assumed unit profiles; multiple linear model in tool; quote repeated-CV results; keep duplicate rule; 24-month horizon; cited furniture costs until teammate's figures; KPI = break-even budget + chance it pays; fresh-listing test; build order tool → fixes → P&L/competitors → slides → PDF | Agreed in session | Sean |
| 2026-12-02 | No scraping of listing sites; roadmap = monthly refresh from partner-agency data | Portal terms forbid scraping; partner data is the moat | Sean |
| 2026-12-02 | Report v2: headings Problem Statement and Proposal / Data / Analysis and Test / Decision / Money / Risk and Discussion / Conclusion; main body 5 pages; AI-use disclosure added as Appendix A; seeded-error test removed from the report; Appendix E (course concepts) left out after the team deleted it | Sean's instructions | Sean |
| 2026-12-02 | Deck: no count-up number animations; tool: select pans minimally and smoothly, no forced re-centre | Sean's instructions | Sean |
| 2026-12-02 | Partial furnishing removed from the owner tool (kept in the report: Table 3 and one sentence in Decision) | Sean: keep the tool to the two options that matter | Sean |
| 2026-12-02 | Furniture life stays 5 years in the base case (7 years considered: break-even would rise to RM 22–27k and furnishing would pay 100% at RM 15k). 7 years available in Fine-tune | Sean chose to keep 5 years as easier to defend for rental furniture | Sean |
| 2026-12-07 | Product reframed to **SewaTepat**: a one-page owner brief sold to agency rental desks at every vacancy (asking rent vs range, cost of an empty week, empty or furnished). RM 79 per brief, RM 49 if the agency reports the agreed rent and days empty. Renter product tested and set aside (renters bring reach, not money). Chosen by 4 independent agent lenses + main session over 4 voted iterations (docs/ideation/) | Sean asked for a more scalable startup; asked for a renter reframe to be considered | Sean (process), agents (votes) |
| 2026-12-07 | Each listing takes its building's most common real area; numeric area codes dropped | One building, one location; see mistakes log #31 | Agent (re-verification) |
| 2026-12-07 | SewaTepat estimate = building rule + LightGBM blend when the building has 3+ listings (weight from 09 N0: 0.75 on the empty-equivalent building rule), else LightGBM alone. Weight chosen from 0/0.25/0.5/0.75/1 on random folds (09 N0). LightGBM chosen by the one-standard-error rule (06) | Lowest error in seen buildings; the model alone for new buildings | Agent (tested) |
| 2026-12-07 | Building rule inside the blend uses empty-equivalent RM/sq ft (furnishing multipliers from same-building fixed effects). The plain rule (B1) stays as the owner's baseline | The tool prices the empty unit first; see mistakes log #32 | Agent |
