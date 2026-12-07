# Idea D (data moat / B2B lens): LaunchRent

**Pitch:** rent and yield checks for buildings that have no tenants yet. Before a developer launches or reprices a condo block, LaunchRent says what each unit type will rent for, empty and furnished, with a 10th-90th percentile range. This is exactly where the owner's simple rule fails, because the building has no listings.

**Who pays / decision:** developer marketing or pricing team. Decision: what rent and yield to promise buyers, and whether to bundle a furniture package. "Guaranteed rental returns" on serviced apartments are assumed common; confirm with one developer. Later: bank credit teams (buy-to-let loans on new launches) and co-living operators. Banks use panel valuers, so that sale is slow.

**Why us:** the model's measured edge is unseen buildings (sealed test Cheras+Kajang RM 218 vs rule RM 293). Overhang: 33,094 completed unsold homes worth RM 17.78bn in H1 2026 (NST); condos/apartments >60% of overhang (EdgeProp); 17,883 unsold serviced apartments H1 2025 (NAPIC via The Star). Furniture premium RM 250-340/month vs RM 10-20k cost means 3-5 year payback, longer than most guarantee periods.

**Money (assumed):** RM 8-15k per project report, or API RM 40-80k/yr. Low: 12 projects x RM 8k = RM 96k/yr. High: 50 x RM 15k + 2 API x RM 60k = RM 870k/yr. Selangor 8,354 launch units in one 2026 period (The Edge) ≈ 20 projects at an assumed 400 units each.

**Demo:** new building's area, size mix, completion year, facilities → rent range, furnished premium, gross yield at a price, furniture payback, nearest existing buildings. Reuses cleaned data, LightGBM, building split, within-building premium, CPI. New: yield calculation and a backtest on recently completed buildings (the only "new launch" proxy).

**Biggest risk:** no moat yet. PropertyGuru DataSense already sells rental tools to agents with more data. A real moat needs agreed rents and time on market: a free landlord/renter tenancy-agreement + stamp-duty tool could capture them, but Speedhome already holds such data (competitor or partner).

**Renter verdict:** more renters, but they pay little. A free renter product only helps as a data engine for agreed rents, with cold-start and Speedhome problems. The money is with developers, banks and operators.

Confidence 5/10: fit between model edge and new launches is strong; untested whether developers pay outsiders, and whether guarantees are common enough to create urgency.
