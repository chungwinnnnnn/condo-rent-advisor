# Checkpoint 3: tool design (9 Dec 2026)

Brief: `checkpoint_3_brief.md`. Process: 3 options, then a vote (no one votes for their own option; the main session also votes), then improvements, then apply.

## Options (summaries; the full texts are in the session transcript)

### G3: "A NO tool with a maximum-lease number, every figure tested and labelled"
- **Inputs:** paste box with editable fields; costs folded away at base; one switch for average vs top-quarter host.
- **Output: 5 blocks:**
  1. Verdict, maximum lease and chance it pays. When the chance is within 5 points of the cutoff, it shows "verdict could flip".
  2. Profit low/base/high, months to repay, and the break-even percentile.
  3. Where the numbers come from: lease range, market median and range, a match label, and a warning on rule 1b.
  4. Why trust it: errors in RM, the result against the 1.5 × lease rule, and what is untested.
  5. Risks and fallback.
- **Moved out:** the price edge goes to the deal list as a rank; the outlook goes to the deck.
- **Monte Carlo:** a JavaScript simulation with 2,000 draws. The test allows a tolerance: chance within ±3 points, and the verdict matching on ≥95% of rows.
- **Cuts:** dark mode and print polish, live recalculation of the deal list.

### V3: "Max-lease first": a negotiating tool
- **Inputs:** paste box; 3 operator settings (host skill, furnishing, expected lease discount).
- **Output: 5 blocks:**
  1. Verdict card: "Offer up to RM X" against the asking rent, the chance it pays as "N in 100 simulated years" with the cutoff line marked, and a badge saying how good the data match is.
  2. Monthly money as a cost waterfall, with a warning when payback runs past a 2-year lease.
  3. Lease check, with Stage B shown as a high/medium/low rank.
  4. Risks, loss if wrong, and fallback.
  5. Why trust it (folded), with one outlook line.
- **Deal list:** sorted by the RM discount needed to reach YES; plus a lease-ceiling tab, with negative values shown as "do not lease at any price".
- **Demo:** switching the host-skill toggle flips the verdict.

### D3: "Same draws in Python and JavaScript"
- **Monte Carlo:** the notebook exports its 10,000 seed-42 draws (5 columns, about 200 KB). The JavaScript reuses them, so it gives the **identical** verdict and chance as Python, in under 50 ms.
- **Inputs:** paste box; cost case preset; furnishing quote; host skill.
- **Output: 7 blocks:**
  1. Verdict and maximum lease, with a bar showing the chance and the cutoff.
  2. Profit low/base/high and months to repay.
  3. Break-even percentile, which replaces break-even occupancy (AirROI cannot support occupancy).
  4. Market demand, with a flag on how the area was mapped.
  5. Price edge: asking rent against the median RM/sq ft in the same building.
  6. Risks: building bans, the 180-night cap, a warning on rule 1b, and the fallback.
  7. Why trust it.
- **Cut:** the outlook block.
- **Tests:** 200 random CSV rows must match exactly (profit within RM 1, chance within 0.001, identical verdict). The tool must also work offline, so it switches from Google Fonts to system fonts.

## Vote

| Voter | Vote | Reason (short) |
|---|---|---|
| G (grader) | D3 | Shared seed-42 draws give exact reproducibility, which beats G3's ±3-point tolerance |
| V (investor/operator) | D3 | The tool matches the deal list exactly, so an investor can check it without trusting a second, roughly agreeing simulation |
| D (data scientist) | V3 | Maximum lease first is the number an operator acts on; G3's 2,000 browser draws contradict the 10,000-draw stability finding |
| Main session | D3 | Verdict instability was measured (4.6% flips at 4,000 draws); only shared draws give the tool and the screen the same answer |

**Result: D3 wins 3–1.** The improvement round follows.
