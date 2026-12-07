# Shapley values (LightGBM, exact tree Shapley)

Model fitted on all 13,592 listings. Average estimate (the starting point) RM 1,542/month. Check: contributions add up to each estimate (largest gap RM 0.0000).

## 1. What moves a rent estimate most (average size of contribution, RM/month)

| Input | RM/month |
|---|---|
| Location (area) | 200 |
| Furnishing | 174 |
| Property type | 161 |
| Size | 156 |
| Rooms, bathrooms, parking | 82 |
| Facilities | 45 |

## 2a. Facilities: average contribution with vs without (RM/month)

| Facility | With minus without | Share of listings with it |
|---|---|---|
| Gym | +63 | 60% |
| Air conditioning | +30 | 54% |
| Pool | +27 | 68% |
| Security | +9 | 80% |
| Near public transport | -7 | 37% |
| Minimart | -49 | 51% |

## 2b. Areas with 100+ listings: average location contribution (RM/month)

Highest: KLCC +1,080, Mont Kiara +927, Bangsar South +709, KL City +552, Keramat +378.
Lowest: Semenyih -456, Kajang -391, Seri Kembangan -330, Bangi -315, Rawang -283.
Cheras -44; Kajang -391.

## 3. Cheras, 900 sq ft, 3 rooms, empty (2023 asking rent)

Start from the average: RM 1,542
- Furnishing: -256
- Rooms, bathrooms, parking: -50
- Size: -38
- Location (area): -21
- Facilities: +44
- Property type: +44
- = estimate RM 1,263 (model prediction RM 1,263)

## 4. Furnishing: what Shapley values can and cannot say

Fully furnished minus empty, average furnishing contribution: RM 444/month overall, RM 438 in Cheras and Kajang. Raw gap in medians: RM 800. Same-building estimate: about RM 280-340.
The model knows the area and property type but not the building, so part of the better buildings that furnished units sit in is credited to furnishing. Shapley values explain the model; the within-building comparison answers the owner's causal question.