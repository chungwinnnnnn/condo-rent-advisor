# Report review: 3 agents, 2 rounds (10 Dec 2026)

Report under review: `reports/proposal/proposal_v2_draft.md` (the team's current draft, consistent with deck v3).

## What the brief requires (Project 3, docs/assignment_brief.pdf p.4)
"The business proposal has 5 pages or fewer. Write it in your own words for an investor. It covers the problem and your
proposal, the data, the analysis and its test, the money, and what can go wrong. An appendix, outside the 5 pages, gives
your main prompts and one line about the work of each member."
Read the brief PDF yourself (all pages: grading weights, what each section needs, the agent-mistakes requirement).
Project rules: `CLAUDE.md` (analysis rules 1-9, plain English for investors, every number reproducible).

## Hard rules for every agent
1. **No new analysis and no invented numbers.** Every number must already exist in a repo output:
   `reports/arbitrage_analysis.md`, `reports/money_summary.json` / `.txt`, `reports/arbitrage_screen.csv`,
   `reports/sealed_test.md`, `reports/rent_tuning.md`, `reports/price_edge.md`, `reports/airbnb_demand.md`,
   `reports/secondary_data.md`, `reports/prelim_findings.md`, `docs/ideation/arbitrage/costs.md`,
   `docs/agent_mistakes_log.md`, `docs/decisions.md`, and (rows marked confirmed only) `docs/ideation/arbitrage/market_and_competitors.md`. Check a number before you keep or add it.
2. **Main body (everything before `## Appendix`) must stay at 5 pages or fewer.** Check with
   `node docs/ideation/report_review/page_count.cjs reports/proposal/proposal_v2_draft.md` (A4, Times New Roman 12 pt).
   It is at 5 pages now, so anything added must be paid for by cutting.
3. **The ask (RM 20 million, 430 units) is a team decision (10 Dec).** You may change how it is framed, staged or
   justified, and you must say plainly where it is weak; do not change the amount. Put any recommendation to change
   the amount in your review file under "For the team", not in the report.
4. Plain English for an investor; short sentences; no jargon without a one-line meaning. No internal file
   references in the report body (e.g. "[arbitrage_analysis.md D4]") unless the team keeps a sources line.
5. Appendix B, main prompts: a short, logically progressive sequence that follows the way the brief intends the
   analysis to be built (owner and decision → data and cleaning → baselines → split and test design → model ladder
   → ranges and premium/edge → decision rule and cost of mistakes → money low/high → limits → checking the agent).
   It need not match the exact prompts used, but each step must describe work that was really done in this repo.
   About 8-12 rows; one line each; "what it produced" column with a real result.
6. Appendix C, members (user's instruction, keep the substance, equal contribution, one line each):
   Sean and Kaiden: data-analysis decisions; Zakri: presentation, report structure and design;
   Zane and Kaiden: business and proposal idea. Deck roles: CEO Zane, COO Kaiden, CTO Sean, CMO Zakri.
7. AI disclosure (keep a short one in the appendix): Claude Code for code, analysis and drafts; the ZZKS logo was
   made with Qwen's image generator. The team owns the design and every number. Do not mention planted errors.
8. Edit only with the Edit tool (exact string replacement), never Write/overwrite the report, and only inside the
   sections you are assigned in the edit step. Other agents edit other sections at the same time.

## Files
- Round N reviews: `roundN_<role>.md` (G = grader, V = investor, D = data scientist).
- Round N consolidated change list: `roundN_consolidated.md` (written by the main session after the discussion).
