import asyncio

class Simulator:
    def __init__(self, robots, robot_controller, congestion_manager, deadlock_detector, heatmap_engine):
        self.robots = robots
        self.robot_controller = robot_controller
        self.congestion_manager = congestion_manager
        self.deadlock_detector = deadlock_detector
        self.heatmap_engine = heatmap_engine
        self.is_running = False
        self.is_paused = False
        self.speed_multiplier = 1.0   # 0.25x -> 3.0x
        self.env = None

    def pause(self):
        self.is_paused = True

    def resume(self):
        self.is_paused = False

    def set_speed(self, multiplier):
        self.speed_multiplier = max(0.1, min(5.0, float(multiplier)))
        # Update all robot base speeds
        if self.env:
            for robot in self.robots:
                robot.base_speed = 8.0 * self.speed_multiplier

    async def run(self, update_callback=None):
        self.is_running = True
        print('[LMRTCS] Simulation Engine Started')

        for robot in self.robots:
            self.robot_controller.assign_path(robot)

        while self.is_running:
            if not self.is_paused:
                self.congestion_manager.update(self.robots)

                for robot in self.robots:
                    self.robot_controller.step(robot)
                    if robot.state == 'FINISHED' and self.env:
                        self.env.on_robot_finished(robot)

                self.deadlock_detector.check(self.robots)
                self.heatmap_engine.update()

            if update_callback:
                await update_callback()

            await asyncio.sleep(0.05)
