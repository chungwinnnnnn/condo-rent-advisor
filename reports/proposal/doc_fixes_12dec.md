# Fixes to paste into the two team Google Docs (12 Dec, after Kaiden's consistency check)

The Google Docs are the masters, so the agent did not edit them. Each fix gives the exact text to find and the text to put in its place. Source of every new number (for checking only; the docs do not cite it): `reports/review_estimates.md` (notebook 17) or the rebuilt decks.

## A. Report: "DMD Final Project: Rental Arbitrage"

After pasting, re-export the doc to `reports/proposal/proposal.md`.

1. **Section 5, "The model" (refit figures did not reproduce)**
   - Find: `refitted to it, the base case falls to 1.03× on RM 20 m and 27% of runs lose`
   - Replace: `refitted to it, the base case falls to 1.04× on RM 20 m and 16% of runs lose`

2. **Section 5, "The model" (unallocated money after a month-18 ban)**
   - Find: `cutting the unallocated line to about RM 3.5 m`
   - Replace: `cutting the unallocated line to about RM 3.6 m`

3. **Section 5, "Demand and execution" (service tax)**
   - Find: `would take about RM 1.1 m by month 24 (base about 1.06× on RM 20 m, our estimate)`
   - Replace: `would take about RM 1.3 m by month 24 (base about 1.05× on RM 20 m)`

4. **Section 5, "Demand and execution" (a second market we would flood)**
   - Find: `103 in Seri Kembangan would add about 64% to its 161 Airbnb listings, which the model does not price in.`
   - Replace: `103 in Seri Kembangan would add about 64% to its 161 Airbnb listings, and 35 in Rawang about 60% to its 58, which the model does not price in.`

5. **Appendix A (mistake count)**
   - Find: `The team logged 47 agent mistakes, the last five found by separate-context reviewer agents in the final review;`
   - Replace: `The team logged 49 agent mistakes, five of them found by separate-context reviewer agents in the final review;`

6. **Appendix D (two new rows after row 47; change "All 47" to "All 49" in the line above the table)**

   | # | Mistake | How it was found | Fix |
   | ----- | ----- | ----- | ----- |
   | 48 | Demo video recorded before the last tool fixes (722 YES, 26-month payback, a removed room let shown) | Kaiden's consistency check: video frames against the slides | Re-recorded; decks rebuilt |
   | 49 | Review figures came from uncommitted scripts; two did not reproduce (27% → 16% of runs losing; tax RM 1.1 m → RM 1.3 m) | Kaiden's consistency check | Recomputed from code; text corrected |

7. **Section 1, paragraph 2 (the edge claim contradicted the policy table; point 3 of the review)**
   - Find: `ZZKS carries the loss itself, which is why its edge lies in the units it declines.`
   - Replace: `ZZKS carries the loss itself, so it prices every unit before it signs: its screen finds about four times as many units as the strictest published rule (income 3× the lease), at a slightly higher chance of a first-year loss (47% against 42%), and gives the highest rent to pay for each.`

8. **Section 6, first sentence (same point)**
   - Find: `Most condominiums in Kuala Lumpur and Selangor lose money as Airbnb rentals, so ZZKS earns its return from the units it declines.`
   - Replace: `Most condominiums in Kuala Lumpur and Selangor lose money as Airbnb rentals, so ZZKS leases only the units its screen passes, and only at a rent it sets.`
   - Check after pasting: the PDF still fits in 5 pages (Section 1 grows by about 25 words).

9. **Appendix B, first line (give the repository's address once)**
   - Find: `the full log is in the project repository (docs/prompts_log.md).`
   - Replace: `the full log is in the project repository, github.com/chungwinnnnnn/condo-rent-advisor (docs/prompts_log.md).`

10. **References, end of "Data" (add one entry after the Inside Airbnb line)**
   - Add: `Project repository: code, data and logs for every number in this proposal (seed 42). https://github.com/chungwinnnnnn/condo-rent-advisor`
   - Before submission: decide whether the repository stays public with the AirROI files in data/external (AirROI's terms), or is made private (then the link works only for people the team invites).

## B. Script: "ZZKS pitch script and Q&A prep (deck v4)"

1. **Header paragraph**
   - Find: `(891 words, about 6:51 at 130 words a minute, plus the 27-second demo)`
   - Replace: `(902 words, about 6:56 at 130 words a minute, plus the 27-second demo)`

2. **Slide timings in the section headings (slide 3 gained 6 words; on 13 Dec slide 8 gained 1, slide 10 gained 1, slide 12 lost 2)**
   - `3. Solution and Deal Desk demo (0:54–1:31)`
   - `4. Test and model (1:31–2:05)`
   - `5. Model selection (2:05–2:22)`
   - `6. Decision rule (2:22–3:06)`
   - `7. Unit economics (3:06–3:43)`
   - `8. Market and competition (3:43–4:19)`
   - `9. Go-to-market (4:19–4:57)`
   - `10. Risks (4:57–5:42)`
   - `11. Team (5:42–6:00)`
   - `12. Ask (6:00–6:56)`

3. **Slide 3, "Can I try it?" (the deck has no QR code)**
   - Find: `"Can I try it?" QR code on the Questions slide (the Deal Desk link must be shared publicly first).`
   - Replace: `"Can I try it?" Yes: we share the Deal Desk link after the pitch.`
   - Do the same in section 13: delete the sentence about the QR code, or ask the agent to add a QR code to the Questions slide once the public link exists.

4. **Slide 7, "Are costs realistic?" (wrong cost drivers)**
   - Find: `the biggest single drivers are lease discount and utilities`
   - Replace: `the biggest single drivers are the cleaning cost (putting back RM 100 a stay leaves 349 YES) and nights a stay (2.5 nights leaves 390); utilities and internet matter least (619 and 694)`

5. **Slide 8, "Couldn't a manager copy your screen?" (the Ask slide does not say this)**
   - Find: `from real results in the first units; we say so on the Ask slide.`
   - Replace: `from real results in the first units.`

6. **Slide 10, "Numbers behind it" (service tax)**
   - Find: `about RM 1.1 m by month 24, which would take the base case to about 1.06×`
   - Replace: `about RM 1.3 m by month 24, which would take the base case to about 1.05×`

7. **Slide 10, "Does the model flatter the result?"**
   - Find: `(refitting gives base 1.03×, 27% of runs losing)`
   - Replace: `(refitting gives base 1.04×, 16% of runs losing)`

8. **Slide 9, "Why Seri Kembangan and Cheras?" (add Rawang)**
   - Add at the end: `Rawang is the same risk on a smaller scale: our 35 units would add 60% to its 58 listings.`

9. **Slide 1, "Key words" (same point as report fixes A7 and A8)**
   - Find: `Selective: the value is in saying NO; we lease about 5 in every 100 listings.`
   - Replace: `Selective: we lease only units that pass the screen, about 5 in every 100 listings, and only at a rent we set.`

The spoken lines for slide 3 in this doc already match the new video (RM 1,487, loses RM 419), and `outline_v4.md` now matches the doc.

## C. Script: SAM now includes Johor; Penang removed (13 Dec, matches decks v3 and v4)

1. **Slide 8 SAY line**
   - Find: `KL and Selangor are about RM 0.84 billion`
   - Replace: `KL, Selangor and Johor are about RM 1.07 billion`
2. **Slide 8 "Numbers behind it"**
   - Find: `SAM RM 0.84 bn: TAM × KL and Selangor's share of units (27,302 ÷ 71,101).`
   - Replace: `SAM RM 1.07 bn: TAM × the share of units in KL, Selangor and Johor (34,576 ÷ 71,101; Johor 7,274 is the whole state, DOSM does not publish Johor Bahru alone).`
   - Find: ` Penang ruled out: new licensing and strata limits (Malay Mail, Aug 2026).`
   - Replace with nothing.

## D. Script: risk reserves as one line; exit clause answer (13 Dec, matches decks v3 and v4)

1. **Slide 10 SAY line**
   - Find: `A RM 1.0 million reserve covers a ban at month 20.`
   - Replace: `Our budget includes RM 1.2 million of risk reserves for rule changes.`
   - Find: `written consent to sublet and a break clause.`
   - Replace: `written consent to sublet and an exit clause.`
2. **Slide 12 SAY line**
   - Find: `the contingency, the regulation reserve, direct booking`
   - Replace: `the risk reserves, direct booking`
3. **Q&A "Where does the money go?"**
   - Find: `stress contingency RM 0.2 m, regulation reserve RM 1.0 m`
   - Replace: `risk reserves RM 1.2 m (stress contingency RM 0.2 m and RM 1.0 m for a ban)`
4. **Q&A on the reserve** (if the script doc has it)
   - Question becomes: `Why are the risk reserves only RM 1.2 m?` Answer starts: `RM 0.2 m covers the stress test. RM 1.0 m covers a ban at month 20, ...`
5. **New Q&A**
   - `"What if a law change bans short stays while we are tied to the leases?" We have considered that. Our tenancy agreements will include an exit clause so that we can end the lease if a legislative change stops short stays.`


## E. Use of funds by purpose, not by stage (13 Dec, team; matches decks v3 and v4, applied to the report and script docs)

- Lines: furniture RM 10.4 m; deposits and advance rent RM 1.3 m; staff, setup, software and insurance RM 1.3 m; marketing RM 0.8 m; cash buffer RM 2.2 m; risk reserves RM 1.2 m; direct booking, pricing and data RM 1.0 m; Johor Bahru option (unallocated) RM 4.8 m; less net guest income −RM 3.0 m; total RM 20 m.
- The RM 3.2 m to grow to 430 units is split by notebook 03 (money_summary.json scale.extension.funds) and added to the lines above.
- Slide 12 SAY line and the "Where does the money go?" answer follow outline_v4.md.
