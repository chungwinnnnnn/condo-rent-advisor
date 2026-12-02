"""The owner's decision: which furnishing level and rent earns the most over the horizon.

Same logic as tool/owner_tool.html (kept in sync by hand; tests in notebooks/03_money.py).
Costs are assumptions from cited vendor/forum prices (docs/sources.md); confirm with a local quote.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

PARAMS = json.loads((Path(__file__).resolve().parents[2] / "tool" / "model_params.json").read_text())

OPTIONS = ["empty", "partial_aircon", "full"]
LABEL = {"empty": "Empty", "partial_aircon": "Partly furnished (with aircon)", "full": "Fully furnished"}

CASES = {
    # low = cautious for furnishing; high = favourable for furnishing
    "low": dict(cost={"empty": 0, "partial_aircon": 8_000, "full": 20_000}, life_years=3, agreed_ratio=0.93,
                empty_months={"empty": 1.0, "partial_aircon": 1.0, "full": 1.0}),
    "base": dict(cost={"empty": 0, "partial_aircon": 6_000, "full": 15_000}, life_years=5, agreed_ratio=0.97,
                 empty_months={"empty": 1.0, "partial_aircon": 1.0, "full": 1.0}),
    "high": dict(cost={"empty": 0, "partial_aircon": 4_500, "full": 10_000}, life_years=6, agreed_ratio=1.0,
                 empty_months={"empty": 1.5, "partial_aircon": 1.0, "full": 0.5}),
}


@dataclass
class Unit:
    name: str
    area: str
    property_type: str = "Condominium"
    size_sqft: float = 900
    rooms: int = 3
    bathroom: int = 2
    parking: int = 1
    fac: dict = field(default_factory=lambda: {"fac_swimming_pool": 1, "fac_gymnasium": 1, "fac_security": 1,
                                               "near_rail": 0, "fac_minimart": 0})


def empty_rent_2023(u: Unit) -> float:
    p = PARAMS
    x = (p["intercept"] + p["log_size"] * math.log(u.size_sqft) + p["rooms"] * u.rooms + p["bathroom"] * u.bathroom
         + p["parking"] * u.parking + p["fur"]["Not Furnished"] + p["property_type"].get(u.property_type, 0.0) + p["area"].get(u.area, 0.0)
         + sum(p["fac"].get(k, 0) * v for k, v in u.fac.items()) + p["smearing"])
    return math.exp(x)  # has_aircon = 0, furnishing = Not Furnished


def premium(option: str, scope: str = "cheras_kajang") -> float:
    return 0.0 if option == "empty" else PARAMS["premium"][scope][option]["pct"]


def evaluate(u: Unit, case: str = "base", horizon_m: int = 24, scope: str = "cheras_kajang") -> dict:
    c = CASES[case]
    base = empty_rent_2023(u) * PARAMS["cpi_uplift"] * c["agreed_ratio"]
    lo_f, hi_f = (math.exp(v) for v in PARAMS["range_log"])
    out = {}
    for o in OPTIONS:
        rent = base * (1 + premium(o, scope))
        used = c["cost"][o] * min(1.0, horizon_m / (12 * c["life_years"]))
        months = horizon_m - c["empty_months"][o]
        extra = rent - base
        out[o] = dict(rent=rent, rent_lo=rent * lo_f, rent_hi=rent * hi_f, cost=c["cost"][o],
                      net=rent * months - used, income=rent * months,
                      payback_m=(c["cost"][o] / extra) if extra > 0 else None)
    share_used = min(1.0, horizon_m / (12 * c["life_years"]))
    for o in OPTIONS:
        # KPI: the most this furnishing can cost and still beat leaving the unit empty
        out[o]["breakeven_cost"] = max(0.0, (out[o]["income"] - out["empty"]["income"]) / share_used)
    best = max(OPTIONS, key=lambda o: out[o]["net"])
    out["best"] = best
    out["gain_vs_empty"] = out[best]["net"] - out["empty"]["net"]
    out["gain_vs_full"] = out[best]["net"] - out["full"]["net"]
    return out


# ---------------------------------------------------------------- Lecture 4: probability, then a cost-based cutoff
def chance_full_pays(u: Unit, quote: float, case: str = "base", n: int = 4000, horizon_m: int = 24, seed: int = 42) -> dict:
    """Chance that fully furnishing beats leaving the unit empty (Lecture 4: a probability, then a cost-based cutoff).

    Uncertainty is centred on the chosen scenario (same as the tool):
      premium ~ normal from the within-building estimate and its 95% interval (Cheras/Kajang)
      furniture life ~ scenario life +/- 1 year; agreed rent ~ scenario ratio +/- 3 points;
      empty months saved by furnishing ~ scenario value +/- 0.5 (not below 0)
    Furnish when p > loss_if_wrong / (loss_if_wrong + gain_if_right)  (equivalent to expected gain > 0).
    """
    import numpy as np
    c = CASES[case]
    rng = np.random.default_rng(seed)
    pr = PARAMS["premium"]["cheras_kajang"]["full"]
    se = (pr["hi"] - pr["lo"]) / (2 * 1.96)
    prem = rng.normal(pr["pct"], se, n)
    life = np.maximum(1, c["life_years"] - 1 + 2 * rng.random(n))
    agreed = c["agreed_ratio"] - 0.03 + 0.06 * rng.random(n)
    eE = c["empty_months"]["empty"]
    saved = np.maximum(0, eE - c["empty_months"]["full"] - 0.5 + rng.random(n))
    b = empty_rent_2023(u) * PARAMS["cpi_uplift"] * agreed
    gain = b * (1 + prem) * (horizon_m - (eE - saved)) - b * (horizon_m - eE) - quote * np.minimum(1, horizon_m / (12 * life))
    p = float((gain > 0).mean())
    lw = float(-gain[gain <= 0].mean()) if (gain <= 0).any() else 0.0
    gr = float(gain[gain > 0].mean()) if (gain > 0).any() else 0.0
    cutoff = lw / (lw + gr) if (lw + gr) > 0 else 0.5
    return dict(p=p, cutoff=cutoff, furnish=p > cutoff, loss_if_wrong=lw, gain_if_right=gr, expected_gain=float(gain.mean()))
