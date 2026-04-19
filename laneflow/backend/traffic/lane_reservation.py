class LaneReservationManager:
    def __init__(self):
        # Maps lane.id to robot.id holding the lock
        self.locks = {}
        
        # Deadlock tracking (Wait-For dependencies)
        # Maps robot.id -> lane.id they are waiting for
        self.waiting_for = {}

    def request_access(self, robot_id, lane):
        if lane is None:
            return True
            
        if not lane.is_intersection:
            # Normal lanes allow concurrent robots, we just check capacity
            if len(lane.current_occupants) >= 3:
                self.waiting_for[robot_id] = lane.id
                return False
            self.waiting_for.pop(robot_id, None)
            return True
            
        # Intersection/Narrow lane -> Requires strict lock
        if lane.id in self.locks and self.locks[lane.id] != robot_id:
            self.waiting_for[robot_id] = lane.id
            return False
            
        # Lock acquired
        self.locks[lane.id] = robot_id
        self.waiting_for.pop(robot_id, None)
        return True

    def release_access(self, robot_id, lane):
        if lane and lane.is_intersection:
            if self.locks.get(lane.id) == robot_id:
                del self.locks[lane.id]
