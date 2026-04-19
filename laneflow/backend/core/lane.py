class Lane:
    def __init__(self, lane_id, source, target, length, congestion=0.0, safety_level=1.0, is_intersection=False):
        self.id = lane_id
        self.source = source
        self.target = target
        self.length = length
        self.congestion = congestion
        self.safety_level = safety_level
        self.is_intersection = is_intersection
        
        # dynamic tracking
        self.current_occupants = set()
        self.usage_count = 0

    def add_robot(self, robot_id):
        self.current_occupants.add(robot_id)

    def remove_robot(self, robot_id):
        self.current_occupants.discard(robot_id)

    @property
    def is_congested(self):
        return self.congestion > 0.8
