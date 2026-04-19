import random
import time
from core.graph import Graph
from core.node import Node
from core.lane import Lane

from planning.astar import AStarPlanner
from planning.cost_function import compute_cost

from robots.robot import Robot
from robots.robot_controller import RobotController

from traffic.traffic_controller import TrafficController
from traffic.lane_reservation import LaneReservationManager
from traffic.speed_control import SpeedControl

from intelligence.congestion_manager import CongestionManager
from intelligence.heatmap_engine import HeatmapEngine
from intelligence.deadlock_detector import DeadlockDetector

from simulation.simulator import Simulator
from utils.event_log import EventLog

class Environment:
    def __init__(self):
        self.graph = Graph()
        self.robots = []
        self.event_log = EventLog(max_size=80)

        self.build_graph()
        self.build_robots()

        self.start_time = time.time()

        # Modules
        self.planner = AStarPlanner(self.graph, compute_cost)
        self.res_manager = LaneReservationManager()
        self.speed_control = SpeedControl(base_speed=22.0)
        self.traffic_controller = TrafficController(self.res_manager, self.speed_control, self.event_log)
        self.robot_controller = RobotController(self.planner, self.traffic_controller, self.event_log)

        self.congestion_manager = CongestionManager(self.graph)
        self.heatmap_engine = HeatmapEngine(self.graph)
        self.deadlock_detector = DeadlockDetector(self.res_manager, self.event_log)

        self.simulator = Simulator(
            self.robots,
            self.robot_controller,
            self.congestion_manager,
            self.deadlock_detector,
            self.heatmap_engine
        )

        # Metrics
        self.total_tasks = 0

    def build_graph(self):
        rows, cols = 5, 6
        X_SCALE = 120
        Y_SCALE = 100
        X_OFFSET = 50
        Y_OFFSET = 50

        for r in range(rows):
            for c in range(cols):
                node = Node(f"N{r}_{c}", X_OFFSET + c * X_SCALE, Y_OFFSET + r * Y_SCALE)
                self.graph.add_node(node)

        for r in range(rows):
            for c in range(cols):
                n1 = self.graph.get_node(f"N{r}_{c}")
                # Horizontal edges
                if c < cols - 1:
                    n2 = self.graph.get_node(f"N{r}_{c+1}")
                    is_intersect = (r == 2)  # Middle row is an intersection corridor
                    safety = 2.0 if is_intersect else 1.0
                    l1 = Lane(f"L_{n1.id}>{n2.id}", n1, n2, X_SCALE, safety_level=safety, is_intersection=is_intersect)
                    l2 = Lane(f"L_{n2.id}>{n1.id}", n2, n1, X_SCALE, safety_level=safety, is_intersection=is_intersect)
                    self.graph.add_undirected_edge(n1, n2, l1, l2)
                # Vertical edges
                if r < rows - 1:
                    n2 = self.graph.get_node(f"N{r+1}_{c}")
                    is_narrow = (c == 2 or c == 4)
                    safety = 1.5 if is_narrow else 1.0
                    l1 = Lane(f"L_{n1.id}>{n2.id}", n1, n2, Y_SCALE, safety_level=safety, is_intersection=is_narrow)
                    l2 = Lane(f"L_{n2.id}>{n1.id}", n2, n1, Y_SCALE, safety_level=safety, is_intersection=is_narrow)
                    self.graph.add_undirected_edge(n1, n2, l1, l2)

    def build_robots(self):
        nodes = list(self.graph.nodes.values())
        used_starts = set()
        for i in range(8):
            start = random.choice(nodes)
            while start.id in used_starts:
                start = random.choice(nodes)
            used_starts.add(start.id)
            goal = random.choice(nodes)
            while goal.id == start.id:
                goal = random.choice(nodes)
            self.robots.append(Robot(f"R{i}", start, goal))

    def on_robot_finished(self, robot):
        self.total_tasks += 1
        self.event_log.log(robot.id, "goal", f"{robot.id} completed task #{robot.tasks_completed}. Reassigning...")
        nodes = list(self.graph.nodes.values())
        new_goal = random.choice(nodes)
        while new_goal.id == robot.current_node.id:
            new_goal = random.choice(nodes)
        robot.goal_node = new_goal
        robot.state = "MOVING"
        self.robot_controller.assign_path(robot)

    def get_state(self):
        robots_data = []
        for r in self.robots:
            robots_data.append({
                "id": r.id,
                "color": r.color,
                "x": round(r.x, 1),
                "y": round(r.y, 1),
                "state": r.state,
                "speed": round(r.speed, 1),
                "goal": r.goal_node.id,
                "tasks": r.tasks_completed,
                "reroutes": r.reroutes,
                "wait_ticks": r.total_wait_ticks,
                "last_event": r.last_event,
                "route": r.get_planned_route()
            })

        lanes_data = []
        seen_lane_ids = set()
        for edges in self.graph.edges.values():
            for _, lane in edges:
                if lane.id not in seen_lane_ids:
                    seen_lane_ids.add(lane.id)
                    lanes_data.append({
                        "id": lane.id,
                        "source": {"x": lane.source.x, "y": lane.source.y},
                        "target": {"x": lane.target.x, "y": lane.target.y},
                        "is_intersection": lane.is_intersection
                    })

        return {
            "robots": robots_data,
            "lanes": lanes_data,
            "heatmap": self.heatmap_engine.get_heatmap_data(),
            "events": self.event_log.get_recent(25),
            "metrics": {
                "total_tasks": self.total_tasks,
                "deadlocks_resolved": self.deadlock_detector.deadlocks_resolved,
                "active": len([r for r in self.robots if r.state == "MOVING"]),
                "waiting": len([r for r in self.robots if r.state == "WAITING"]),
                "throughput": round(self.total_tasks / max(0.01, (time.time() - self.start_time) / 60), 1),
                "avg_delay": round(sum(r.total_wait_ticks for r in self.robots) / max(1, self.total_tasks), 1)
            }
        }
