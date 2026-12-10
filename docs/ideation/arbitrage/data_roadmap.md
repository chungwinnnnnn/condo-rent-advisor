# Data roadmap: where to find which units are better (10 Dec 2026)

**The gap.** The screen knows Airbnb income per **area** (AirROI market pages), not per **building** or **unit**. Most of the difference between a good unit and a bad one sits at building and unit level. The sources below are ordered by how much they would improve the screen.

## Demand: what a unit earns on Airbnb

| # | Source | What it gives | Access and limits | When |
|---|---|---|---|---|
| 1 | **Our own pilot** | Actual nightly rate, occupancy and cleaning cost per building | Ours, and nobody else has it. Slow: 2–5 units at first | Pilot |
| 2 | Paid market data licence (AirROI API, AirDNA, Airbtics) | Listing- or building-level revenue and occupancy | Paid; the licensed route (free pages forbid scraping and database building). Prices and terms not yet checked | After the gate |
| 3 | Hand sample of Airbnb listings in a candidate building | Nightly rates and calendar fullness of 5–10 comparable listings | Free; read by hand only (Airbnb terms forbid scraping). For a shortlist, not for 13,000 units | **Now (sheet below)** |
| 4 | Management companies' performance pages (AirROI, Airbtics rankings) | Occupancy and rate per operator; shows which buildings professionals choose | Free to read by hand (AirROI: team rule, one page at a time) | **Now** |

## Supply and risk: what a unit costs, and whether short stays are allowed

| # | Source | What it gives | Access and limits | When |
|---|---|---|---|---|
| 5 | Current rental listings (mudah.my, PropertyGuru, iProperty) | 2026 asking rents (our data is March 2023) | By hand or through a partner agency; no scraping (team decision, 2 Dec) | Pilot |
| 6 | **Partner agents** | Agreed rents, and which owners allow subletting | Relationships. Ours once built | After the gate |
| 7 | Building by-laws (JMB/MC) | Whether the building bans short stays (lawful, Federal Court 2020) | No database; call or visit. **Must-check before any lease** | **Now** |
| 8 | Council licensing lists (DBKL, MBPJ) under the coming STRA rules | Licensed buildings and units | Not available yet (national guidelines not in force) | Later |
| 9 | DOSM holiday-homes bulletin | Holiday homes by district (first official count, 2025) | Free, official; market-level crowding check | Now |

## Unit quality: why one unit in a building earns more than another

| # | Source | What it gives | Access and limits | When |
|---|---|---|---|---|
| 10 | Listing text and photos | Floor, view, condition, renovation (missing today) | On the listing; graded by hand or with AI | Pilot |
| 11 | OpenStreetMap | Distance to MRT/LRT, malls, hospitals, universities | Open data, free | Later |
| 12 | Tourism Malaysia hotel data | Hotel occupancy by state and month | Free, official; seasonality cross-check | Later |

**Moat note for the pitch:** sources 2–4 and 9–12 are open to any competitor. Only 1 and 6 are ours.

## Hand-check sheet: top 20 YES buildings (`hand_check_top20.csv`)

Ranked by the building's median base-case profit over **all** its listings (from `tool/arbitrage_params.json`, deal list), so it can differ from `reports/arbitrage_analysis.md` E3, which uses YES units only. Building summaries only; no listing rows.

**How to fill one row (about 15 minutes):**
1. Search Airbnb for the building name. Count the listings found (`airbnb_listings_found`).
2. Note the nightly rate of up to 5 listings of a similar size, for a weekday 2–4 weeks ahead (`nightly_rate_5_listings_rm`).
3. Look at the calendar of the same listings for the next 30 days; note the share of nights not available (`calendar_booked_next_30d_pct`). Owner blocks also show as unavailable, so this is a rough sign only.
4. Note any management company names on the listings (`managers_seen`).
5. Search "<building> Airbnb ban" and, if possible, ask the management office (`short_stay_ban_jmb`: yes / no / unknown).
6. Decide `keep_on_shortlist` (yes / no) and say why in `notes`.

Read pages by hand only; never copy whole pages or use tools that scrape.

**Problems already visible in the sheet (agent check, 10 Dec):**
- **11 of the 20 buildings have only 1 listing.** Their profit is one unit's estimate, not a building figure. Treat them as leads, not results.
- **Row 2 is named "Puchong"**, an area, not a building. Likely a data error: drop unless the listing shows a real building.
- **Row 1, Desaria Villa (Puchong), RM 2,717 a month**, is far above every other building. Check the property type and size before use: it may be a landed or large unit that the bedroom factor overstates.
- **"Harmoni Apartment", "Apartment Harmoni" and "Apartmen Harmoni"** (rows 7, 8, 14) may be one building under three names. If so, the "one unit per building" rule is broken; record it in `notes`. Notebook 07's name check ignores only case, spaces and punctuation; it does not catch reordered or misspelt words ("Apartmen").
