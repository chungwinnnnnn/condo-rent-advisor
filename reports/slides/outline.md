# Pitch flow: 8 minutes + 4 minutes Q&A

**Story in one line:** *"Everyone tells landlords to furnish because furnished units earn RM 800 more. We checked 13,626 listings: in the same building it's about RM 300. So we built a check that tells you when furnishing pays, and the rent to ask."*

Speakers: **A** opens and closes · **B** data and models · **C** furnishing and tool demo · **D** money and trust.
Every member must be able to explain slides 4, 5 and 6 in Q&A.

| # | Time | Speaker | Slide | What to say (key lines; say it in your own words) | Visual |
|---|---|---|---|---|---|
| 1 | 0:00–0:40 | A | **The RM 800 myth** | "Your agent says: furnish it, furnished units earn RM 800 more. A full package costs RM 10–20k. Is the agent right?" | One big number: RM 800 → ? |
| 2 | 0:40–1:20 | A | **The landlord's decision** | Three units in Cheras and Kajang. One decision per unit: list it empty, partly or fully furnished, and at what rent. Agents disagree on rent. Two mistakes cost money: too low a rent, or furniture that never pays back. | 3 unit cards; RM 4,800 = RM 200 too low × 24 months |
| 3 | 1:20–2:00 | B | **Data and how we tested** | 19,991 mudah listings → 13,626 after removing re-posts and typos; 2,150 in Cheras/Kajang. Reproduces the brief's medians exactly. DOSM rent index brings 2023 rents to today (+6.2%). Tested on listings **and whole buildings** the model never saw. | Funnel: 19,991 → 13,626 → 2,150 |
| 4 | 2:00–3:10 | B | **Simple rule vs models** | Start simple: the building's RM/sq ft × size, which any owner can do. Then 5 models up to a neural network. Tested 10 rounds each (Lecture 4: one split can be lucky). **Where a building has listings, the simple rule wins** (RM 219). Hide whole buildings and the rule falls to RM 345; multiple linear and XGBoost tie at ~RM 263 and win 10/10 rounds. Overfitting check: XGBoost +82%, linear +11%. So we use the simplest model that ties (Lecture 2: sealed test). | Bar chart with ± spread: error by method, two test designs |
| 5 | 3:10–4:10 | C | **The truth about furniture** | Compare units in the **same building, same size and rooms**: full furnishing adds 25%, about RM 280–340, not RM 800. 70% of the gap is *which buildings* are furnished. Partial adds only 8%. A washing machine adds nothing. | Two bars: RM 800 raw vs ~RM 300 same building |
| 6 | 4:10–5:20 | C | **Live demo: one number decides** | Click Cheras on the map. "Ask RM 1,684. Furnish only if under RM 19k. At RM 15k: 98% chance it pays." Click Kajang: **57% vs a 47% cutoff, a coin flip** (Lecture 4: a probability is not a decision). Drag the quote up: the answer flips. "The biggest lever is the furniture, not the rent model." | Tool, base → cautious |
| 7 | 5:20–6:20 | D | **The money** | Owner: the wrong furnishing choice costs up to RM 7,200 per unit in 2 years. Business: sold to property managers and agents who price units weekly. RM 30–60 a check vs ~RM 2,000 of pricing error avoided in a new building. 1,100–6,500 checks → RM 33k–392k a year (low/high). | Low/high table |
| 8 | 6:20–7:10 | D | **Why trust our numbers** | Real mistakes we caught: the size parser dropped every row; the "empty" rent was really the furnished rent (RM 1,792 vs actual RM 1,204). Then we planted 7 typical mistakes to test our checks: 5 caught fully; we added a building check, so rent typos are now caught 47/50. | Check table |
| 9 | 7:10–8:00 | A | **Risks and the ask** | What the data can't show: agreed vs asking rents, how fast units let, condition. **Ask: RM 60k for a 6-month pilot with 5 agencies; the next RM 60k only after 5 paying agencies and 500 checks.** You risk at most RM 60k. Close: "Before you spend RM 15,000 on furniture, spend RM 50 on a check." | Ask + milestone |

## Q&A routing (4 minutes)
| Question type | Who answers | Back-up slide |
|---|---|---|
| Market size, price, payback, the ask | D | Business assumptions |
| Data, test design, model choice, error | B | Full model table, cleaning log |
| Furnishing premium, causality, the tool | C | Within-building method, tiers |
| Limits, what can go wrong, own words | A | Limits list |

## Back-up slides
Full model table (all KL+Selangor and Cheras/Kajang) · logistic regression · range calibration (80% coverage) ·
cleaning log · furnishing tiers · DOSM index series · seeded-error test table · business assumptions.
