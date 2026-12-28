import unittest
from dataclasses import replace

from model import Scenario, solve


class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.case = Scenario(
            wind_mw=(3, 1), duration_h=(1, 1), electrolyzer_mw=1,
            hydrogen_kg_per_mwh=1, water_m3_per_kg=1,
            desalination_m3_per_h=2, desalination_kwh_per_m3=1000,
            tank_m3=1,
        )

    def test_storage_enables_shift(self):
        stored = solve(self.case)
        no_storage = solve(replace(self.case, tank_m3=0))
        self.assertAlmostEqual(stored["hydrogen_kg"], 2)
        self.assertAlmostEqual(no_storage["hydrogen_kg"], 1.5)
        self.assertAlmostEqual(stored["periods"][0]["water_end_m3"], 1)
        self.assertAlmostEqual(stored["periods"][-1]["water_end_m3"], 0)

    def test_balances_with_unequal_durations_and_initial_inventory(self):
        case = replace(self.case, wind_mw=(2.7, 0.4, 1.8),
                       duration_h=(0.5, 2, 1.5), initial_water_m3=0.3)
        result = solve(case)
        inventory = case.initial_water_m3
        total_hydrogen = 0
        for row in result["periods"]:
            self.assertGreaterEqual(row["electrolyzer_mw"], -1e-8)
            self.assertLessEqual(row["electrolyzer_mw"], case.electrolyzer_mw + 1e-8)
            self.assertGreaterEqual(row["desalination_m3_per_h"], -1e-8)
            self.assertLessEqual(row["desalination_m3_per_h"], case.desalination_m3_per_h + 1e-8)
            self.assertGreaterEqual(row["curtailment_mw"], -1e-8)
            self.assertAlmostEqual(
                row["hydrogen_kg"],
                row["electrolyzer_mw"] * row["duration_h"] * case.hydrogen_kg_per_mwh,
            )
            self.assertAlmostEqual(
                row["wind_mw"], row["electrolyzer_mw"]
                + row["desalination_m3_per_h"] * case.desalination_kwh_per_m3 / 1000
                + row["curtailment_mw"],
            )
            inventory += (row["desalination_m3_per_h"] * row["duration_h"]
                          - row["hydrogen_kg"] * case.water_m3_per_kg)
            self.assertAlmostEqual(inventory, row["water_end_m3"])
            self.assertGreaterEqual(inventory, -1e-8)
            self.assertLessEqual(inventory, case.tank_m3 + 1e-8)
            total_hydrogen += row["hydrogen_kg"]
        self.assertAlmostEqual(inventory, case.initial_water_m3)
        self.assertAlmostEqual(total_hydrogen, result["hydrogen_kg"])

    def test_invalid_inputs_are_rejected(self):
        for case in (
            replace(self.case, wind_mw=()),
            replace(self.case, duration_h=(1,)),
            replace(self.case, duration_h=(1, 0)),
            replace(self.case, wind_mw=(float("nan"), 1)),
            replace(self.case, tank_m3=-1),
            replace(self.case, initial_water_m3=2),
            replace(self.case, water_m3_per_kg=0),
        ):
            with self.subTest(case=case), self.assertRaises(ValueError):
                solve(case)


if __name__ == "__main__":
    unittest.main()
