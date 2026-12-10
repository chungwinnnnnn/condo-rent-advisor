# Deck outline v3 (DRAFT for review, 10 Dec): Arbinb, angel-investor pitch

Status: **not approved.** No slide is built before approval.
⛔ = waits for Sean's rerun of notebooks 14 and 03 (the figure will change). ⚠ = a teammate must open the source page first.
All other figures are in `docs/ideation/arbitrage/market_and_competitors.md` or the reports named in the Source column.

**Positioning (one line):** *Arbinb leases only the condos that pay back. Our screen says no to almost every unit, and every unit we run makes the screen better.*

**What the deck does not claim, and why** (agreed limits; an angel or the lecturer can break each one in Q&A):
- **Not "first mover".** 145 managers already run 6,277 KL listings (Airbtics). Arbitrage in KL is not new. Our "first" is narrower: the first operator we know of that gives every unit a verdict and a walk-away rent before signing. We say "we know of", because competitors' methods are not public.
- **Not "our models beat competitors".** We have no results from real units, and we do not know how competitors choose units. We compare our screen with the published rule of thumb (2.5–3× the rent), not with a named company.
- **Not "market share capture".** A selective model cannot be a share story: our screen passes about 2 in 100 listings ⛔. The ambition is to own the best units, not the most units. This is the uniqueness, so the deck says it openly.
- **The moat is built, not owned.** The data loop starts with the pilot. Slide 8 labels it as the plan.

| # | Time | Title (the claim) | Content | Layout | Source |
|---|---|---|---|---|---|
| 1 | 0:00–0:25 | **A typical Cheras Airbnb loses RM 1,059 a month** | 900 sq ft, lease RM 1,341; median Airbnb income RM 1,830; break-even RM 3,518, 2.6× the lease. "Arbinb" + team names | One big number | `arbitrage_analysis.md` D4 ⛔ |
| 2 | 0:25–1:05 | **More Airbnbs, the same income: the average unit gets worse every year** | Supply +24.8% in 2025, revenue +2.05% (Airbtics). 97.7 in 100 KL/Selangor listings lose money at average demand ⛔. The losses have two causes: the wrong unit and too much rent | Big stat + 2 trend tiles | Airbtics; E1 ⛔ |
| 3 | 1:05–1:45 | **Arbinb leases only the units that pay back, and never above our walk-away rent** | Lease → furnish → host. Every listing gets YES / close call / NO and the most rent we would pay. We pay the owner a fixed rent; we carry the loss, so we must refuse | 3-step flow | `plan.md` |
| 4 | 1:45–2:25 | **We are built to say no; fee-based managers are built to say yes** | 2×2: who carries the loss (owner / operator) × how units are chosen (take what owners offer / one rule / priced per unit). Managers: fee on each unit, owner carries the loss (145 managers, 6,277 KL listings; Awesome Stay 589, Guestonic 326, Cobnb 301). Hosts: one rule, 2.5–3× the rent (Truvi). Arbinb: carries the loss, prices each unit | 2×2 grid | Airbtics; Truvi |
| 5 | 2:25–3:00 | **A RM 2.2 bn market; we want the best 2 in 100 units, not the most** | Funnel: 71,101 holiday homes, RM 2.2 bn (DOSM 2025) → 27,302 in KL + Selangor → YES units ⛔ of 13,592 listings → buildings ⛔. Demand: 42.2 m visitors in 2025, +11.2%. Growth: the same screen in Penang and Johor (slide 9) | Funnel | DOSM via RinggitPlus / EdgeProp; SAYS; E1 ⛔ |
| 6 | 3:00–3:45 | **Our edge 1: a walk-away rent for every unit before we negotiate** | Example Cheras 3-room: owner asks RM 1,487; our maximum RM 474 ⛔ → we walk away. Lease model on buildings it had never seen: off by RM 223 a month vs RM 283 for the simple rule. Where to hunt for cheap leases: AUC 0.69 vs 0.49 by chance | One example left, 2 proof numbers right | `reports/sealed_test.md`; D4 ⛔ |
| 7 | 3:45–4:25 | **Our edge 2: we model only where it beats the simple rule** | 3-row table: lease rent (model wins, RM 223 vs 283) · where to hunt (model wins, AUC 0.69) · Airbnb income (rule kept, RM 343 vs 346). Verdict cutoff set by the cost of each mistake. 39 analysis mistakes caught and logged | Table | `reports/sealed_test.md`, `docs/agent_mistakes_log.md` |
| 8 | 4:25–5:05 | **Our moat: every unit we run teaches the screen what nobody sells** | Loop: unit → real nightly rate, occupancy, cleaning cost, agreed lease per building → screen updated → better picks and lower leases → next unit. Public tools sell area averages; our loop gives building-level results. **Labelled: starts with the pilot** | Circular loop | `data_roadmap.md` |
| 9 | 5:05–5:35 | **The same pipeline runs on the next city's listings** | Runs again by code: cleaning → lease model and tests → screen → tool (tool matches the screen on 200/200). Manual: a column map for a new source; reading the new market pages | Flow, two colours | `pipeline_review.md`; option (b) |
| 10 | 5:35–6:10 | **Paste a listing, get a verdict and a walk-away rent** | Demo: one Cheras listing → NO, offer up to RM 389 ⛔ → top-quarter switch → YES → deal list | Video | `tool_demo.mp4` (re-record after rerun) |
| 11 | 6:10–6:55 | **A YES unit earns RM 159 a month; our levers raise it, and a stop rule caps the loss** | YES unit +RM 159 a month, furniture repaid in 26 months ⛔. Our plan (lease −15%, furnishing RM 9k, cleaning RM 69 ⚠): about +RM 600 a unit ⛔. Worst case capped by the stop rule ⛔. Limits: asking ≠ agreed rents, 2023 data, area averages, building bans, owner's consent to sublet | 3 cards + limits strip | `money_summary.txt` ⛔ |
| 12 | 6:55–7:25 | **[PLACEHOLDER: team claim]** | 4 cards: name, role, one line of relevant experience. Title set after profiles arrive | 4 cards | Team profiles (to come) |
| 13 | 7:25–8:00 | **RM [⛔] buys [⛔] units and the first building-level data in Cheras and Kajang** | Ask from the sizing curve (no gate). Use of funds; expected multiple low / base / plan / high ⛔; what investors own at the end: the data loop's first results | Split: ask left, return right | `money_summary.txt` curve ⛔ |

## Q&A lines to prepare (full list in `docs/qa_prep.md`)
- "Are you first?" → "No. Arbitrage in KL is common. We know of no operator that prices each unit before signing; their methods are not public, so we do not claim more."
- "Why can't Cobnb copy this?" → "They can copy the screen. They earn a fee on every unit, so refusing units costs them. Our loop gives building-level data only from units we run."
- "Why so few units?" → "Because most units lose money. We grow by city (slide 9) and by the loop (slide 8), not by taking bad units."
- "What if the screen is wrong?" → "The stop rule caps the loss, and the pilot gives the first real test."

## Open before building
1. Sean's rerun: every ⛔ figure, the ask on slide 13, the demo re-record.
2. Team profiles for slide 12.
3. ⚠ AirROI cleaning cost RM 69, read by hand.
4. Optional evidence for slide 6: real Airbnb earnings in YES vs NO buildings (hand check, about 10 + 10 buildings).
