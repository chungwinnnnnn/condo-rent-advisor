# Deck outline v3 (DRAFT for review, 10 Dec): ZZKS, angel-investor pitch in 8 sections

Status: **not approved.** No slide is built before approval.
⛔ = waits for Sean's rerun of notebooks 14 and 03 (the figure will change). ⚠ = a teammate must open the source page first.
All other figures are in `docs/ideation/arbitrage/market_and_competitors.md` or the reports named in the Source column.

**Positioning (one line):** *ZZKS leases only the condos that pay back. Our screen says no to almost every unit, and every unit we run makes the screen better.*

**What the deck does not claim, and why** (agreed limits; an angel or the lecturer can break each one in Q&A):
- **Not "first mover".** 145 managers already run 6,277 KL listings (Airbtics). Arbitrage in KL is not new. Our "first" is narrower: the first operator we know of that gives every unit a verdict and a walk-away rent before signing. We say "we know of", because competitors' methods are not public.
- **Not "our models beat competitors".** We have no results from real units, and we do not know how competitors choose units. We compare our screen with the published rule of thumb (2.5–3× the rent), not with a named company.
- **Not "market share capture".** A selective model cannot be a share story: our screen passes about 2 in 100 listings ⛔. The ambition is to own the best units, not the most units. This is the uniqueness, so the deck says it openly.
- **The moat is built, not owned.** The data loop starts with the pilot. The technology section labels it as the plan.

Small headings above each title name the section only (e.g. "Technology · Model Selection"): no numbering, no "the", no slogans. Competition and Go-to-market Strategy are headed as such.
Sections follow the format: problem → solution → technology → pricing strategy → market size → GTM → team → ask (the ask closes).
Two additions the brief forces: competition sits in **Market size** (slide 11); **What can go wrong** (slide 13) is its own short slide, because the brief lists it in the proposal and as an investor question, and judgement (limits) is 20% of the grade.
15 slides in 8 minutes: about 32 seconds each. The technology section gets the most time, because the analysis is 25% of the grade.

## Brief requirements → where they are in the deck

| Brief requirement (`docs/assignment_brief.pdf`, p. 1–2) | Slide |
|---|---|
| One owner, one decision | 3: the owner is ZZKS; the decision is "lease this unit at RM X: YES / close call / NO" |
| Test the model on a test set | 4–5: buildings sealed from training, opened once |
| Compare with a simple rule the owner can use today | 5: nine methods vs the building rule; one Airbnb-income rule kept because no model beat it |
| Error in units the owner knows | 5: RM a month, and the share within ±RM 200 |
| Money, with a low case and a high case | 9 (one unit) and 15 (the company) |
| What the data cannot show | 13 |
| Agent mistakes found, and how they were found | 8 (one example on the slide; all 39 in the appendix) |
| Investor questions: how large, why trust, how much, when back, what can go wrong | 10 · 4–8 · 15 · 15 · 13 |

## Slides

| # | Section | Time | Title (the claim) | Content | DMD concept shown (small tag on the slide) | Layout | Source |
|---|---|---|---|---|---|---|---|
| 0 | Cover | (plays while the speaker starts) | **ZZKS** | The team's 10-second ZZKS logo animation, full screen, silent, plays once and holds on the logo; tagline "Condo rental arbitrage · Klang Valley", team names, course, school and date fade in at the end | — | Full-bleed video | `reports/slides/cover_intro.mp4` (team's file, audio removed) |
| 2 | Problem | 0:00–0:55 | **More Airbnbs, the same income: the average unit gets worse every year** | Supply +24.8% in 2025, revenue +2.05% (Airbtics). 97.7 in 100 KL/Selangor listings lose money at average demand ⛔. Two causes: the wrong unit and too much rent | — | Big stat + 2 trend tiles | Airbtics; E1 ⛔ |
| 3 | Solution | 0:55–1:25 | **ZZKS leases only the units that pay back, and never above our walk-away rent** | The owner is our own company; the one decision for each listing: lease it at RM X, YES / close call / NO, and the most rent we would pay. Lease → furnish → host. We carry the loss, so we must refuse. The landlord gets a fixed rent with no empty months | — | 3-step flow + decision card | `plan.md` |
| 4 | Technology | 1:25–2:05 | **We tested every model on whole buildings it had never seen, after removing re-posts** | 19,991 listings → 13,592 after cleaning; re-posts removed **before** any split; the brief's medians reproduced (RM 1,800 / RM 1,000) as our first benchmark. Split: 10,822 listings in 2,193 buildings to build and compare (5 rounds, each building hidden once); 2,770 listings in 549 buildings sealed and opened once at the end. Error always in RM a month | Garbage in, garbage out; build your own benchmark; seal the test (practise / check / seal); split by building | Funnel left, 3-step test strip right | `clean.py`; `reports/sealed_test.md` |
| 5 | Technology | 2:05–2:50 | **Nine methods on unseen buildings: boosting won the lease rent, and the rule owners use broke down on new buildings** | Chart, Stage A (lease rent), error on hidden buildings, RM a month: area rule 449 · building rule 391 · simple linear 505 · multiple linear 314 · random forest 344 · extra trees 359 · **LightGBM 304** · XGBoost 310 · neural network 341. The building rule is RM 175 on buildings it knows and RM 391 on new ones (+123%): it memorises. Choice: lowest error, and the simplest within one standard error; tuning 5 families changed nothing. Sealed test, Cheras + Kajang: RM 223 vs RM 283 for the rule; 67% vs 50% within ±RM 200. Say it: multiple linear was only RM 10 behind. Two side rows: Stage B where to hunt: random forest, AUC 0.69 vs 0.49, RM 7,376 vs 8,065 viewing cost per 100 listings. Stage C Airbnb income: no model beat the average of other markets (RM 343 vs 346, leave-one-out), so we kept the rule | Method ladder vs a simple rule; overfitting (gap learned vs unseen); cross-validation; one-standard-error rule; AUC, precision/recall and cost of mistakes; leave-one-out | Bar chart (9 bars, learned-data error as a ghost bar) + 2-row side table | `reports/sealed_test.md`; `reports/rent_tuning.md`; `reports/price_edge.md`; `reports/airbnb_demand.md` |
| 6 | Technology | 2:50–3:25 | **A probability is not a decision: we sign only when the chance of paying back beats the cost of being wrong** | Each unit: 4,000 simulated years of demand, costs and rent (low / base / high). YES when chance of repaying the furniture > loss ÷ (loss + gain); a loss at the base case is always NO. Areas without their own Airbnb market page are capped at close call | A probability is not a decision: draw the line by the cost of each mistake; simulation for low/high cases | Cutoff diagram | `notebooks/14_arbitrage_screen.py`; `docs/lecture_concepts.md` |
| 7 | Technology | 3:25–3:50 | **Paste a listing, get a verdict and a walk-away rent in seconds** | Demo: one Cheras listing → NO, offer up to RM 389 ⛔ → top-quarter switch → YES → deal list. Tool matches the screen on 200/200 test listings | — | Video | `tool_demo.mp4` (re-record after rerun); `tests/test_arbitrage_tool.cjs` |
| 8 | Technology | 3:50–4:25 | **Why trust the numbers: we checked the agent, and the moat is data nobody sells** | Left: 39 agent mistakes caught and logged. Example: the bedroom factors gave Puchong 4-room units 3.28× the area's median income and 3-room units 0.67×; we found it while checking why all top buildings were in Puchong or PJ, and capped it (log #37). Right: the data loop. Each unit we run gives real nightly rates, occupancy, cleaning cost and agreed lease per building → better picks → next unit. **Labelled: starts with the pilot.** The same code runs on a new city's listing file | Check the AI before sign-off (sycophancy); garbage in, garbage out; capture is the moat | Two columns | `docs/agent_mistakes_log.md`; `data_roadmap.md` |
| 9 | Pricing strategy | 4:25–5:00 | **We win on the price we pay, not the price we charge** | **What we pay:** walk-away rent per unit (owner asks RM 1,487, our maximum RM 474 ⛔); target lease 15% below asking. **What guests pay:** the market nightly rate for the area and room count; no claim of a better nightly price. **One unit, low / base / plan / high:** base +RM 159 a month, furniture repaid in 26 months ⛔; plan (lease −15%, furnishing RM 9k, cleaning RM 69 ⚠) about +RM 600 ⛔ | Low and high cases | Two-sided price bar + 4 case tiles | D4 ⛔; `money_summary.txt` ⛔ |
| 10 | Market size | 5:00–5:25 | **A RM 2.2 bn market. We serve only the units that pay back.** | TAM: holiday homes in Malaysia, 71,101 homes, RM 2.2 bn (DOSM 2025). SAM: KL + Selangor, 27,302 homes, RM 0.84 bn (estimate: TAM × 27,302 ÷ 71,101). SOM: condos that pass our screen, YES listings × median Airbnb income a year ⛔ (notebook 14 now exports it). Demand: 42.2 m visitors in 2025, +11.2% | — | TAM / SAM / SOM as nested circles (not to scale), values to the right | DOSM via RinggitPlus / EdgeProp; SAYS; E1 ⛔ |
| 11 | Market size (competition) | 5:25–5:50 | **We are built to say no; fee-based managers are built to say yes** | 2×2: who carries the loss (owner / operator) × how units are chosen (take what owners offer / one rule / priced per unit). Managers: fee per unit, owner carries the loss (145 managers, 6,277 KL listings; Awesome Stay 589, Guestonic 326, Cobnb 301). Hosts: one rule, 2.5–3× the rent (Truvi). ZZKS: carries the loss, prices each unit | — | 2×2 grid | Airbtics; Truvi |
| 12 | GTM | 5:50–6:20 | **Start where we have the data: Cheras and Kajang, best building first** | Phase 1: Cheras + Kajang, 2,146 strata listings in 387 buildings; top-ranked YES units first, one per building ⛔. Units from owners of empty units and their agents: fixed rent, no empty months, furnishing at our cost. Guests via Airbnb and Booking.com. Phase 2: other KL + Selangor YES buildings ⛔. Phase 3: same pipeline on Penang or Johor listings. Pace: 2 units signed a month (assumption) | — | 3-phase timeline | `notebooks/15_listing_checks.py`; money notebook assumptions |
| 13 | What can go wrong | 6:20–6:45 | **Five things our data cannot show, and how we cap each one** | Asking ≠ agreed rents → negotiate to the walk-away rent. 2023 listings → rents raised by CPI (+6.2%). Income is area-level, not per building → hand check of Airbnb listings in each building. Building bans and owner's consent → checked before signing. Hosting may be average, not top-quarter → stop rule ends the unit | Interpolation vs extrapolation; garbage in, garbage out | 5-row risk → cap table | Limits in `arbitrage_analysis.md`; `money_summary.txt` |
| 14 | Team | 6:45–7:05 | **[PLACEHOLDER: team claim]** | 4 cards: name, role, one line of relevant experience. Title set after profiles arrive | — | 4 cards | Team profiles (to come) |
| 15 | Ask | 7:05–8:00 | **RM [⛔] buys [⛔] units and the first building-level data in Cheras and Kajang** | Ask from the sizing curve (no gate). Use of funds. **When you get it back:** 24-month multiple low / base / plan / high ⛔. Worst case capped by the stop rule ⛔. Last spoken line, with the ask on screen: "ZZKS leases only the condos that pay back." | Low and high cases | Split: ask left, return and timing right; stays up for Q&A | `money_summary.txt` curve ⛔ |

## Q&A lines to prepare (full list in `docs/qa_prep.md`)
- "Are you first?" → "No. Arbitrage in KL is common. We know of no operator that prices each unit before signing; their methods are not public, so we do not claim more."
- "Why can't Cobnb copy this?" → "They can copy the screen. They earn a fee on every unit, so refusing units costs them. Our loop gives building-level data only from units we run."
- "Why so few units?" → "Because most units lose money. We grow by city (GTM, phase 3) and by the loop (the data loop), not by taking bad units."
- "What if the screen is wrong?" → "The stop rule caps the loss, and the pilot gives the first real test."

## Open before building
1. Sean's rerun: every ⛔ figure, the ask on the ask slide, the demo re-record.
2. Team profiles for the team slide.
3. ⚠ AirROI cleaning cost RM 69, read by hand.
4. Optional evidence for the screen slide: real Airbnb earnings in YES vs NO buildings (hand check, about 10 + 10 buildings).
