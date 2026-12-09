# Checkpoint 3 brief: tool design (9 Dec 2026)

**Question for the agents:** how should `tool/arbitrage.html` be designed? Decide its inputs, output blocks, the deal list, and how the verdict is shown.

## Inputs

**Analysis results** (reports/rent_tuning.md, price_edge.md, airbnb_demand.md, arbitrage_analysis.md):
- **Stage A (lease rent):** no switch. The current LightGBM model stays. Sealed-test error is RM 274 a month (Cheras + Kajang RM 223).
- **Stage B (price-edge classifier):** passes its gate. Random forest AUC 0.69 vs area base rate 0.49, and RM 7,376 vs RM 8,065 per 100 listings. Its predicted chances are inflated, so it is shown as a rank only.
- **Stage C (Airbnb demand by area):** distance to KLCC does not predict demand. Areas without their own market page use the average of the 26 other markets (RM 1,622 a month).
- **Stages D and E (deal screen):**
  - Verdicts per 100 listings: **2.1 YES / 39.7 close call / 58.3 NO**.
  - Median base profit is −RM 1,218 a month. Break-even needs a unit that earns more than about 75% of the Airbnbs in its area.
  - Top-quarter host: 23.5 YES per 100.
  - Lease 15% below asking: 3.0 YES per 100.
  - Low-case gate: 0.1 YES per 100.
  - YES units: median profit RM 159 a month; furnishing repaid in about 26 months.
- **Risk:** listings mapped by the same-city-council rule (rule 1b, mostly PJ suburbs) get 15% YES vs 2% for exact-name matches.
- **Maximum lease table** by market × bedrooms. Many of these values are below the asking lease, and some are negative.

**Plan step 3 (current draft):**
- Paste-listing box, with parsed fields the user can edit, and cost inputs.
- **Output blocks:**
  1. Verdict and the chance it pays
  2. Price edge
  3. Market demand
  4. Monthly profit (low / base / high) with the cost breakdown
  5. Time to profit and break-even occupancy
  6. Risks and the fallback
  7. Outlook
  8. Why trust it
- Deal list tab.
- Reuses the SewaTepat tree-walk JavaScript and style.
- Playwright test: the JavaScript output must match the CSV within RM 1.

**Constraints:**
- The build must finish by about 11 Dec, so that the money case and the deck can follow.
- Plain English for investors.
- The 8-minute pitch includes a demo.
- No scraping: the user pastes the listing.
- The tool must run offline as one HTML file.
