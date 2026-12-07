# Ideation brief: reframe the product (shared by all agents)

## Why we are doing this
Sean (team lead) thinks the current product ("rent check + furnish-or-not answer for landlords") is too narrow for a startup.
His hypothesis: there are far more people looking to rent than landlords, so a product for **renters** may be bigger.
Test this hypothesis honestly. Do not accept it just because he suggested it; do not reject it by reflex either.

## Hard constraints (from the course brief, ASB Data, Models and Decisions, Final Project 3)
- The project "helps one business owner make one decision", answered with data. The proposal "can be a plan for this owner,
  or a new company that sells your answer to many owners with the same problem". A renter is not a business owner, so a
  renter product must still have a business owner (customer, partner or the startup itself) making one data-backed decision.
- Must: test the model on a test set, compare with a simple rule the owner can use today, error in units the owner knows
  (RM), money in a low case and a high case, what the data cannot show.
- Grading: business case 25% (problem, market, money), analysis 25%, judgement 20% (limits, checked numbers, own words), pitch 20%.
  Classmates act as PE/VC investors and ask: how big is the problem, why trust the numbers, how much money, when back, what can go wrong.
- Pitch 14 Dec 2026, upload 13 Dec. Proposal ≤5 pages. Time left: about one week. The idea must be buildable as a demo tool
  (a single self-contained HTML page) from the data below in a few days.

## Data we already have and have already cleaned (keep using it)
- Kaggle "rent-pricing-kuala-lumpur-malaysi": mudah.my rental **asking** prices, March 2023, KL + Selangor, CC BY 4.0.
  19,991 raw rows → 13,598 clean listings, 2,746 buildings, ~120 areas; Cheras + Kajang 2,147 listings.
  Columns: building name, completion year, rent, area, property type, rooms, parking, bathrooms, size, furnishing, facilities text.
- Second source: DOSM consumer price index for rent (+6.2% from Mar 2023 to Oct 2026) to bring 2023 rents to today.
- Limits: asking rents, not agreed rents; 2023 data; no time on market (vacancy cannot be measured); no floor/view/condition;
  one listings site; no tenant data at all (no incomes, no searches, no who-rented-what).

## What the analysis already shows (numbers reproducible from the repo)
- Rent model (LightGBM): for a building it has never seen, average error RM 304/month (all areas), RM 279 Cheras+Kajang;
  sealed test Cheras+Kajang RM 218 vs RM 293 for the simple rule (building RM/sq ft × size). 59% within ±RM 200.
- When the building already has listings, the simple rule is about as good as the model. The model's edge is new / thinly listed buildings.
- Furnishing: raw gap RM 800 (RM 1,800 vs RM 1,000), but within the same building full furnishing adds only ~24% (~RM 250-340/month).
  About 70% of the raw gap is which buildings are furnished, not the furniture. Furniture costs RM 10k-20k, payback 3-5 years.
- A classifier predicts whether a listing is furnished (AUC 0.77 vs 0.69 rule). Shapley values show location and size dominate.
- Current business case is weak: rent checks at RM 30-60 → low case revenue RM 33k/yr (loses money), high case RM 392k/yr.

## Market facts you may use (verify or cite if you search; label anything assumed)
- Malaysia: roughly a quarter of households rent; Klang Valley is the biggest rental market. Tenants usually pay 2+1 months deposit
  (security + utility) up front. Agents are usually paid by the landlord (often one month's rent for a 1-2 year tenancy).
- Existing players: PropertyGuru / iProperty (listing portals, paid by agents), mudah.my, Speedhome (zero-deposit rental platform),
  Brickz (transaction prices), EdgeProp. Co-living operators and property managers run many units.

## Output format for your idea (≤450 words, plain English, no jargon)
1. **Name and one-line pitch**
2. **Customer who pays** (and who uses it, if different) and the **one decision** it helps make
3. **Why now / why us** (what the data and our model let us do that others can't)
4. **How it makes money** (price, who pays, rough low/high revenue in RM with assumptions labelled)
5. **What we build this week** (the demo tool) and **what analysis it reuses vs. needs new**
6. **Biggest risk** and how the pitch handles it
7. **Verdict on the renter hypothesis** in 2-3 sentences
