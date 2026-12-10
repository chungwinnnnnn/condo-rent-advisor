# Checks for the group (each key number in the pitch, checked by someone other than the person who produced it)

Record each result in `docs/numbers_checked_log.md`. Any mistake found goes in `docs/agent_mistakes_log.md`.

| # | Number in the pitch | How to check it by hand | Checked by | Result |
|---|---|---|---|---|
| 1 | Medians RM 1,800 / RM 1,000 | Open the CSV in Excel, filter furnishing, MEDIAN of rent | | |
| 2 | 13,592 clean listings; 2,114 in Cheras + Kajang | `reports/arbitrage_analysis.md` E1 table (1,011 + 415 + 688) | | |
| 3 | Rent index +6.2% | Download cpi_5d from data.gov.my; subclass 04110: Oct 2026 ÷ Mar 2023 | | |
| 4 | Cheras unit loses RM 1,059 a month; break-even gross RM 3,518 | Rebuild in Excel from the hand-check row in `docs/decisions.md` (gross 1,830; fee 15.5%; cleaning RM 100 × stays; bills 449; maintenance 3%; furniture 15,000 ÷ 36; lease 1,341) | | |
| 5 | Cheras median Airbnb gross RM 1,830 | Open the AirROI Cheras (KL) page; read the monthly median revenue | | |
| 6 | Host fee 15.5% | Airbnb Help Centre article 1857 (link in `docs/ideation/arbitrage/costs.md`) | | |
| 7 | 279 YES (2.1 in 100); 3,477 taken by the 1.5 × lease rule | `reports/arbitrage_analysis.md` E1 and D4 | | |
| 8 | Sealed lease-rent error RM 223 vs RM 283 for the building rule | `reports/sealed_test.md`; spot-check 5 test units by hand | | |
| 9 | Ask RM 140,000; maximum loss RM 123,428; gate passes 31% / 32% / 63% | `reports/money_summary.txt`; challenge each assumption listed at its end | | |
| 10 | Tool gives the same verdict as the screen | `node tests/test_arbitrage_tool.cjs` (200 random listings) | | |
