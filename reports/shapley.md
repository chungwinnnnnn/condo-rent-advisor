# Shapley values (LightGBM, exact tree Shapley)

Model fitted on all 13,598 listings. Average estimate (the starting point) RM 1,541/month. Check: contributions add up to each estimate (largest gap RM 0.0000).

## 1. What moves a rent estimate most (average size of contribution, RM/month)

| Input | RM/month |
|---|---|
| Location (area) | 200 |
| Furnishing | 177 |
| Property type | 163 |
| Size | 158 |
| Rooms, bathrooms, parking | 82 |
| Facilities | 40 |

## 2a. Facilities: average contribution with vs without (RM/month)

| Facility | With minus without | Share of listings with it |
|---|---|---|
| Gym | +53 | 60% |
| Pool | +28 | 68% |
| Air conditioning | +25 | 54% |
| Security | +10 | 80% |
| Near public transport | -8 | 37% |
| Minimart | -45 | 51% |

## 2b. Areas with 100+ listings: average location contribution (RM/month)

Highest: KLCC +1,067, Mont Kiara +929, Bangsar South +720, KL City +528, Keramat +420.
Lowest: Semenyih -455, Kajang -381, Seri Kembangan -332, Bangi -311, Rawang -290.
Cheras -47; Kajang -381.

## 3. Cheras, 900 sq ft, 3 rooms, empty (2023 asking rent)

Start from the average: RM 1,541
- Furnishing: -272
- Rooms, bathrooms, parking: -50
- Size: -48
- Location (area): -29
- Facilities: +31
- Property type: +37
- = estimate RM 1,210 (model prediction RM 1,210)

## 4. Furnishing: what Shapley values can and cannot say

Fully furnished minus empty, average furnishing contribution: RM 447/month overall, RM 439 in Cheras and Kajang. Raw gap in medians: RM 800. Same-building estimate: about RM 280-340.
The model knows the area and property type but not the building, so part of the better buildings that furnished units sit in is credited to furnishing. Shapley values explain the model; the within-building comparison answers the owner's causal question.