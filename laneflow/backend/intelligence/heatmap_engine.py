class HeatmapEngine:
    def __init__(self, graph):
        self.graph = graph
        self.history = {}

    def update(self):
        # Called every timestep to record usage
        for edges in self.graph.edges.values():
            for _, lane in edges:
                if lane.id not in self.history:
                    self.history[lane.id] = 0
                
                # If there are bots on it, usage goes up
                self.history[lane.id] += len(lane.current_occupants)
                
    def get_heatmap_data(self):
        # Normalize heatmap data for the frontend
        max_usage = max(self.history.values()) if self.history.values() else 1
        serialized = {}
        for lane_id, count in self.history.items():
            serialized[lane_id] = min(1.0, count / (max_usage + 0.1))
        return serialized
