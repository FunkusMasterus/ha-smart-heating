"""Unit tests for pure Smart Heating logic, with no HA imports."""

import importlib.util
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
        for value in (None, "unknown", "unavailable", "nan", "inf", "-inf"):
            self.assertIsNone(logic.valid_temperature(value))

    def test_comfort_opposites_do_not_cancel(self):
        self.assertEqual(logic.comfort_and_error([(3.0, 1), (-3.0, 1)]), (70.0, 0.0))

    def test_no_valid_rooms(self):
        self.assertEqual(logic.comfort_and_error([]), (None, None))

    def test_weighted_comfort(self):
        self.assertEqual(logic.comfort_and_error([(1.0, 3), (3.0, 1)]), (85.0, 1.5))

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
        self.assertEqual(logic.heating_strategy(-11), "pellet_plus_heat_pump")


if __name__ == "__main__":
    unittest.main()
