class CongestionManager:
    def __init__(self, graph):
        self.graph = graph

    def update(self, robots):
        # Reset congestion locally before calculating
        for edges in self.graph.edges.values():
            for _, lane in edges:
                lane.congestion = 0.0

        # Increase congestion score based on exact occupancy
        for robot in robots:
            if robot.current_lane:
                robot.current_lane.congestion += 0.3
                
        # Cap at 1.0 (100% congested)
        for edges in self.graph.edges.values():
            for _, lane in edges:
                if lane.congestion > 1.0:
                    lane.congestion = 1.0
