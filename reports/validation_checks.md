# Validation checks

## 1. Do the two repeats of the by-building split differ?

If the repeats were independent, two buildings sharing a fold in repeat 1 would share one in repeat 2 about 20% of the time.

| Method | Pairs still together in repeat 2 | Large buildings (20+ listings) in the same fold position |
|---|---|---|
| As run (relabel buildings, then GroupKFold) | 20% | 37% |
| GroupKFold(shuffle=True) | 20% | 16% |

## 2. Same building under different names?

56 name groups collapse to the same building once case, spaces and punctuation are ignored, covering 810 listings (5.9%). Examples: Aston Kiara 3 Mont Kiara / Aston Kiara 3, Mont Kiara / aston kiara 3 mont kiara; Bam Villa / BAM VILLA; Bayu Tasik 1 / BAYU TASIK 1; BSP 21 / BSP21; Canopy Hill / Canopy hill.

## 3. Bootstrap by building (re-run below in 05_resampling.py after the fixes)
