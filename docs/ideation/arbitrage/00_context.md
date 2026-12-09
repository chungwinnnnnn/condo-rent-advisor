# Shared context for the checkpoint agents (arbitrage pivot, 9 Dec 2026)

Read `docs/ideation/arbitrage/plan.md` (the approved plan), `CLAUDE.md`, `docs/lecture_concepts.md`,
`docs/good_practices.md`, and the brief `docs/assignment_brief.pdf` (extract with pypdf; Project 3 is on page 4).

- We are an operating company: we lease condos long-term from owners, furnish them, and let them on Airbnb.
  The one decision per listing: "rent this unit for Airbnb at RM X, yes or no". Investors (classmates acting as
  PE/VC partners, RM 1M play money each) are asked to invest in the company; the tool is our in-house edge.
- Primary data: mudah.my asking rents, Mar 2023, 13,592 clean listings, 2,742 buildings, 117 areas, KL + Selangor
  (Cheras + Kajang 2,156 listings). No Airbnb data in it. Tested rent model: LightGBM / 75% building blend,
  error RM 198-223 a month in Cheras + Kajang, calibrated 10th-90th range.
- Secondary data in the plan: AirROI market pages (area-level ADR, occupancy, seasonality, listings, bedroom mix,
  permit share, 12 months to Sep 2026; free to view, not open data; e.g. Cheras, Selangor: ADR RM 194, occupancy 33.6%,
  RM 16,887 a year, 254 listings); DOSM CPI 04110/11201/11202; area centre points `tool/area_coords.csv`;
  city-level KL figures (AirDNA ~51-57% occupancy; Airbtics RM 220/night, 56%; bnbcalc RM 282/night, 33%).
- Early finding: average Cheras Airbnb ~RM 1,407/month gross vs our estimated lease RM 1,341 for 900 sq ft.
- Deadline: upload Sun 13 Dec 2026. Team rules: concise, intentional data; no scraping (reading a handful of
  published pages by hand is allowed); never commit data or secrets; plain English for investors.
- Every decision must pass the alignment checklist in the plan (brief, CLAUDE.md, lectures, team rules).
