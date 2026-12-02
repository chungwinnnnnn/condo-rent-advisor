# Preliminary findings (2 Dec 2026, provisional until checked by a teammate)

Reproduce: `python notebooks/01_prelim_analysis.py` (raw output in `reports/prelim_results.txt`).

## 1. Data
- 19,991 listings → **13,626 after cleaning** (2,809 buildings, 123 areas). Columns match CLAUDE.md.
- Largest step: **5,225 rows were the same unit re-posted** (same building, rent, size, rooms, baths, furnishing).
  Judgement call: some may be different identical units. Results barely change without this rule (below).
- Brief's medians reproduced exactly: **RM 1,800 fully furnished, RM 1,000 not furnished** (RM 1,300 partial).
- **Cheras + Kajang: 2,150 listings in 408 buildings** (KL-Cheras 1,012; Kajang 672; Selangor-Cheras 424; Bandar Mahkota Cheras 42).
  Enough to model. Local medians are lower: RM 1,600 full / RM 1,200 partial / RM 900 empty.
- Kaggle subtitle says "about 10k", the file has 19,991 rows and the brief says ~20,000. We use the file.
- Licence CC BY 4.0: cite the dataset.

## 2. Rent accuracy: test set, error in RM per month
| Test design | Method | Avg error (MAE) | Typical error (median) | Within ±RM 200 |
|---|---|---|---|---|
| A. Building already has listings | B1 building RM/sq ft × size | RM 258 | RM 167 | 58% |
| | B2 area × furnishing median | RM 415 | RM 265 | 44% |
| | Linear model | RM 306 | RM 204 | 49% |
| | Gradient boosting | **RM 235** | **RM 145** | **63%** |
| B. New building (no listings) | B1 (falls back to area) | RM 375 | RM 254 | 42% |
| | B2 | RM 443 | RM 300 | 41% |
| | Linear model | RM 307 | RM 189 | 52% |
| | Gradient boosting | **RM 296** | **RM 181** | **54%** |

**Read:** In a building with other listings, the owner's simple rule (B1) is nearly as good as the model
(RM 258 vs RM 235). In Cheras/Kajang it is a tie (RM 222 vs RM 226). The model's value is **new or thinly listed
buildings**: RM 375 → RM 296 average error (−21%). Investor message: "the simple rule is good when you have
neighbours; the model is for when you don't."

**Range:** the 10–90% range is ~RM 515 wide but covers only 66–72% of actual rents (it should cover 80%).
It is too narrow; it needs calibration before we quote it.

## 3. Furnishing: the RM 800 gap is mostly not furniture
| Comparison | Raw gap (all listings) | Same building, same size and rooms |
|---|---|---|
| Partially vs empty | +30% (RM 300) | **+7.4%** (95% CI 6.4–8.4%) ≈ RM 74/month on a RM 1,000 unit |
| Fully vs empty | +80% (RM 800) | **+24.2%** (95% CI 23.0–25.6%) ≈ RM 242/month |

Within-building sample: 10,931 units in 1,284 buildings with more than one furnishing level.
Without the re-post rule: +25.1% (robust).

Finer tiers (from the extra-facilities text), same building:
| Tier | Premium vs empty |
|---|---|
| Partial, no aircon | +6.3% |
| Partial + aircon | +8.7% |
| Full, no washer | +25.6% |
| Full + washer | +24.1% (washer adds nothing) |

**Read:** About **70% of the raw RM 800 gap comes from which buildings are furnished**
(service residences, central areas), not from the furniture. Only full furnishing moves rent meaningfully.

Illustrative payback (furniture cost **not yet sourced**: placeholder, must be cited):
on a Cheras unit worth RM 900 empty, full furnishing adds ~RM 220/month. A RM 8,000–15,000 package
pays back in roughly **36–68 months**, i.e. 1.5–3 typical tenancies, before wear and replacement.
Partial (+~RM 70/month) on RM 3,000–5,000 is a similar 43–71 months.
**This could reverse the owner's intuition: furnishing may not pay unless it fills the unit faster**,
and this data cannot show vacancy.

## 4. Secondary data used
DOSM rent price index (CPI subclass 04110, "Actual rentals paid by tenants"; label checked in DOSM's
MCOICOP dictionary): **+6.2% from Mar 2023 to Oct 2026**. Used to bring 2023 rents to today.
National and paid rents (not KL asking rents), so it is used for the low/high cases, not as an exact correction.

## 5. Open questions for the group
1. Is the re-post rule too aggressive? (Results robust; still a judgement call.)
2. Range calibration: widen to a true 80% range.
3. Furniture cost quotes (low/high) with sources.
4. Does furnishing shorten vacancy? Not in the data: an owner/agent interview could supply it.
