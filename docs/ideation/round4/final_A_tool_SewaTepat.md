# Iteration 4, A (marketplace): SewaTepat + demo tool spec

**Name:** SewaTepat ("the right rent").
**Vision:** a neutral owner brief at every vacancy for rental agencies: what rent the unit can really ask, what each empty week costs, whether furnishing pays back. Agencies talk owners down from over-asking and away from furniture that won't pay back. RM 49 per brief with agreed rent + days empty reported back, otherwise RM 79; those reports are data no portal has. Launch in the 30 busiest Cheras/Kajang buildings.

**Demo: one HTML page, four blocks**
Inputs (one row): building (dropdown; unknown → area fallback), size sq ft, bedrooms, owner's asking rent, furnished yes/no.
1. **Asking rent vs range:** bar with 10th-90th range and owner's price marked; verdict ("RM 250 above the range"); basis ("this building has 14 listings" / "model estimate, new building"). Real: model + CPI uplift.
2. **What each empty week costs:** rent ÷ 4.33; "your extra RM 200 is lost if the unit stays empty X weeks longer". Real arithmetic.
3. **Empty or furnished:** Empty RM X vs Furnished RM Y (24% premium with range), payback months on RM 16k furniture (cited, editable), break-even empty weeks. Real.
4. **Why trust this:** test error RM 218 vs RM 293 rule; 59% within ±RM 200; 2023 asking rents; greyed mock line "Agreed rents reported here: 0 of 3 needed" (labelled mock).
Print button → agency-branded brief (branding mock).

**Cut:** annual desk plan (test in pilot only); keep the renter link out of the demo.
