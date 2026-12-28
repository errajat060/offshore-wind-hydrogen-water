"""Run a synthetic, four-period example."""

from model import Scenario, solve


def main():
    scenario = Scenario(
        wind_mw=(4, 8, 2, 6),
        duration_h=(1, 1, 1, 1),
        electrolyzer_mw=5,
        hydrogen_kg_per_mwh=20,
        water_m3_per_kg=0.01,
        desalination_m3_per_h=1.5,
        desalination_kwh_per_m3=5,
        tank_m3=1,
    )
    result = solve(scenario)
    print("Synthetic example; not measured or validated.")
    print(f"Hydrogen: {result['hydrogen_kg']:.3f} kg")
    print("Period  Wind MW  Electrolyzer MW  Desal m3/h  Tank end m3  Curtailed MW")
    for i, row in enumerate(result["periods"], 1):
        print(
            f"{i:>6} {row['wind_mw']:>8.3f} {row['electrolyzer_mw']:>16.3f}"
            f" {row['desalination_m3_per_h']:>11.3f} {row['water_end_m3']:>12.3f}"
            f" {row['curtailment_mw']:>13.3f}"
        )


if __name__ == "__main__":
    main()
