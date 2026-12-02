# One-hour session plan (v2, 2 Dec 2026)

v2 changes follow an independent check of v1 against the brief (see the end of this file).
Labels: **[Brief]** = required by the brief · **[Dir]** = an optional Project 3 direction (p.4) · **[Ours]** = our own choice.

**Goal of the hour:** a provisional, reproducible first pass of the analysis plus an outline draft.
Every number is **provisional until a teammate checks it**. A defensible first pass realistically takes 90–120 min.

## Before minute 0
- Send the group registration email (only the first two groups get the project). [Brief]
- Kaggle CSV in `data/raw/`.
- Decide the owner's 3 unit profiles. The brief gives none, so they are **stated assumptions** (e.g. 1 Cheras 3-room 900 sq ft, 1 Cheras 2-room 750 sq ft, 1 Kajang 3-room 1,000 sq ft).

## Timeline
| Min | Block | Output |
|---|---|---|
| 0–10 | Load and verify columns; clean; remove duplicates [Ours]; reproduce RM 1,800 / RM 1,000 medians; count Cheras and Kajang listings | `src/condo_rent/clean.py`, `notebooks/01_load_clean.ipynb` |
| 10–25 | Simple rule: building RM/sq ft × size [Dir]; area × furnishing median [Ours]. Linear and LightGBM models [Dir: simple vs complex]. **Test set** [Brief]; random split and split by building [Dir: "building with no other listings"]. Error in **RM/month** [Brief]; rent range [Ours] | `02_models.ipynb`, figures |
| 25–33 | Furnishing premium within building [Ours, for Dir "RM 800 gap"]; months of rent to pay for furniture [Dir]; facilities and areas [Dir]. Rent CPI adjustment 2023→2026 (+6.2%, DOSM 04110) [Ours, second source with stated fit] | `03_furnishing.ipynb` |
| 33–35 | **Choose one framing** for the proposal: plan for this owner, or a company (rent check / furnishing). Recommended: decide from the furnishing premium | `docs/decisions.md` |
| 35–43 | **Money, low and high case** [Brief], for the chosen framing only. Market size from cited outside data (e.g. DOSM households and income) [Brief: market]. Capital needed, payback for investors [Brief: pitch questions] | `04_money.ipynb` |
| 43–47 | **What the data cannot show** [Brief], as its own list | `docs/limits.md` |
| 47–57 | Outline draft: proposal (5 sections) [Brief]; appendix template [Brief: main prompts + one line per member]; slide outline for 8 min; Q&A prep for 4 min incl. the 5 investor questions [Brief]; question bank for Projects 1, 2, 4, 5, 6 **and the other Project 3 group** | `reports/proposal/draft.md`, `reports/slides/outline.md`, `docs/qa_prep.md`, `docs/questions_bank.md` |
| 57–60 | **"Checks for the group" list**: each key number, where it comes from, and how to verify it by hand. Commit and push | `docs/checks_for_group.md` |

The agent does **not** fill the agent-mistakes log or the numbers-checked log. Those record checks the group makes. [Brief p.1: "If you find a mistake that the agent made and show how you found it"]

## After the hour (people, not Claude)
| Task | Who | By |
|---|---|---|
| Run the checks list by hand; log results and any agent mistakes found | ≥1 teammate other than Sean | 8 Dec |
| One teammate re-runs the notebooks end to end | teammate | 8 Dec |
| Rewrite the proposal in the group's **own words** [Brief, graded] | assign per section | 11 Dec |
| Check the furniture-cost and market-size sources; optional spot check of 20–30 current listings | | 10 Dec |
| Convert to PDF; confirm ≤5 pages with figures; appendix outside the 5 pages | | 12 Dec |
| Final slides; decide speakers; every member able to explain the key numbers; 2 timed rehearsals (8 + 4 min) | all | 13 Dec |
| Upload PDF + slides | | 13 Dec, 11:59 pm |
| Pitch; ask questions live (the graded 10%); allocate RM 1M play money | all | 14 Dec |

**Appendix "one line per member"**: the brief asks what each member did. Write each line truthfully (analysis, checking, rewriting, slides, pitch), not "equal contribution".

## v1 → v2 changes (from the independent check)
Added: Q&A and speakers, market-size source, assumed unit profiles, separate limits step, PDF and page check, questions for the other Project 3 group, choosing one framing early.
Fixed: agent no longer fills the mistakes or checks logs; brief vs our own choices labelled; truthful appendix lines; registration first.
