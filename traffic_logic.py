"""Traffic calculation logic for the Adaptive Traffic Light Timing Prototype."""

from dataclasses import dataclass
from typing import Dict


DIRECTIONS = ["North", "South", "East", "West"]


@dataclass
class TimingResult:
    green_times: Dict[str, int]
    arrivals_per_cycle: Dict[str, int]
    capacity_by_direction: Dict[str, int]
    waiting_time: float
    queue_length: int
    vehicles_served: int


class TrafficCalculator:
    """Contains fixed timing and adaptive timing calculations."""

    def __init__(
        self,
        saturation_flow_per_lane: int = 1650,
        approach_lanes: int = 2,
        observation_minutes: int = 5,
    ) -> None:
        self.saturation_flow_per_lane = saturation_flow_per_lane
        self.approach_lanes = approach_lanes
        self.observation_minutes = observation_minutes
        self.startup_lost_time = 2
        self.fixed_green_time = 30
        self.min_green = 18
        self.max_green = 60
        self.total_adaptive_green_time = 120

    def fixed_timing(self, counts: Dict[str, int]) -> TimingResult:
        green_times = {direction: self.fixed_green_time for direction in DIRECTIONS}
        return self._calculate_metrics(counts, green_times)

    def adaptive_timing(self, counts: Dict[str, int]) -> TimingResult:
        total_traffic = sum(counts.values())

        if total_traffic == 0:
            green_times = {direction: self.min_green for direction in DIRECTIONS}
            return self._calculate_metrics(counts, green_times)

        green_times = {}
        for direction in DIRECTIONS:
            share = counts[direction] / total_traffic
            proposed = round(share * self.total_adaptive_green_time)
            green_times[direction] = max(self.min_green, min(self.max_green, proposed))

        self._balance_green_time(counts, green_times)
        return self._calculate_metrics(counts, green_times)

    def _balance_green_time(self, counts: Dict[str, int], green_times: Dict[str, int]) -> None:
        """Keep adaptive green time at the same total cycle as fixed timing."""

        current_total = sum(green_times.values())

        while current_total > self.total_adaptive_green_time:
            candidates = [
                direction for direction in DIRECTIONS
                if green_times[direction] > self.min_green
            ]
            if not candidates:
                break
            direction_to_reduce = min(candidates, key=lambda direction: counts[direction])
            green_times[direction_to_reduce] -= 1
            current_total -= 1

        while current_total < self.total_adaptive_green_time:
            candidates = [
                direction for direction in DIRECTIONS
                if green_times[direction] < self.max_green
            ]
            if not candidates:
                break
            direction_to_increase = max(candidates, key=lambda direction: counts[direction])
            green_times[direction_to_increase] += 1
            current_total += 1

    def _calculate_metrics(self, counts: Dict[str, int], green_times: Dict[str, int]) -> TimingResult:
        arrivals_per_cycle = self._arrivals_per_cycle(counts)
        capacity_by_direction = {}
        vehicles_served_by_direction = {}
        queue_by_direction = {}

        for direction in DIRECTIONS:
            capacity = self._capacity_for_green(green_times[direction])
            served = min(arrivals_per_cycle[direction], capacity)
            queue = max(0, arrivals_per_cycle[direction] - capacity)

            capacity_by_direction[direction] = capacity
            vehicles_served_by_direction[direction] = served
            queue_by_direction[direction] = queue

        total_vehicles = sum(arrivals_per_cycle.values())
        if total_vehicles == 0:
            return TimingResult(
                green_times=green_times,
                arrivals_per_cycle=arrivals_per_cycle,
                capacity_by_direction=capacity_by_direction,
                waiting_time=0,
                queue_length=0,
                vehicles_served=0,
            )

        weighted_waiting = 0
        cycle_green_time = sum(green_times.values())

        for direction in DIRECTIONS:
            arrivals = arrivals_per_cycle[direction]
            red_time = cycle_green_time - green_times[direction]
            uniform_delay = red_time / 2
            overflow_share = queue_by_direction[direction] / max(1, arrivals)
            overflow_delay = overflow_share * cycle_green_time
            weighted_waiting += arrivals * (uniform_delay + overflow_delay)

        average_waiting = weighted_waiting / total_vehicles

        return TimingResult(
            green_times=green_times,
            arrivals_per_cycle=arrivals_per_cycle,
            capacity_by_direction=capacity_by_direction,
            waiting_time=round(average_waiting, 2),
            queue_length=sum(queue_by_direction.values()),
            vehicles_served=sum(vehicles_served_by_direction.values()),
        )

    def _arrivals_per_cycle(self, counts: Dict[str, int]) -> Dict[str, int]:
        observation_seconds = self.observation_minutes * 60
        return {
            direction: round(counts[direction] * self.total_adaptive_green_time / observation_seconds)
            for direction in DIRECTIONS
        }

    def _capacity_for_green(self, green_time: int) -> int:
        effective_green = max(0, green_time - self.startup_lost_time)
        vehicles_per_second = (self.saturation_flow_per_lane * self.approach_lanes) / 3600
        return int(effective_green * vehicles_per_second)
