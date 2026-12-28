"""Illustrative offshore wind, desalination and hydrogen dispatch."""

from dataclasses import dataclass
import math

import numpy as np
from scipy.optimize import linprog


@dataclass(frozen=True)
class Scenario:
    wind_mw: tuple[float, ...]
    duration_h: tuple[float, ...]
    electrolyzer_mw: float
    hydrogen_kg_per_mwh: float
    water_m3_per_kg: float
    desalination_m3_per_h: float
    desalination_kwh_per_m3: float
    tank_m3: float
    initial_water_m3: float = 0.0


def solve(scenario: Scenario) -> dict:
    """Maximize hydrogen production with a cyclic water inventory."""
    wind = np.asarray(scenario.wind_mw, dtype=float)
    duration = np.asarray(scenario.duration_h, dtype=float)
    if wind.ndim != 1 or not wind.size or duration.shape != wind.shape:
        raise ValueError("wind and duration must be nonempty vectors of equal length")
    if not np.all(np.isfinite(wind)) or np.any(wind < 0):
        raise ValueError("wind must contain finite nonnegative values")
    if not np.all(np.isfinite(duration)) or np.any(duration <= 0):
        raise ValueError("durations must contain finite positive values")
    scalars = (
        scenario.electrolyzer_mw, scenario.hydrogen_kg_per_mwh,
        scenario.water_m3_per_kg, scenario.desalination_m3_per_h,
        scenario.desalination_kwh_per_m3, scenario.tank_m3,
        scenario.initial_water_m3,
    )
    if any(not math.isfinite(x) or x < 0 for x in scalars):
        raise ValueError("capacities and coefficients must be finite and nonnegative")
    if scenario.hydrogen_kg_per_mwh <= 0 or scenario.water_m3_per_kg <= 0:
        raise ValueError("hydrogen yield and water consumption must be positive")
    if scenario.initial_water_m3 > scenario.tank_m3:
        raise ValueError("initial water cannot exceed tank capacity")

    n = len(wind)
    # Variables are electrolysis power, desalination flow, curtailment, end inventory.
    objective = np.zeros(4 * n)
    objective[:n] = -duration * scenario.hydrogen_kg_per_mwh
    a_eq = np.zeros((2 * n + 1, 4 * n))
    b_eq = np.zeros(2 * n + 1)
    for t in range(n):
        a_eq[t, t] = 1
        a_eq[t, n + t] = scenario.desalination_kwh_per_m3 / 1000
        a_eq[t, 2 * n + t] = 1
        b_eq[t] = wind[t]
        row = n + t
        a_eq[row, t] = duration[t] * scenario.hydrogen_kg_per_mwh * scenario.water_m3_per_kg
        a_eq[row, n + t] = -duration[t]
        a_eq[row, 3 * n + t] = 1
        if t:
            a_eq[row, 3 * n + t - 1] = -1
        else:
            b_eq[row] = scenario.initial_water_m3
    a_eq[-1, -1] = 1
    b_eq[-1] = scenario.initial_water_m3
    bounds = (
        [(0, scenario.electrolyzer_mw)] * n
        + [(0, scenario.desalination_m3_per_h)] * n
        + [(0, None)] * n
        + [(0, scenario.tank_m3)] * n
    )
    result = linprog(objective, A_eq=a_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if not result.success:
        raise RuntimeError(f"HiGHS failed ({result.status}): {result.message}")
    power, desal, curtailed, water = np.split(result.x, 4)
    hydrogen = power * duration * scenario.hydrogen_kg_per_mwh
    return {
        "hydrogen_kg": float(hydrogen.sum()),
        "periods": [
            {
                "wind_mw": float(wind[t]),
                "duration_h": float(duration[t]),
                "electrolyzer_mw": float(power[t]),
                "desalination_m3_per_h": float(desal[t]),
                "curtailment_mw": float(curtailed[t]),
                "water_end_m3": float(water[t]),
                "hydrogen_kg": float(hydrogen[t]),
            }
            for t in range(n)
        ],
    }
