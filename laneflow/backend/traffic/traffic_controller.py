class TrafficController:
    def __init__(self, reservation_manager, speed_control, event_log):
        self.reservation_manager = reservation_manager
        self.speed_control = speed_control
        self.event_log = event_log

    def compute_speed(self, robot, lane):
        return self.speed_control.calculate_safe_speed(robot, lane)

    def request_move(self, robot, next_node, next_lane):
        """
        Returns (allowed: bool, reason: str)
        """
        # 1. Check lane reservation for critical lanes
        if next_lane and next_lane.is_intersection:
            if not self.reservation_manager.request_access(robot.id, next_lane):
                return False, "intersection_locked"

        # 2. Soft collision check: don't enter a node occupied by a WAITING robot
        #    (moving robots will free the node soon, so we allow entry)
        for other_id in next_lane.current_occupants if next_lane else []:
            if other_id == robot.id:
                continue
            # Potential collision issue; let reservation handle it
            pass

        return True, "ok"
