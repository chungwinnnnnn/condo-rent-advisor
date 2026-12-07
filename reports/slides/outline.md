# Pitch flow: 8 minutes + 4 minutes Q&A (SewaTepat)

**Story in one line:** *"Every vacancy, an agency must tell an owner what rent to ask and whether to furnish. Owners over-ask, and the agent who says 'lower it' looks like they work for the tenant. SewaTepat gives the agency a neutral one-page answer, tested on buildings it never saw."*

Speakers: **A** opens and closes · **B** data and models · **C** decision and tool demo · **D** money and trust.
Every member must be able to explain slides 5, 6 and 7 in Q&A. All numbers come from `python reports/slides/build_deck.py`.

| # | Time | Speaker | Slide | What to say (key lines; in your own words) |
|---|---|---|---|---|
| 1 | 0:00–0:30 | A | **RM 2,000 vs RM 1,700** | The owner wants RM 2,000; similar units in the building ask RM 1,700. Who tells the owner? |
| 2 | 0:30–1:10 | A | **Who feels it** | The agency rental desk. 18% of Cheras + Kajang listings ask RM 200+ above similar units in the same building. One empty week on a 900 sq ft Cheras unit: RM 310. 13.5 empty weeks cancel 24 months of a RM 200 over-ask. |
| 3 | 1:10–1:50 | C | **Furnish or not** | Furnished units ask 80% more across all listings, but in the same building it is +26% (likely +21% to +31%). Most of the gap is which buildings are furnished. |
| 4 | 1:50–2:20 | B | **Data** | 19,991 → 13,592 clean listings, 2,156 in Cheras + Kajang (398 buildings). Re-posts removed before any test. Reproduces the brief's medians (RM 1,800 / 1,000). DOSM rent index +6.2% to Oct 2026. |
| 5 | 2:20–3:20 | B | **Sealed test** | 549 buildings hidden, opened once. LightGBM RM 223 vs the building rule RM 283 (Cheras + Kajang). Chosen by the one-standard-error rule over 9 methods. Where the building has listings: 75% its own rents + 25% model, RM 198 vs RM 224. |
| 6 | 3:20–3:50 | B | **A range** | We show a 10th–90th range. Held-out test: 87% (new building) and 80% (building with listings) of rents inside. Target 75–85%. |
| 7 | 3:50–4:40 | C | **The owner's three units** | Base case: Cheras units furnished pay (+RM 2.3k / 2.4k over 24 months, 43-month payback); Kajang only +RM 309 with a 57-month payback, so list it empty. If furniture lasts 3 years all three lose. |
| 8 | 4:40–5:40 | C | **Live demo** | Type M Vertica. Owner asks RM 2,400: above the range. RM 1,900: inside. Furniture quote RM 30,000: list it empty. Print the brief with the agency's name. |
| 9 | 5:40–6:40 | D | **The money** | RM 79 a brief, RM 49 if the agency reports the agreed rent and days empty. One empty week saved pays for 3–4 briefs. Low: 2% of vacancies briefed, RM 76k revenue, −RM 74k a year. High: 20%, RM 946k, +RM 496k. Shares are targets the pilot tests. |
| 10 | 6:40–7:10 | D | **Why trust it** | 32 logged mistakes, each fixed and rerun: size parser, building spellings, numeric areas, the furnished/empty mix in the building rule. |
| 11 | 7:10–8:00 | A | **Risks and the ask** | Asking ≠ agreed rents; no time on market; 2023 data; a portal could copy the sums (defence: outcome data). RM 60k pilot now; RM 190k only if 10+ agencies pay and 60%+ come back within 3 months. High case: paid back about month 31; low case: stop, max RM 60k lost. Renters: a free "is this rent fair?" link later. |

## Q&A routing
| Question type | Who answers | Source |
|---|---|---|
| Market size, price, payback, the ask | D | reports/money_summary.txt, notebooks/03_money.py |
| Data, test design, model choice, range | B | reports/sealed_test.md, reports/sewatepat_analysis.md (N0, N1) |
| Furnishing premium, the three units, the tool | C | reports/sewatepat_analysis.md (N2, N4) |
| Why not sell to renters | A | docs/ideation/iteration_4.md |

## Likely hard questions
- **"Why is the 2-room unit priced above the 3-room?"** In Cheras, empty 3-room listings ask a median RM 900 vs RM 1,000 for 2-room: most 3-room units are in older, cheaper blocks. With no building named, rooms stand in for building type. Name the building and 75% of the estimate comes from that building's own rents.
- **"Does a price inside the range let faster?"** We cannot tell: the data has no time on market. That is the pilot's first measurement.
