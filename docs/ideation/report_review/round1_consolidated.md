# Round 1 consolidated changes (main session, after G, V, D discussion)

Main-session rulings on the conflicts:
- **Market source allowed:** `docs/ideation/arbitrage/market_and_competitors.md`, only the rows it marks as confirmed on the
  source page (RM 2.2 bn / 71,101 homes; supply +24.83% vs revenue +2.05%; 145 firms / 6,277 listings, Airbtics). The deck
  already uses them; each figure gets its source named in the text.
- **Stage 1 = the 2-unit pilot (V):** RM 0.14 m, computed gate (30% base pass) and maximum loss (RM 118,900). Stage 2 = 10 units
  RM 0.46 m (G). Written as 3-4 bullets, not a table (D). The RM 20 m amount stays.
- **Rent-test headline = all areas (D):** RM 274 vs RM 373 (rule B1), median miss and % within ±RM 100 / ±RM 200 for all areas;
  Cheras + Kajang in brackets. 36 of 37 YES units are outside Cheras and Kajang.
- **Saving per unit = G's figure** for the 165 extra units the 3× rule picks (check the exact number in arbitrage_analysis.md).
- **Agent mistakes = only those the team caught, as the log credits them (D):** check the "found by" column; name the agent's
  mistake plainly (G).
- **"0% of runs lose money" = D's wording:** the 430-unit run redraws today's 37 units, so good and bad units average out; and
  only 30% of base-case pilots pass the gate (V).

## Agreed changes and who makes them (edit only your sections; Edit tool only)

**V: §1 and §4**
1. §1: conclusion and ask first: RM 20 m, released in stages; what the money buys; the multiple on money drawn (define "multiple").
2. §1: market size, why now (supply +24.83% vs revenue +2.05%) and competitors (145 firms take every unit; we screen), 2 lines max.
3. §4: staged release, 3-4 bullets: 2 units RM 0.14 m (month-7 gate) → 10 units RM 0.46 m → 430 units RM 12.5 m + RM 0.9 m
   contingency → RM 6.6 m for new cities/listing files only after the gates. Replace the "37 not 430" and "10-unit" bullets.
4. §4: worst case: pilot at most RM 118,900 lost; stress case median −RM 7.6 m at 430 units; D's caveat on 0% losing runs.
5. §4: remove file tags, line 113 and the stop-rule spin; check use-of-funds lines sum to RM 20 m after rounding (G).

**G: §3 and Appendix B**
6. §3: rent test honest: all-area headline (above), regression ties boosting in Cheras + Kajang (RM 219 vs 223), sealed test seen
   twice (second look disclosed, rent_tuning T5), random-split figure from repeated testing (RM 224 vs 232), not the lucky split.
7. §3: what YES means: median RM 155 a month, 35% chance of repaying furniture in year one, 26-month payback: a good bet on
   average with a capped downside, not a likely profit; one unit loses money in 49% of simulated years.
8. §3: saving vs the 3× rule fixed; "176 in Petaling Jaya council areas".
9. §3: "Mistakes our AI agent made, and how the team caught them": team-found log rows only.
10. §3: cut "Methods tried" and file tags.
11. Appendix B: the 12-row merged sequence (brief check → recast as operator → clean/re-posts → baselines + two splits →
    model ladder + sealed test → ranges + within-building furnishing premium +24% → Airbnb income without scraping →
    screen by cost of mistakes → screen vs 3× rule → money low/high, 430 units, stress → hand check 215 → 37 → Sean's
    leak/shuffle check). One line each, real results only, plain words.

**D: §2, §5, Appendix A and C, number fixes**
12. §2: costs on one line; AirROI to October 2026; borrowed-market areas CAN get YES (only estimated-income areas, about 4 in 10
    listings, are capped at close call); remove file tags.
13. §5: lease model miss RM 274 on new buildings (all areas); large-unit bias: 26 of 37 YES have 4-5 bedrooms, income 1.78×
    but the same RM 15,000 furniture; 37 units sit in 25 buildings; serviced-residence claim fixed (7 of 37); remove tags.
14. Appendix A: AI disclosure, 3 lines: Claude Code (code, analysis, drafts); ZZKS logo made with Qwen's image generator;
    the team owns the design and every number.
15. Appendix C: one line per member, equal contribution, from README rule 6, with deck roles.

## For the team (not in the report)
- Suriamas (5 rooms, RM 850) is still YES though mistakes log #41 calls it a room let; Desaria Villa (5 of 37 YES) was
  doubtful in the hand check.
- What investors get back (equity or profit share) and when.
- RM 6.6 m of the RM 20 m has no modelled use; consider presenting it as a later round.
