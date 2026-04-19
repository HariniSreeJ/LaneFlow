class SpeedControl:
    def __init__(self, base_speed=8.0):
        self.base_speed = base_speed

    def calculate_safe_speed(self, robot, lane):
        if not lane:
            return robot.base_speed
        speed = robot.base_speed
        # Significant slowdown at intersections (safety policy)
        if lane.is_intersection:
            speed *= 0.45
        # Reduce speed based on real-time congestion
        speed *= max(0.3, 1.0 - lane.congestion * 0.5)
        return max(3.0, speed)
