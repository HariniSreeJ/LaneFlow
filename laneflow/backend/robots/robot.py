import math

ROBOT_COLORS = [
    "#38bdf8", "#f87171", "#4ade80", "#facc15",
    "#a78bfa", "#fb923c", "#34d399", "#e879f9"
]

class Robot:
    def __init__(self, robot_id, start_node, goal_node):
        self.id = robot_id
        self.color = ROBOT_COLORS[int(robot_id[1:]) % len(ROBOT_COLORS)]

        self.current_node = start_node
        self.goal_node = goal_node

        self.x = float(start_node.x)
        self.y = float(start_node.y)
        self.target_x = float(start_node.x)
        self.target_y = float(start_node.y)

        self.path = []
        self.path_index = 0
        self.current_lane = None
        self.current_lane_progress = 0.0

        self.speed = 8.0
        self.base_speed = 8.0

        self.state = "IDLE"
        self.wait_ticks = 0
        self.total_wait_ticks = 0
        self.tasks_completed = 0
        self.reroutes = 0
        self.last_event = ""

    def set_path(self, path):
        self.path = path
        self.path_index = 0
        self.state = "MOVING"
        self.wait_ticks = 0

    def next_step(self):
        if self.path_index < len(self.path):
            return self.path[self.path_index]
        return None

    def get_planned_route(self):
        route = [{"x": self.x, "y": self.y}]
        for step in self.path[self.path_index:]:
            route.append({"x": step['node'].x, "y": step['node'].y})
        return route

    def advance(self):
        if self.state != "MOVING":
            return False
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist <= self.speed:
            self.x = self.target_x
            self.y = self.target_y
            self.current_lane_progress = 1.0
            return True
        else:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
            if self.current_lane and self.current_lane.length > 0:
                self.current_lane_progress = max(0.0, 1.0 - dist / self.current_lane.length)
            return False

    def set_target(self, node, lane, speed):
        self.target_x = float(node.x)
        self.target_y = float(node.y)
        self.current_node = node
        self.speed = speed
        if self.current_lane:
            self.current_lane.remove_robot(self.id)
        self.current_lane = lane
        if self.current_lane:
            self.current_lane.add_robot(self.id)
            self.current_lane.usage_count += 1
        self.current_lane_progress = 0.0
        self.path_index += 1

    def wait(self):
        self.state = "WAITING"
        self.wait_ticks += 1
        self.total_wait_ticks += 1

    def resume(self):
        if self.state == "WAITING":
            self.state = "MOVING"
            self.wait_ticks = 0

    def finish(self):
        self.state = "FINISHED"
        self.tasks_completed += 1
        if self.current_lane:
            self.current_lane.remove_robot(self.id)
            self.current_lane = None
        self.last_event = f"Reached {self.goal_node.id}"
