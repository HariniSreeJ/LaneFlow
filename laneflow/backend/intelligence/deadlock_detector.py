class DeadlockDetector:
    def __init__(self, reservation_manager, event_log):
        self.reservation_manager = reservation_manager
        self.event_log = event_log
        self.deadlocks_resolved = 0

    def check(self, robots):
        wait_for = {}
        locks = self.reservation_manager.locks
        waiting = self.reservation_manager.waiting_for

        for waiting_robot_id, lane_id in waiting.items():
            if lane_id in locks and locks[lane_id] != waiting_robot_id:
                wait_for[waiting_robot_id] = locks[lane_id]

        visited = set()
        path = set()

        def dfs(node):
            if node in path:
                return node
            if node in visited:
                return None
            visited.add(node)
            path.add(node)
            if node in wait_for:
                result = dfs(wait_for[node])
                if result:
                    return result
            path.remove(node)
            return None

        for bot_id in list(wait_for.keys()):
            deadlocked = dfs(bot_id)
            if deadlocked:
                self.resolve_deadlock(deadlocked, robots)
                self.deadlocks_resolved += 1
                break

    def resolve_deadlock(self, robot_id, robots):
        self.event_log.log(robot_id, "deadlock",
            f"Deadlock cycle detected. {robot_id} forced to yield and replan.")
        bot = next((r for r in robots if r.id == robot_id), None)
        if bot:
            self.reservation_manager.waiting_for.pop(robot_id, None)
            to_release = [lid for lid, rid in self.reservation_manager.locks.items() if rid == robot_id]
            for lid in to_release:
                del self.reservation_manager.locks[lid]
            bot.wait_ticks = 999
            bot.last_event = "Deadlock resolved - replanning"
