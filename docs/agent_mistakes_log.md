# AI-agent mistakes caught

The brief (p.1): "If you find a mistake that the agent made and show how you found it, you get credit."
Only **real** mistakes go here. Record who found each one honestly. Entries 1–8 came up in the
2 Dec session (Sean + Claude Code). Teammates' checks add further rows.

| # | What the agent did | How it was found | Effect if missed | Fix | Found by |
|---|---|---|---|---|---|
| 1 | Size parser kept '.' from "850 sq.ft." → "850.." → not a number. **Every one of 19,991 rows was dropped** | Cleaning log printed 0 clean rows; checked one raw size value by hand | No analysis, or (if partly affected) silently biased sample | Remove spaces, extract first number (`clean._num`) | Session check (cleaning log) |
| 2 | Agent stated "CPI subclass 04110 = actual rentals" from memory, after its download of the code list silently saved a 310-byte error page | File size of the "lookup" file was 310 bytes; label not shown | Wrong series used to adjust rents to 2026 | Downloaded DOSM's MCOICOP dictionary; confirmed 04110 = "Actual rentals paid by tenants" | Session check (file size) |
| 3 | v1 plan labelled the team's own choices (duplicate removal, split by building, rent range) as brief requirements, and planned for the agent to fill this log itself | Independent review against the brief PDF in a separate context | Misstating the brief; claiming credit for checks no person made | Plan v2 labels [Brief] vs [Ours]; the group fills this log | Independent review |
| 4 | Agent repeated the brief's "~20,000 listings"; Kaggle's page says "about 10k" | Compared Kaggle metadata with the brief | Wrong data size quoted to investors | Counted the file: 19,991 raw, 13,626 clean | Session check |
| 5 | Date column compared with text dates → crash in CPI calculation | Error on run | None (crash) | Convert to timestamps | Session (crash) |
| 6 | Tier labels cut by wrong character count ("artial") | Read the printed output | Wrong labels in a chart | Fixed slice | Session (reading output) |
| 7 | `np.select` text/number type clash in the tier step | Error on run | None (crash) | `default=""` | Session (crash) |
| 8 | Scratch script named a module `C`, hiding the formula function `C()` | Error on run | None (crash) | Renamed | Session (crash) |

Most useful for the proposal: **#1** (shows why we print a cleaning log), **#2** (shows why we check
a source before using it), **#3** (shows an independent check of the agent's plan).
| 9 | Tool formula treated "Not Furnished" as the model's reference level, but the reference was "Fully Furnished" (levels sort alphabetically). The "empty" rent for a Cheras 900 sq ft unit came out at **RM 1,792**, really the furnished rent | Sanity check: compared with the actual median of similar empty Cheras condos (RM 1,204) | Every rent in the tool and the money model about 37% too high; furnishing looked unprofitable for the wrong reason | Export each category's reference level explicitly; formula adds the "Not Furnished" coefficient. Now RM 1,308 vs actual RM 1,204 | Session check (actual vs predicted) |
| 10 | Prelim script reported boosting MAE RM 235; the model script RM 258 for the same split | Two reports disagreed | Inconsistent numbers in proposal | Cause: different feature sets (prelim also used completion year, washer, cooking, playground). Proposal quotes `02_models.py` only | Session check (reconciliation) |
| 11 | "Value per check" (RM 840) used gradient boosting's error, while the tool uses the multiple linear model | Sean's walkthrough of the analysis | Value claim inconsistent with the product | Pending: recompute from repeated CV (see #12) | Walkthrough review |
| 12 | All model comparisons rested on one 80/20 split. Repeated CV shows the simple rule's new-building error averages RM 345 ± 58, not RM 297: the single split was a lucky draw for the rule | Sean asked whether different sampling was used; repeated + grouped k-fold run | Model's value for new buildings understated by about half | `notebooks/05_resampling.py`; quote repeated-CV numbers | Sean's question |
| 13 | `.gitignore` excluded every CSV, so result tables were never pushed and teammates could not run the money script | Commit refused a results file | Teammates' reruns fail | Ignore CSV/parquet only under `data/` | Session check |
| 14 | The "sealed" 20% reused the random seed of the earlier single split, and repeated CV had already scored every building, so the sealed test was not unseen | Writing up the sealed-test protocol against Lecture 2 | Sealed score slightly optimistic | Disclosed in proposal §5; truly sealed test = fresh 2026 listings | Session check (lecture review) |
| 15 | Tool showed "List it fully furnished" and "Leave it empty" for the same Kajang unit: the headline and the chance used different assumptions | Browser test of the tool | Owner gets two contradicting answers | One decision (chance vs cost-based cutoff), uncertainty centred on the user's settings | Session check (browser test) |
| 16 | Draft said "every serious model beats the rule in every round"; random forest and extra trees win only 7 of 10 | Re-reading the draft against the results table | Overclaim to investors | Corrected wording | Session check (re-read) |
