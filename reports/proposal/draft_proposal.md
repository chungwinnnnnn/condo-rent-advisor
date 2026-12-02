# Rent & Furnish Check
*Draft v1 (2 Dec 2026), built with an AI agent. **The group must rewrite this in its own words before submission:
the brief grades "your own words".** Every number is reproducible from the code (see the table in the appendix).*

---

## 1. The problem and our proposal

A landlord owns three condo units in Cheras and Kajang. Agents quote different rents for the same unit,
and the landlord must decide two things at once: **what rent to ask, and whether to furnish first.**
Both mistakes cost money. A rent RM 200 too low loses RM 4,800 over a two-year tenancy; one extra empty
month loses RM 1,100–1,400. Furniture costs RM 10,000–20,000 for a full package.

**The question we answer:** *For each unit, which listing (empty, partly furnished or fully furnished, and at
what rent) earns the most over the next two years after furnishing costs?*

**Our answer in one line:** the market's "furnished units earn RM 800 more" is mostly an illusion. In the same building,
full furnishing adds about **RM 280–340 a month**, so it pays only if the package costs **under about RM 16,000–19,000**
and lasts five years. For a cautious owner (3-year furniture life), the limit falls to **RM 9,000–11,000**.

**The proposal:** a *Rent & Furnish Check* sold to **property managers and agents**, who price units every week.
For each unit it gives an asking rent with an honest range, and a furnishing break-even budget.
This owner is our first case study.

## 2. The data

- **Main source:** 19,991 rental listings from mudah.my (Kaggle, March 2023, CC BY 4.0), KL and Selangor.
  After cleaning, **13,626 listings in 2,809 buildings**; **2,150 of them in Cheras and Kajang (408 buildings)**.
- **Cleaning:** we removed placeholder rents and sizes (~1%), and **5,225 re-posts of the same unit**.
  Re-posts in both the training and test sets would make our accuracy look better than it is.
  The cleaned data reproduces the brief's medians exactly (RM 1,800 fully furnished, RM 1,000 empty).
- **Second source:** DOSM's monthly rent price index (CPI subclass 04110, "actual rentals paid by tenants").
  It rose **6.2% from March 2023 to October 2026**. It fits our question because it measures how rents moved between
  the listing date and today. It is national and tracks agreed rents, so we use it for the low and high cases only.

## 3. The analysis and its test (simple to complex)

**Step 1: simple answers.** In Cheras and Kajang the median listing asks RM 900 empty, RM 1,200 partly furnished and
RM 1,600 fully furnished, or RM 1.38 per sq ft. An owner can use these today, but they mix very different buildings.

**Step 2: rent, tested on listings the models never saw.** We held out 20% of listings in two ways:
(A) the building has other listings; (B) **the whole building is new to the model**. The error is in RM per month for Cheras and Kajang.

| Method | A: building has listings | B: new building |
|---|---|---|
| Rule: area × furnishing median | RM 373 | RM 357 |
| **Rule: building's RM/sq ft × size** (owner can do this) | **RM 222** | RM 297 |
| Simple linear regression (size only) | RM 500 | RM 465 |
| Multiple linear regression (size, rooms, furnishing, area, type, facilities) | RM 280 | RM 267 |
| Random forest | RM 281 | RM 323 |
| Neural network | RM 271 | RM 273 |
| Gradient boosting | RM 246 | **RM 262** |

**What this shows.** When a building has other listings, **the owner's simple rule wins**: no model beats
RM 222. Models help only for a **new or thinly listed building**, where error falls from RM 297 to RM 262 (−12%).
The multiple linear regression comes within RM 5 of the most complex model. We use it in the owner's tool
because each of its numbers can be explained. Complexity bought little.

**How sure.** A typical error of RM 220–270 on a RM 1,300 rent is about 20%. Our 80% range is checked on held-out data:
it covers 80% of actual rents, and it is wide (about −23% to +31%). We say so; agents who quote one number hide this.

**Step 3: furnishing, measured within the same building.** The raw gap (RM 1,800 vs RM 1,000) compares different
buildings. Comparing units in the **same building, with the same size and rooms**, in Cheras and Kajang:

| Option | Extra rent vs empty (95% range) |
|---|---|
| Partly furnished, no aircon | +7% (5–10%) |
| Partly furnished with aircon | +8% (5–11%) |
| Fully furnished | **+25% (22–28%)** |

About **70% of the RM 800 gap comes from which buildings are furnished, not from the furniture.**
A washing machine adds nothing measurable. A logistic regression shows what competing listings look like
(it predicts which comparable units are fully furnished better than area averages: AUC 0.76 vs 0.68).

**Step 4: the decision.** For each option: rent (from step 2, plus the step 3 premium, adjusted to 2026) × months let,
minus the share of the furniture used up over 24 months. The owner's tool (`tool/owner_tool.html`) runs this for any
location, size and furniture quote. The **biggest lever is the furniture's cost and lifespan**, not the rent model.

## 4. The money

**For this owner** (three assumed units: Cheras 900 sq ft and 750 sq ft, Kajang 1,000 sq ft):

| Case | Assumptions | Best listing | Full-furnishing break-even budget | Gain vs leaving all empty (24 months) |
|---|---|---|---|---|
| Cautious | Full RM 20,000, lasts 3 yrs, agreed rent 93% of asking | **Empty** | RM 9,200–11,100 | RM 0 (furnishing would lose RM 5,900–7,200 per unit) |
| Base | Full RM 15,000, lasts 5 yrs, 97% | Fully furnished | RM 16,000–19,400 | RM 3,500 |
| Favourable | Full RM 10,000, lasts 6 yrs, furnished fills 1 month faster | Fully furnished | RM 23,700–28,700 | larger (see tool) |

**The one number for the owner: the break-even furniture budget.** Compare it with the quote. In Kajang the margin is thin,
so a quote above about RM 16,000 means the owner should leave the unit empty.

**For an investor.** A manager pricing a unit in a new or thinly listed building saves about RM 35 a month of error,
about **RM 840 over a tenancy**. The bigger value is avoiding a furniture spend that never pays back
(up to RM 5,900–7,200 per unit in the cautious case). At RM 30–60 a check, the customer gets 14–28 times the price.
Market (assumptions): ~13,600 live listings in KL and Selangor on one portal, turning over 4–6 times a year;
2–8% checked → **1,100–6,500 checks, RM 33,000–392,000 revenue a year.**
**Ask: RM 60,000 now, for a 6-month pilot** (data refresh, a web version of the tool, pilots with 5 agencies).
**A second RM 60,000 only if the pilot reaches 5 paying agencies and 500 checks.** In the high case revenue returns the
money within the first year. In the low case we stop after the pilot: investors risk at most RM 60,000, not RM 120,000.
The rent check alone does not pay in the low case, so the pilot sells the furnishing answer first.

## 5. What can go wrong, and what the data cannot show

1. **Asking rents are not agreed rents.** Our low case cuts them by 7%.
2. **How fast a unit fills is not in the data.** If furnished units let a month faster, furnishing wins more often. One agent interview would test this.
3. **The data is from 2023.** The DOSM index adjusts the level nationally; local Cheras and Kajang trends may differ.
4. **Unit condition, floor, view and renovation are missing.** This is most of the remaining error.
5. **Units that do not rent stay listed longer** and are over-represented, so asking rents skew high.
6. **The furniture costs are vendor and forum prices**, not quotes. Two local quotes would firm up the break-even.
7. **Business risk:** free portal estimates exist; our edge must be the furnishing answer and honest ranges.

### How we checked the numbers
- **Real mistakes we caught** (full log in the appendix): the size parser dropped every row; the "empty" rent was really
  the furnished rent (it read RM 1,792 against an actual RM 1,204, which is how we caught it); the CPI code was asserted before checking.
- **Seeded-error test:** we planted seven typical mistakes in a copy of the pipeline (leaked duplicates,
  square metres instead of square feet, an extra zero in rents, target leakage, errors in log units, the raw furnishing gap).
  Our checks caught 5 fully. The range check missed some rent typos, so **we added a building comparison: 47 of 50 caught**.
  The last three sit in buildings with only one or two listings.

---

## Appendix (outside the 5 pages)

**A. Main prompts** (from `docs/prompts_log.md`), e.g. "list all deliverables"; "verify the plan against the brief in a
separate context"; "download the data and present preliminary findings"; "compare simple and complex models"; "build an owner tool".

**B. Work of each member** (one line each, written truthfully by each member):
| Member | What they did |
|---|---|
| Sean Foong | Ran the analysis with the AI agent; built the tool; drafted the proposal |
| Member 2 | |
| Member 3 | |
| Member 4 | |

**C. Agent mistakes caught:** `docs/agent_mistakes_log.md`. **Seeded-error test:** `reports/seeded_error_test.md`.

**D. Reproduce:** `python notebooks/02_models.py`, `python notebooks/03_money.py`, `python notebooks/04_seeded_error_test.py`, `python tool/build_tool.py`.
