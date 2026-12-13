# Review-round-6 estimates, reproduced from code (notebook 17)

300 runs a case, seed 42, notebook 03's gated 300-unit run; one change per estimate. Multiples are on the RM 20 m raise at month 24 (median); 'lose' = share of runs with cash at month 24 below zero.

## A. Income spread refitted to AirROI's 90th percentile

Notebook 03's 90th percentile sits on average 28% (median 26%) above AirROI's own 90th percentile for the best 300 units' markets (300 units matched). With each market's spread refitted so the two agree (ask held at RM 9.8 m; refitted ask would be RM 10.3 m):

| Case | Multiple on RM 20 m (notebook 03) | Refitted | Runs that lose (notebook 03) | Refitted | Gate passes, refitted |
|---|---|---|---|---|---|
| low | 0.85x | 0.79x | 100% | 100% | 59% |
| base | 1.12x | 1.04x | 9% | 16% | 87% |
| plan | 1.24x | 1.15x | 2% | 3% | 94% |
| high | 1.76x | 1.61x | 0% | 0% | 100% |

## B. Top quarter with every unit at its 75th percentile (no spread)

High case 1.29x on RM 20 m (notebook 03, with the full spread around p75: 1.76x). For comparison, notebook 16's shared-draw high case: 1.29x.

## C. Short-stay ban at month 18 (instead of month 20)

Low-case 90th-percentile need RM 9.98 m; with +20% minus the ask: reserve RM 2.2 m (plan: RM 1.0 m, sized on month 20). Unallocated money would fall from RM 4.8 m to RM 3.6 m. Cash at month 24, median: base RM -1.60 m, low RM -7.16 m.

## D. 8% service tax (base case)

Tax by month 24, median RM 1.27 m; base multiple on RM 20 m 1.12x before, 1.05x after. Corporate tax is not modelled.

## E. Our units against each market's active listings (best 300)

| Market | Our units | AirROI active listings | Added |
|---|---|---|---|
| Seri Kembangan | 103 | 161 | 64% |
| Cheras | 60 | 266 | 23% |
| Subang Jaya | 36 | 913 | 4% |
| Rawang | 35 | 58 | 60% |
| Cheras | 22 | 254 | 9% |

Limits: these are one-change sensitivities on notebook 03's model; they inherit its other assumptions (no month-to-month noise, 2023 listings, area-level income).
