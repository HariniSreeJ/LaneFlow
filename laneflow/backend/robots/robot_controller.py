class RobotController:
    def __init__(self, planner, traffic_controller, event_log):
        self.planner = planner
        self.traffic_controller = traffic_controller
        self.event_log = event_log

    def assign_path(self, robot, is_reroute=False):
        path = self.planner.find_path(robot.current_node, robot.goal_node)
        if path:
            robot.set_path(path)
            if is_reroute:
                robot.reroutes += 1
                robot.last_event = f"Rerouted to {robot.goal_node.id}"
                self.event_log.log(robot.id, "reroute",
                    f"Rerouted to {robot.goal_node.id} (reroute #{robot.reroutes})")
        else:
            robot.state = "WAITING"
            self.event_log.log(robot.id, "waiting", f"No path found, waiting")

    def step(self, robot):
        if robot.state == "FINISHED":
            return

        if robot.state == "MOVING" and robot.current_lane is not None:
            reached = robot.advance()
            if not reached:
                return

        next_step_info = robot.next_step()

        if not next_step_info:
            if robot.current_node.id == robot.goal_node.id:
                robot.finish()
                self.event_log.log(robot.id, "goal",
                    f"Reached goal {robot.goal_node.id}. Tasks: {robot.tasks_completed}")
            return

        next_node = next_step_info['node']
        next_lane = next_step_info['lane']

        speed = self.traffic_controller.compute_speed(robot, next_lane)

        if next_lane and next_lane.is_intersection:
            robot.last_event = f"Slowing at {next_lane.id}"
            self.event_log.log(robot.id, "safety",
                f"Slowing to {speed:.1f}px/tick at intersection {next_lane.id}")

        allowed, reason = self.traffic_controller.request_move(robot, next_node, next_lane)

        if allowed:
            robot.resume()
            robot.set_target(next_node, next_lane, speed)
            robot.advance()
        else:
            robot.wait()
            robot.last_event = f"Waiting - {reason}"
            if robot.wait_ticks > 8:
                self.event_log.log(robot.id, "reroute",
                    f"Stuck ({reason}), replanning")
                self.assign_path(robot, is_reroute=True)
