# Validation checks

## 1. Do the two repeats of the by-building split differ?

If the repeats were independent, two buildings sharing a fold in repeat 1 would share one in repeat 2 about 20% of the time.

| Method | Pairs still together in repeat 2 | Large buildings (20+ listings) in the same fold position |
|---|---|---|
| As run (relabel buildings, then GroupKFold) | 20% | 39% |
| GroupKFold(shuffle=True) | 20% | 24% |

## 2. Same building under different names?

0 name groups collapse to the same building once case, spaces and punctuation are ignored, covering 0 listings (0.0%). Examples: .

## 3. Bootstrap by building (re-run below in 05_resampling.py after the fixes)
