# Analysis decisions

Record each decision that changes a number in the proposal: what, why, who, date.

| Date | Decision | Why | Who |
|---|---|---|---|
| 2026-12-02 | Remove duplicate listings **before** the train/test split | Copies of one unit in both sets would make test error look too low | |
| 2026-12-02 | Report a second test split **by building** (no test building in training) | Answers "how good is it for a building with no other listings?" | |
| 2026-12-02 | Estimate furnishing premium **within the same building** | Raw RM 800 furnished/empty gap is confounded by building type and location | |
