"""Unit tests for pure Smart Heating logic, with no HA imports."""

import importlib.util
import math
from pathlib import Path
import unittest

# Load the pure module independently of Home Assistant's package initializer.
path = Path(__file__).resolve().parents[1] / "custom_components/smart_heating/logic.py"
spec = importlib.util.spec_from_file_location("smart_heating_logic", path)
logic = importlib.util.module_from_spec(spec)
spec.loader.exec_module(logic)


class LogicTests(unittest.TestCase):
    def test_valid_temperature(self):
        self.assertEqual(logic.valid_temperature("-12.4"), -12.4)
        self.assertEqual(logic.valid_temperature("21.5"), 21.5)
        self.assertEqual(logic.valid_temperature(-3), -3.0)
        for value in (
            None,
            "unknown",
            "unavailable",
            "not-a-number",
            "nan",
            "inf",
            "-inf",
            math.nan,
            math.inf,
            -math.inf,
            object(),
        ):
            self.assertIsNone(logic.valid_temperature(value))

    def test_comfort_opposites_do_not_cancel(self):
        self.assertEqual(logic.comfort_and_error([(3.0, 1), (-3.0, 1)]), (70.0, 0.0))

    def test_no_valid_rooms(self):
        self.assertEqual(logic.comfort_and_error([]), (None, None))

    def test_weighted_comfort(self):
        self.assertEqual(logic.comfort_and_error([(1.0, 3), (3.0, 1)]), (85.0, 1.5))

    def test_rooms_above_target_do_not_cancel_rooms_below_target(self):
        self.assertEqual(logic.comfort_and_error([(2.0, 1), (-2.0, 1)]), (80.0, 0.0))

    def test_weighted_errors_are_used_for_demand(self):
        comfort, error = logic.comfort_and_error([(1.0, 3), (3.0, 1)])
        self.assertEqual(comfort, 85.0)
        self.assertEqual(error, 1.5)

    def test_invalid_weights_are_ignored(self):
        self.assertEqual(logic.comfort_and_error([(1.0, 0), (2.0, -1)]), (None, None))
        self.assertEqual(logic.comfort_and_error([(1.0, 2)]), (90.0, 1.0))

    def test_hysteresis(self):
        self.assertFalse(logic.hysteresis_demand(0.4, False))
        self.assertTrue(logic.hysteresis_demand(0.6, False))
        self.assertTrue(logic.hysteresis_demand(0.3, True))
        self.assertFalse(logic.hysteresis_demand(0.2, True))
        self.assertFalse(logic.hysteresis_demand(None, True))

    def test_strategy(self):
        self.assertEqual(logic.heating_strategy(None), "unavailable")
        self.assertEqual(logic.heating_strategy(6), "heat_pump")
        self.assertEqual(logic.heating_strategy(0), "pellet_priority")
        self.assertEqual(logic.heating_strategy(-10), "pellet_plus_heat_pump")
        self.assertEqual(logic.heating_strategy(-11), "pellet_plus_heat_pump")


if __name__ == "__main__":
    unittest.main()
