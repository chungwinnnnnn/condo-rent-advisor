# Round 2, D (data scientist)

All the new figures check out against the repo outputs: market figures; stages RM 0.14/0.46/12.5/0.9/6.6 m; multiples 2.00/1.49/0.72 and 4.06/2.91 etc.; gate 30%/62%; RM 118,900; −RM 7.6 m; RM 353/183/129; 165 units, −RM 3,947 (saving 3,708); 170/267; 32/22%; 56/40%; 224/232; 219/223; 155/35%/26.
Log rows #12, #28, #40 and #41 are credited correctly: "found by" names Sean in each.

## 1. Still wrong or inconsistent

| Line | Issue | Fix / source |
|---|---|---|
| 97–101 | The stages add up to RM 20.6 m (0.14 + 0.46 + 13.4 + 6.6). The raise and the use-of-funds table say RM 20 m | Stages 1–2 are the first units of the 430, so they come out of the RM 12.5 m (change 2) |
| 39 | "opened the sealed test once **to choose**" contradicts "chose … on development data alone" in the same bullet. The choice used cross-validation only | sealed_test steps 3–4; decisions 9 Dec |
| 71, 98 | "worst 1 in 100 runs" leaves out that these are **low-case** runs | money_summary: "worst 1 in 100 low-case pilots" |
| 8 vs 69 | Supply growth is 24.83% in §1 and 24.8% in §4 | Use one figure; §4 can point to §1 (change 4) |
| App. B row 4 | RM 224 vs 340 is Cheras + Kajang, but row 5 is all areas | All areas: RM 252 (known) vs RM 389 (new), resampling_summary |
| App. B row 10 | 0.82×–2.91× is on RM 20 m; §1 leads with multiples on RM 12.5 m | Use 0.72×–4.06× to match §1 |
| 8 | "They take any unit for a fee" is our own characterisation, not sourced | "They manage units for a fee and the owner carries the loss" |

## 2. Remaining changes (ranked)

1. **§3 line 39:** replace the last sentence with "We chose before opening the sealed test, then opened it once to report that choice and once more to report a tuned version." Space 0.
2. **§4 Stage 3:** "**Stage 3, the rest of RM 12.5 m + RM 0.9 m contingency: up to 430 units** (stages 1–2 are its first units), paid as new listing files yield new YES units." Space 0. This makes the stages sum to RM 20 m.
3. **CUT §4 line 107** (the stop-rule bullet). §5 "Demand" already gives the same rule. **−1 line.**
4. **CUT in §4 line 69:** replace "(Airbnb supply +24.8% and revenue +2.05% in 2025, Airbtics)" with "(the 2025 gap between supply and revenue, §1)". About −0.5 line.
5. **§4 lines 71 and 98:** "worst 1 in 100 low-case runs". Space 0.
6. **Appendix B:** row 4 becomes "Building rule RM 252 (known buildings) vs RM 389 (new)"; row 10 becomes "Need RM 12.5 m + RM 0.9 m; 0.72×–4.06×". Outside the body.

## 3. Appendix B: is each row real work?

| Row | Repo evidence | OK? |
|---|---|---|
| 1 | prompts_log #4: independent review, 6 gaps | Yes |
| 2 | checkpoints 1–2 (9 Dec), notebook 14 | Yes |
| 3 | prelim_findings: 5,225 re-posts; medians reproduced | Yes |
| 4 | notebook 05, resampling_summary | Yes (figures: see above) |
| 5 | notebooks 06 and 11; sealed_test | Yes |
| 6 | log #19 (range at 80%); prelim_findings (+24.2% vs raw +80%) | Yes |
| 7 | notebook 13, airbnb_demand (343 vs 346) | Yes |
| 8 | notebook 14, arbitrage_analysis E1 | Yes |
| 9 | arbitrage_analysis G1 | Yes |
| 10 | notebook 03 scale run, money_summary | Yes |
| 11 | hand_check_10dec; log #40–41 | Yes |
| 12 | log #28–29 (Sean's question) | Yes |

The sealed-test caveat in log #14 (its buildings were scored in earlier tests) is still not in the report. Log #14 says it is "disclosed in §5". Either add six words to line 39 ("its buildings had been used in earlier checks") or update the log. That is a team call.
