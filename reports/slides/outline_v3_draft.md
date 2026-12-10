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

Sections follow the format: problem → solution → technology → pricing strategy → market size → GTM → team → ask.
Competition is not a section of its own in this format. It sits in **Market size** (slide 9), because the team said it must be in the deck.

| # | Section | Time | Title (the claim) | Content | Layout | Source |
|---|---|---|---|---|---|---|
| 1 | Problem | 0:00–0:25 | **A typical Cheras Airbnb loses RM 1,059 a month** | 900 sq ft, lease RM 1,341; median Airbnb income RM 1,830; break-even RM 3,518, 2.6× the lease. "ZZKS" + team names | One big number | `arbitrage_analysis.md` D4 ⛔ |
| 2 | Problem | 0:25–1:00 | **More Airbnbs, the same income: the average unit gets worse every year** | Supply +24.8% in 2025, revenue +2.05% (Airbtics). 97.7 in 100 KL/Selangor listings lose money at average demand ⛔. Two causes: the wrong unit and too much rent | Big stat + 2 trend tiles | Airbtics; E1 ⛔ |
| 3 | Solution | 1:00–1:40 | **ZZKS leases only the units that pay back, and never above our walk-away rent** | Lease → furnish → host. Every listing gets YES / close call / NO and the most rent we would pay. We pay the owner a fixed rent and carry the loss, so we must refuse. The owner gets a fixed rent with no empty months | 3-step flow + owner benefit | `plan.md` |
| 4 | Technology | 1:40–2:30 | **Our screen prices every unit, and we model only where it beats the simple rule** | 3-row table: lease rent (model wins: off by RM 223 a month vs RM 283 for the rule, on buildings it never saw) · where to hunt for cheap leases (AUC 0.69 vs 0.49 by chance) · Airbnb income (rule kept, RM 343 vs 346). 4,000 simulated years per unit set the verdict. 39 mistakes caught and logged | Table | `reports/sealed_test.md`; `docs/agent_mistakes_log.md` |
| 5 | Technology | 2:30–3:05 | **Paste a listing, get a verdict and a walk-away rent in seconds** | Demo: one Cheras listing → NO, offer up to RM 389 ⛔ → top-quarter switch → YES → deal list | Video | `tool_demo.mp4` (re-record after rerun) |
| 6 | Technology | 3:05–3:40 | **Our moat: every unit we run teaches the screen what nobody sells** | Loop: unit → real nightly rate, occupancy, cleaning cost, agreed lease per building → screen updated → better picks, lower leases → next unit. Public tools sell area averages; the loop gives building-level results. The same code runs on a new city's listing file (tool matches the screen on 200/200). **Labelled: starts with the pilot** | Circular loop + small "new city" tag | `data_roadmap.md`; `pipeline_review.md` |
| 7 | Pricing strategy | 3:40–4:25 | **We win on the price we pay, not the price we charge** | Two prices. **What we pay the owner:** walk-away rent per unit (example: owner asks RM 1,487, our maximum RM 474 ⛔ → we walk away); target lease 15% below asking. **What guests pay:** the market's nightly rate for the area and room count (AirROI); no claim of a better nightly price. **Unit result:** a YES unit +RM 159 a month, furniture repaid in 26 months ⛔; with our cost plan (lease −15%, furnishing RM 9k, cleaning RM 69 ⚠) about +RM 600 ⛔ | Two-sided price bar + result card | D4 ⛔; `money_summary.txt` ⛔ |
| 8 | Market size | 4:25–5:05 | **A RM 2.2 bn market; we want the best 2 in 100 units, not the most** | Funnel: 71,101 holiday homes, RM 2.2 bn (DOSM 2025) → 27,302 in KL + Selangor → YES units ⛔ of 13,592 listings. Demand: 42.2 m visitors in 2025, +11.2% | Funnel | DOSM via RinggitPlus / EdgeProp; SAYS; E1 ⛔ |
| 9 | Market size (competition) | 5:05–5:40 | **We are built to say no; fee-based managers are built to say yes** | 2×2: who carries the loss (owner / operator) × how units are chosen (take what owners offer / one rule / priced per unit). Managers: fee per unit, owner carries the loss (145 managers, 6,277 KL listings; Awesome Stay 589, Guestonic 326, Cobnb 301). Hosts: one rule, 2.5–3× the rent (Truvi). ZZKS: carries the loss, prices each unit | 2×2 grid | Airbtics; Truvi |
| 10 | GTM | 5:40–6:25 | **Start where we have the data: Cheras and Kajang, best building first** | Phase 1: Cheras + Kajang, 2,146 strata listings in 395 buildings; lease the top-ranked YES units first, one per building ⛔. Units come from owners of empty units and their agents: we offer a fixed rent, no empty months, furnishing at our cost. Guests come through Airbnb and Booking.com. Phase 2: the rest of KL + Selangor YES buildings ⛔. Phase 3: the same pipeline on Penang or Johor listings. Pace: 2 units signed a month (assumption) | 3-phase timeline | `notebooks/15_listing_checks.py`; money notebook assumptions |
| 11 | Team | 6:25–6:55 | **[PLACEHOLDER: team claim]** | 4 cards: name, role, one line of relevant experience. Title set after profiles arrive | 4 cards | Team profiles (to come) |
| 12 | Ask | 6:55–8:00 | **RM [⛔] buys [⛔] units and the first building-level data in Cheras and Kajang** | Ask from the sizing curve (no gate). Use of funds; expected multiple low / base / plan / high ⛔; worst case capped by the stop rule ⛔. Limits in one line: asking ≠ agreed rents, 2023 data, area averages, building bans, owner's consent to sublet. Last spoken line, with the ask still on screen: "ZZKS leases only the condos that pay back." | Split: ask left, return right; this slide stays up for Q&A | `money_summary.txt` curve ⛔ |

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
