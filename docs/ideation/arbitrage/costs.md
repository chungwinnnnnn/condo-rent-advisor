# Cost inputs for the arbitrage decision (cited; read 9 Dec 2026)

Each line is either cited or labelled as an assumption. Low/high cases are used in Stage D (rule 7).
Reliability: H = official or apex-court source; M = consistent market practice or reputable portal; L = commercial blog or unattributed.

| Cost | Low | Base | High | Source | Rel. |
|---|---|---|---|---|---|
| Airbnb host fee (share of booking revenue) | 15.5% | 15.5% | 15.5% | Airbnb Help Centre art. 1857 ("In 2026, home hosts switched to a single service fee", 15.5%); Airbnb Resource Centre "Simplifying Airbnb service fees" (updated 2 Dec 2026; property-management-software hosts move by 9 Mar 2027). The old 3% split fee is not assumed | H |
| Cleaning per stay (1–3BR) | RM 70 | RM 100 | RM 250 | Malaysia4U "Airbnb Malaysia Review 2026" (avg. ~RM 100 cleaning fee per stay in KL); cleaner marketing pages RM 70 (2BR listing) to RM 150–250 (full clean). **Assumption range; get 2–3 local quotes** | L |
| Furnishing a 2–3BR for short stays | RM 9,000 | RM 15,000 | RM 25,000 | Airbtics "Starting an Airbnb in Malaysia" (2BR RM 9,424, 3BR RM 11,894; data Oct 2023–Sep 2024); SpeedHome guides (RM 15,000–25,000 mass-market 2BR KL; page blocked, from search summary) | L–M |
| Electricity | tariff | | | TNB domestic tariff from 1 Jul 2025 (energy 27.03 sen/kWh to 1,500 kWh; capacity 4.55 + network 12.85 sen/kWh); exemption threshold raised to 800 kWh (Malay Mail, 2 Oct 2026). Monthly bill for a guest unit = **assumption** from usage | H (rates) |
| Water | tariff | | | Air Selangor from 1 Sep 2025 (RM 0.65/m³ to 20 m³; condo bulk RM 2.09/m³; The Star, 2 Aug 2025) | H |
| Internet | RM 89 | RM 99 | RM 139 | Unifi fibre (RM 89 promo / RM 99 list for 100 Mbps; RM 139 list 300 Mbps) | M |
| Rental deposit (months of rent, upfront) | 3.0 | 3.5 | 4.0 | PropertyGuru and SpeedHome guides (2026): 2 security + 1 advance + 0.5 utility; 2+1+1 also seen. No statute (no Residential Tenancy Act) | M |

## Regulation (risk list, not a number)
- **National STRA guidelines not in force:** "updating and final review stage with MOTAC", then Cabinet, then the National Council for Local Government, then states (Housing Minister, written reply, Media Selangor 6 Oct 2026).
- **Selangor:** a 180-nights-a-year cap is under study, with no start date; a planning permit would be needed above 180 nights (The Star, 9 Jan 2026).
- **KL (DBKL):** short-term rental in residential zones is said to need a licence (Malaysia4U, Jul 2026; unattributed, L).
- **Building bans are lawful:** *Innab Salil v Verve Suites Mont' Kiara MC* (Federal Court, Oct 2020). A strata management body can ban short-term rentals in its house rules, so check each building's house rules before signing (Skrine alert, Oct 2020).

## KL city figures (cross-check, `data/external/city_band.csv`)
- **Airbtics:** 56% occupancy, RM 220 a night, RM 46k a year (Sep 2025–Aug 2026).
- **bnbcalc:** the page contradicts itself. Header cards say 47%, RM 262, RM 52.8k; the summary says 33%, RM 295, RM 39k. Both versions are quoted.
- **AirDNA:** blocked (403).
- **AirROI KL:** 34.5%, RM 324, RM 30.4k (12 months to Oct 2026).
- **Spread:** occupancy 33–56%, nightly rate RM 220–324, annual revenue RM 30–53k. These sources measure differently (active days, listing filters), so the band is a cross-check and a low/high band, not a point estimate.

## 12 Dec 2026 update (base case now used by notebook 14, the tool and notebook 03)

| Item | Low cost | Base | High cost | Source |
|---|---|---|---|---|
| Cleaning per stay | RM 50 | RM 69 | RM 100 (low case RM 250) | AirROI KL management companies: median cleaning fee RM 69 (Dec 2025 to Nov 2026) |
| Nights per stay | | 4.0 | | Airbtics KL 4.6; bnbcalc 4.8–5.5 (rounded down to stay cautious) |
| Utilities a month | RM 250 | RM 300 | RM 450 | TNB tariff from July 2025 (newsclip 23062025a); GetCostIdea KL averages |
| Internet a month | RM 89 | RM 89 | RM 139 | Unifi price list |
| Furniture | RM 9,000 | RM 15,000 | RM 25,000 | Airbtics; 36 months, 30% resale (assumption) |
| Lease vs asking | | 90% | 100% (low case) | Assumption; the tool's maximum rent is the negotiating line |
