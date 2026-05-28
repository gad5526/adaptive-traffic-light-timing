import pathlib
import sys
import unittest


PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from traffic_logic import DIRECTIONS, TrafficCalculator


class TrafficCalculatorTests(unittest.TestCase):
    def setUp(self):
        self.calculator = TrafficCalculator()

    def test_fixed_timing_uses_equal_green_time(self):
        counts = {"North": 55, "South": 50, "East": 48, "West": 52}
        result = self.calculator.fixed_timing(counts)

        self.assertEqual(result.green_times, {direction: 30 for direction in DIRECTIONS})
        self.assertGreaterEqual(result.vehicles_served, 0)
        self.assertGreaterEqual(result.queue_length, 0)

    def test_adaptive_timing_gives_more_time_to_busy_direction(self):
        counts = {"North": 165, "South": 45, "East": 40, "West": 45}
        result = self.calculator.adaptive_timing(counts)

        self.assertGreater(result.green_times["North"], result.green_times["South"])
        self.assertEqual(sum(result.green_times.values()), 120)
        self.assertLessEqual(max(result.green_times.values()), self.calculator.max_green)
        self.assertGreaterEqual(min(result.green_times.values()), self.calculator.min_green)

    def test_zero_traffic_does_not_crash(self):
        counts = {"North": 0, "South": 0, "East": 0, "West": 0}
        result = self.calculator.adaptive_timing(counts)

        self.assertEqual(result.queue_length, 0)
        self.assertEqual(result.vehicles_served, 0)
        self.assertEqual(result.waiting_time, 0)

    def test_metrics_stay_non_negative_for_heavy_traffic(self):
        counts = {"North": 250, "South": 250, "East": 250, "West": 250}
        fixed = self.calculator.fixed_timing(counts)
        adaptive = self.calculator.adaptive_timing(counts)

        for result in [fixed, adaptive]:
            self.assertGreaterEqual(result.waiting_time, 0)
            self.assertGreaterEqual(result.queue_length, 0)
            self.assertGreaterEqual(result.vehicles_served, 0)

    def test_five_minute_counts_are_converted_to_cycle_arrivals(self):
        counts = {"North": 150, "South": 75, "East": 60, "West": 45}
        result = self.calculator.fixed_timing(counts)

        self.assertEqual(result.arrivals_per_cycle["North"], 60)
        self.assertEqual(result.arrivals_per_cycle["South"], 30)
        self.assertEqual(result.capacity_by_direction["North"], 25)


if __name__ == "__main__":
    unittest.main()
