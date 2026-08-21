# backend/app/traffic_logic.py
class SignalController:
    def __init__(self, min_green=10, max_green=60, yellow_time=3):
        self.min_green = min_green
        self.max_green = max_green
        self.yellow_time = yellow_time

    def compute_timings(self, lane_densities: dict) -> dict:
        """
        lane_densities: {'lane_A': 15.0, 'lane_B': 5.0, 'lane_C': 30.0, 'lane_D': 0.0}
        """
        total_density = sum(lane_densities.values())
        timings = {}

        if total_density == 0:
            # Equal distribution if intersection is clear
            default_time = self.min_green
            return {lane: default_time for lane in lane_densities}

        total_budget = (self.max_green - self.min_green) * len(lane_densities)

        for lane, density in lane_densities.items():
            ratio = density / total_density
            allocated_time = self.min_green + (ratio * total_budget)
            timings[lane] = int(np.clip(allocated_time, self.min_green, self.max_green))

        return timings