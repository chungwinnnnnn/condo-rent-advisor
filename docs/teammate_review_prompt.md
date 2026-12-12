# Prompt for teammates: end-to-end review in your own Claude Code session

How to use it:
1. Clone the repo and check out the latest work: `git clone https://github.com/chungwinnnnnn/condo-rent-advisor && cd condo-rent-advisor && git checkout zzks-v4-fixes` (use `main` instead once Sean has merged it).
2. Optional but useful: put your own lecture slides or notes (PDF) in `docs/course_notes/` before you start, so the review checks against the real course material and not only the repo's summary (`docs/lecture_concepts.md`).
3. Start Claude Code in the repo folder and paste everything in the box below. Replace `<YOUR NAME>` and `<YOUR AREA>` first.
4. Suggested split, so four people do not check the same thing: Kaiden: data and cleaning (sections A, B). Zane: models and tests (C). Zakri: money, market and pitch (D, E). Sean: tool, report vs deck consistency, and the AI log (F, G). Everyone runs section H.

The grading point: the brief rewards the team for **finding the AI agent's mistakes and fixing them ourselves**. So the agent lists suspected issues with evidence, **you** check each one by hand, and **you** decide and make the fix. Only issues you confirmed go into the log, with your name in "Found by".

```text
You are reviewing an MBA group project for Data, Models and Decisions (Asia School of Business), Final Project 3. I am <YOUR NAME>, a team member. My review area is <YOUR AREA> (all sections if blank). The deadline is Sun 13 Dec 2026, 11:59 pm.

Your job is to FIND problems and give me the evidence. Do not fix anything, do not commit, do not push, and do not edit the Google Doc, decks or published artifacts. I will check each finding by hand and make the fixes myself, because the assignment grades the team on catching and fixing the AI agent's mistakes. Being wrong in either direction costs us: do not invent issues to look thorough, and do not wave a real issue away. If you are not sure, say "unsure" and say what I should check.

Read first, in this order:
1. CLAUDE.md (project rules; some of it describes the original landlord idea, and the project later pivoted to ZZKS, a rental-arbitrage company; docs/decisions.md records the pivot).
2. docs/assignment_brief.pdf (Project 3 is on page 4; also read the general rules on report length, pitch length, AI use and grading weights).
3. Course concepts: docs/lecture_concepts.md and docs/good_practices.md, plus anything in docs/course_notes/ (my own notes, if present; trust them over the repo summary where they disagree).
4. The deliverables: reports/proposal/proposal.md (a text export of the team Google Doc, which is the master copy of the report), reports/slides/deck_v4.html with deck_v4_src.html and build_deck_v4.py, reports/slides/outline_v4.md and pitch_script_qna_v4.md (pitch script and Q&A), and tool/arbitrage.html (the Deal Desk).
5. The evidence trail: docs/decisions.md, docs/agent_mistakes_log.md, docs/prompts_log.md, docs/numbers_checked_log.md, reports/*.md, notebooks/ (01-16) and src/condo_rent/.

Then check these areas. For every check, open the file and look; do not answer from memory or from a summary.

A. Brief compliance. One business owner and one decision; a test set compared with a simple rule; error in units the owner understands (RM); money in a low and a high case with assumptions stated; limits stated; a second data source with a reason it fits; report at most 5 pages (main body) plus appendices; pitch at most 8 minutes; AI disclosure, prompts and member contributions as the brief asks. List each requirement, where it is met (file and section), and anything missing or weak.

B. Data and cleaning. Duplicates removed BEFORE any train/test split; the brief's medians reproduced (RM 1,800 fully furnished, RM 1,000 not furnished); counts stated consistently (19,991 raw; 5,252 re-posts; 13,592 clean; 13,534 condo-type; 2,156 Cheras and Kajang); building names merged before the by-building split; Cheras and Kajang counts reported. Re-run notebooks/01 if you can, and say which numbers you reproduced yourself.

C. Models and tests (course method ladder). Simple regression, multiple regression, logistic regression, random forest, boosting, neural network, or a stated reason to stop early; random split AND split by building; sealed test opened once (or the second look disclosed); cross-validation; overfitting check (train vs test gap); leakage checks; the one-standard-error choice; the cutoff set by the cost of each mistake; precision and recall where it is a targeting decision; errors in RM; a range (e.g. 10th-90th percentile), not just a point. Check that each claim in the deck and report matches reports/sealed_test.md, price_edge.md, airbnb_demand.md and arbitrage_analysis.md. Check whether a simpler model should have won anywhere (for example multiple linear regression RM 314 vs LightGBM RM 304, with a one-standard-error threshold of RM 313).

D. Money model (notebooks/03_money.py, 16). Assumptions stated and cited (host fee, cleaning, stay length, utilities, internet, furniture and resale, lease discount, deposits, staff, marketing); low, base, plan and top-quarter cases; the gate and stop rule; the regulation reserve sizing; the use of funds adds up to RM 20 m; multiples on RM 20 m vs on money called explained; "cash-positive by" defined; what is optimistic (no monthly noise, area-level income) disclosed. Recompute at least the ROI walk-through on backup slide 17 by hand.

E. Business case and pitch. TAM / SAM / SOM sources and arithmetic; competitor and rule-of-thumb claims match their cited sources; the script fits 8 minutes with the 27-second demo; every number spoken in outline_v4.md matches the deck; every Q&A answer in pitch_script_qna_v4.md is supported by a file. Flag anything an investor could attack that we have not prepared for.

F. Consistency across deliverables. The same number must be the same everywhere: report, deck v4, pitch script, Q&A file, tool, README/notes. Build a table of the 20 most important numbers (YES count, error figures, multiples, ask split, payback, profit per unit, etc.) with the value in each file, and flag every mismatch or stale figure (for example 722 instead of 705, or 430 units described as the plan).

G. The AI-mistake record (graded). Read docs/agent_mistakes_log.md and the proposal's Appendix D. For each entry check it is real (the evidence exists in the repo or git history), correctly described, and that the fix is actually in the code or text now. Flag entries where the "found by" or the fix cannot be verified, and duplicates. Then look for NEW agent mistakes nobody logged: wrong numbers, wrong method claims, overclaims, code bugs, citations that do not say what we claim (open the cited pages if you have web access; otherwise list them for me to check), and places where the agent's wording hides a limit.

H. Reproducibility. Seed 42 everywhere; every number in the deck and report traceable to code in the repo; the deck builds (`python reports/slides/build_deck_v3.py && python reports/slides/build_deck_v4.py`) without manual edits; the tool test passes (`node tests/test_arbitrage_tool.cjs`) if Node and Playwright are available. Report what you ran and the result.

Output, in this order:
1. A findings table: # | Area (A-H) | Severity (must fix before submission / should fix / note) | What is wrong | Evidence (file:line, command output, or quote) | How I can check it by hand in under 5 minutes | Suggested fix. Most severe first. Only include findings with evidence.
2. A list of the checks that PASSED, briefly, so we know what was covered.
3. A short list of things you could not check, and why.
4. For each must-fix finding, draft (do not write to the file) a row in the format of docs/agent_mistakes_log.md, with "Found by" left as "<YOUR NAME> (to confirm)". I will add only the rows I have confirmed, after I fix the issue myself.

Write the whole report to review_<YOUR NAME>_findings.md in the repo root so I can share it with the team, but do not commit it.
```

After the review (what you do, not the agent):
1. Check each finding yourself, in the file or by re-running the step. Discard ones that are wrong, and note why. A false alarm from the agent is itself worth one line in the log ("agent claimed X; checked, not true").
2. Fix confirmed issues yourself, or tell the owner of that part. The report is the Google Doc (edit it there; the repo copy is re-exported). Code and deck fixes: on a branch named `review-<your-name>`, then tell Sean before anything is merged into `main`, so two people do not change the same file.
3. Add each confirmed mistake to `docs/agent_mistakes_log.md` with your name under "Found by" and how you found it, and to the proposal's Appendix D if it changes a number in the report.
4. Post your findings file in the group chat by Sun 13 Dec, 6 pm, so there is time to fix and re-export the PDF.
