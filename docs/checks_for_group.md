# Checks for the group (each key number, verified by someone other than the person who produced it)

Record each result in `docs/numbers_checked_log.md`. Any mistake found goes in `docs/agent_mistakes_log.md`.

| # | Number in the proposal | How to check it by hand | Checked by | Result |
|---|---|---|---|---|
| 1 | Medians RM 1,800 / RM 1,000 | Open the CSV in Excel, filter furnishing, MEDIAN of rent | | |
| 2 | 2,150 Cheras+Kajang listings | `reports/prelim_findings.md`; count in Excel after removing duplicates | | |
| 3 | DOSM rent index +6.2% | Download cpi_5d from data.gov.my; subclass 04110: Oct 2026 ÷ Mar 2023 | | |
| 4 | Simple rule error RM 222 (Cheras/Kajang) | Re-run `notebooks/02_models.py`; spot-check 5 test units by hand | | |
| 5 | Full furnishing +25% in same building | Pick 3 buildings with empty and furnished units; compare RM/sq ft | | |
| 6 | Tool rent for Unit 1 (RM 1,348 empty) | Compare with listings of similar Cheras condos | | |
| 7 | Break-even RM 16,000–19,400 | Recompute one unit in Excel from the tool's table | | |
| 8 | Furniture costs RM 10–20k | Get 1–2 local quotes | | |
| 9 | Market and revenue assumptions | Challenge each assumption in `notebooks/03_money.py` | | |
