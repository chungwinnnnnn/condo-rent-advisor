# Stage A: tuning the lease-rent models

Development set 10,822 listings / 2,193 buildings; sealed set 2,770 / 549 (same split as 06). Inner CV: 5 folds grouped by building (whole buildings hidden). Early stopping uses 10% of the inner-training buildings, never the scored fold. Error = mean absolute error, RM a month.


Current LightGBM (fixed settings from 06): RM 304 ± 8 (1 SE)

## T1-T2 Grid results and the one-standard-error choice per family

| Family | Best setting | Best MAE (RM) | One-SE choice (simplest within 1 SE) | Its MAE (RM) | Trees (early stop) |
|---|---|---|---|---|---|
| Random forest | leaf=3, max_features=0.8 | 344 ± 8 | leaf=10, max_features=0.5 | 346 |  |
| Extra trees | leaf=10, max_features=0.8 | 359 ± 5 | leaf=10, max_features=0.5 | 361 |  |
| LightGBM | leaves=31, lr=0.03, min_child=40 | 306 ± 11 | leaves=15, lr=0.03, min_child=40 | 307 | 282 |
| XGBoost | depth=4, lr=0.03 | 310 ± 10 | depth=4, lr=0.03 | 310 | 420 |
| Neural network | hidden=(32,), alpha=0.01 | 330 ± 11 | hidden=(32,), alpha=0.01 | 330 |  |

## T3 Switch rule: does any tuned model beat the current LightGBM by more than 1 SE?

Paired by fold (same hidden buildings), so the comparison is fair.

| Model (one-SE choice) | MAE (RM) | Gain vs current (RM) | 1 SE of the gain | Clear win? |
|---|---|---|---|---|
| Random forest: leaf=10, max_features=0.5 | 346 | -41 | 8 | no |
| Extra trees: leaf=10, max_features=0.5 | 361 | -57 | 9 | no |
| LightGBM: leaves=15, lr=0.03, min_child=40 | 307 | -2 | 3 | no |
| XGBoost: depth=4, lr=0.03 | 310 | -6 | 5 | no |
| Neural network: hidden=(32,), alpha=0.01 | 330 | -25 | 5 | no |

**No switch:** no tuned model beats the current LightGBM by more than 1 SE. The current model and its export stay; notebooks 01-09 are not rerun.

## T4 Learning curve: training vs validation error as the data grows (overfitting check)

Current LightGBM and the tuned LightGBM (leaves=15, lr=0.03, min_child=40). Grouped 5-fold; a share of development buildings is used for training in each fold.

| Share of buildings | Current: train / validation (RM) | Tuned: train / validation (RM) |
|---|---|---|
| 20% | 153 / 337 | 240 / 357 |
| 40% | 170 / 325 | 238 / 329 |
| 60% | 184 / 316 | 239 / 321 |
| 80% | 195 / 306 | 234 / 309 |
| 100% | 202 / 304 | 246 / 307 |

Read: a large, steady gap between training and validation error means the model memorises buildings it has seen; validation error still falling at 100% means more data would help.

## T5 Sealed test: a disclosed second look

The sealed 20% was opened once in 06 to report the chosen model. It is opened again here only to report, not to choose: the choice above used inner CV alone.

| Model | Sealed MAE (RM) | Cheras + Kajang (RM) | Median abs. error (RM) | Within ±RM 200 |
|---|---|---|---|---|
| Current LightGBM (untuned) | 274 | 223 | 170 | 56% |
| Tuned LightGBM (leaves=15, lr=0.03, min_child=40) | 275 | 224 | 175 | 55% |

Cheras + Kajang listings in the sealed set: 414.

Random 5-fold on the development set (buildings shared), for the same two models:
- Current LightGBM: RM 254
- Tuned LightGBM: RM 268

Run time 956 s.
