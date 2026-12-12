# Shared-draw check of the 300-unit scale run (notebook 16)

300 runs per case; the best 300 of today's 705 YES units, in a random signing order; 24 leases a month. Multiples on the RM 20 m raise, median (10th-90th). Independent = notebook 03 (each unit its own income draw; reproduces reports/money_summary.json). Shared = one income draw per run, used by every unit.

| Case | Mode | Gate passes | Multiple on RM 20 m | Multiple on money called | Runs that lose money | Cash at month 24 (RM) | Units ended by stop rule | Still running at month 24 | Payback month (median) |
|---|---|---|---|---|---|---|---|---|---|
| low | independent | 60% | 0.85x (0.79-0.99) | 0.58x | 100% | -2,941,419 | 130 | 170 | 49 |
| low | shared | 32% | 0.98x (0.87-1.14) | 0.27x | 84% | -355,132 | 0 | 300 | never |
| base | independent | 89% | 1.12x (1.00-1.19) | 1.24x | 9% | 2,308,358 | 124 | 176 | 23 |
| base | shared | 49% | 0.99x (0.99-2.08) | 0.87x | 57% | -109,811 | 0 | 300 | 63 |
| plan | independent | 94% | 1.24x (1.16-1.32) | 1.50x | 2% | 4,887,438 | 107 | 193 | 20 |
| plan | shared | 54% | 1.00x (0.99-1.97) | 0.95x | 54% | -56,098 | 0 | 300 | 44 |
| high | independent | 100% | 1.76x (1.64-1.91) | 2.55x | 0% | 15,217,661 | 61 | 239 | 3 |
| high | shared | 77% | 1.29x (0.99-3.11) | 1.46x | 22% | 5,776,835 | 0 | 300 | 18 |

Funding need (low case, 90th percentile + 20%): independent RM 9,800,000; shared RM 12,500,000; the raise is RM 20,000,000.

Read: with independent draws the portfolio earns near the average YES unit. If one income level applies to every unit, the median run sits near the median unit, so the spread of outcomes is far wider. The Stage 1 gate now reads that shared level from the first 10 units: in the shared base case it passes in 49% of runs (independent 89%), and a run that fails stops at 10 units, which caps the loss. The headline cases stay on independent draws; this result is disclosed next to them.
