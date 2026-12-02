# One-hour session plan (2 Dec 2026)

Setting: one member (Sean) works with Claude Code for ~60 minutes to produce a complete first draft of
all written deliverables. Groupmates then review, give feedback and align. Contribution is to be
recorded as equal across all members.

## Blocker before minute 0
- Kaggle CSV must be in `data/raw/` (upload to session, or Kaggle API token via secure prompt).
- Group registration email to Academic Manager (Sean, 2 min, outside the session).

## Timeline
| Min | Block | Output (in repo) | Brief requirement covered |
|---|---|---|---|
| 0–5 | Load data, verify columns, update CLAUDE.md | `src/condo_rent/clean.py` | Data |
| 5–15 | Clean: parse rent/size, outliers, **dedupe before split**, furnishing labels, area from location, facility flags. Reproduce brief medians (RM 1,800 / RM 1,000). Count Cheras + Kajang listings | `notebooks/01_load_clean.ipynb`, numbers-checked log entries | Data; numbers you checked |
| 15–30 | Baselines B1 (building RM/sq ft × size, area fallback) and B2 (area × furnishing median); linear log-rent model; LightGBM. Test on (a) random split, (b) **split by building**. Error in RM/month (MAE, median AE, % within ±RM100/200). 10–90% rent range | `02_models.ipynb`, figures | Test set; simple rule; error in owner units; building with no listings; how sure |
| 30–38 | Furnishing premium **within building**; payback months with cited furniture cost (low/high); facilities and areas that add most rent | `03_furnishing.ipynb`, figures | RM 800 gap; months to pay for furniture; facilities/areas |
| 38–45 | Money: (1) owner's 3 units, low/high case; (2) business model (rent check or furnishing company), market size, capital needed, payback for investors | `04_money.ipynb` or spreadsheet | Money low/high; how much money, when back |
| 45–55 | Draft proposal (≤5 pages: problem & proposal, data, analysis & test, money, what can go wrong / data cannot show); appendix (main prompts, one line per member); slide outline (8 min) + Q&A prep; investor questions for Projects 1, 2, 4, 5, 6 | `reports/proposal/draft.md`, `reports/slides/outline.md`, `docs/qa_prep.md`, `docs/questions_for_other_groups.md` | Proposal; appendix; pitch; questions 10% |
| 55–60 | Fill agent-mistakes log + numbers-checked log; commit and push; hand-off list | logs, git push | Agent mistakes credit; judgement |

## Outside the hour (cannot be done by Claude)
- Rewrite proposal in the group's **own words** (graded under judgement).
- Groupmate review and feedback; agree business model.
- Check furniture-cost source; optional spot check of ~20–30 current listings (data is from 2023).
- Build final slides; rehearse pitch twice to 8 minutes; upload PDF + slides by 13 Dec 11:59 pm.
- Pitch 14 Dec; ask questions; allocate RM 1M play money.
