# Pipeline review: how the data becomes the insight (10 Dec 2026)

**The insight we need:** which units to lease, the most rent to pay for each, and the profit and cash to expect.
**Agreed with Sean (10 Dec): fix the pipeline before the money case and the slides.**

| Step | What it does | Weak point found | Fix (status) |
|---|---|---|---|
| 1. Clean listings | Ranges, duplicates; 13,592 rows | No property-type filter | **F2** strata units only; dropped types counted in the report (notebook 14) |
| 2. Building identity | `prop_name` after spelling merge | Same building under reordered names ("Harmoni" ×3); place names as buildings ("Puchong") | **F3** building key ignores word order and "apartmen"; place-name listings capped at CLOSE CALL, in the screen and the tool (`src/condo_rent/clean.py`) |
| 3. Lease cost | 2023 asking rent × CPI 1.062 | Asking ≠ agreed rent | Stated limit; agreed rents later from partner agents |
| 4. Market income | AirROI area median and spread | Area level, not building level | No quick fix: top-20 hand check now (`hand_check_top20.csv`), pilot data later (`data_roadmap.md`) |
| 5. Bedroom factor | AirROI ratio per market and size | Noisy, not rising with rooms, 4BR about 3× | **F1** 4+ rooms capped at the pooled 1.78; isotonic (never falls with more rooms) |
| 6. Costs | Cited low/base/high | Cleaning RM 100 vs RM 69 unchecked; AirROI revenue includes guest cleaning fees (glossary, from search) | Teammate checks both on AirROI by hand |
| 7. Verdict | Cost-of-mistake cutoff; a base-case loss is NO | One-listing buildings top the ranking | **F4** shrunk profit n/(n+3) for ranking only; verdicts unchanged |
| 8. Rule comparison | vs 1.5 × lease | Easy comparison (mistakes log #36) | **F5** 1.5×, 2×, 2.5×, 3× table |
| 9. Market mapping | Rule 1b "same council" | About half the YES units rest on PJ's figures | **F6** YES with and without rule 1b |
| Tool | Same draws as the screen | Market-page cap never ran (mistakes log #35) | Fixed; place-name cap added; parity test passes the building name |

## Run order (Sean's machine; the data is only there)

```bash
python notebooks/14_arbitrage_screen.py
python notebooks/03_money.py
python tool/build_arbitrage.py
node tests/test_arbitrage_tool.cjs
```

Then read, in `reports/arbitrage_analysis.md`: section **F** (YES count after each fix), **E3** (YES units, single-listing buildings, with/without rule 1b, top buildings by shrunk profit) and **D4** (rules of thumb). In `reports/money_summary.txt`: "Our plan" and the sizing curve.

**Expect the YES count, the top buildings and the money case to fall.** Agree the final pool before any slide is rebuilt. Rebuild the hand-check sheet from the new top buildings (E3), keeping any rows already filled in.

## Tested here (agent container, no real data)
- Helpers in `src/condo_rent/clean.py`: the three "Harmoni" names give one key; type filter keeps condo, apartment, service residence, flat, "Townhouse Condo", studio, duplex and drops "Others", missing and "Bungalow House"; place-name check.
- Isotonic step: Puchong [0.74, 0.61, 0.67, 1.78 after cap] → [0.67, 0.67, 0.67, 1.78]; Rawang [0.74, 0.40, 1.17, 1.06] → [0.57, 0.57, 1.12, 1.12].
- Both notebooks compile; notebook 03 smoke-tested on a synthetic screen file (`--fast`, writes nothing). **Notebook 14 is not run here**: it needs the raw data and `data/external/`.
- Tool rebuilt from the current parameters; in a headless browser, both caps work and there are no page errors. The full parity test needs the new screen CSV.

## Listing-only checks on the real file (10 Dec, `python notebooks/15_listing_checks.py`)

| Check | Result |
|---|---|
| Brief medians | Fully furnished RM 1,800; partly RM 1,300; not furnished RM 1,000 (matches the brief) |
| Clean listings / building names / keys | 13,592 / 2,742 / 2,720 (19 keys merge 2–3 names) |
| F2 unit types dropped | 58 ("Others"); kept: condo 5,542, apartment 3,771, service residence 3,501, flat 502, studio 130, duplex 58, townhouse condo 30 |
| F3 place-name listings | 20 (Pandan Perdana 11, Bukit Subang 2, 7 single listings) after the i-City / Solaris Dutamas exception (mistakes log #39) |
| Cheras / Kajang | 2,156 listings (Cheras 1,426, Kajang 688, Bandar Mahkota Cheras 42); 2,146 after F2; 395 buildings (387 after F2) |

Notebook 14 and the money run still need `data/external/` from Sean.
