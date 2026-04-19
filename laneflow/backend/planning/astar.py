import heapq

class AStarPlanner:
    def __init__(self, graph, cost_function):
        self.graph = graph
        self.cost_function = cost_function

    def heuristic(self, node_a, node_b):
        # Euclidean distance heuristic
        return ((node_a.x - node_b.x) ** 2 + (node_a.y - node_b.y) ** 2) ** 0.5

    def find_path(self, start, goal):
        open_set = []
        heapq.heappush(open_set, (0, start))

        came_from = {}
        # Stores (node, lane_used_to_get_here) for reconstruction
        path_record = {} 
        
        g_score = {start: 0}
        f_score = {start: self.heuristic(start, goal)}

        while open_set:
            _, current = heapq.heappop(open_set)

            if current == goal:
                return self.reconstruct_path(path_record, current)

            for neighbor, lane in self.graph.get_neighbors(current):
                cost = self.cost_function(lane)
                tentative_g = g_score[current] + cost

                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    path_record[neighbor] = (current, lane)
                    g_score[neighbor] = tentative_g
                    f_score[neighbor] = tentative_g + self.heuristic(neighbor, goal)

                    # We use id(neighbor) to break ties in heapq since objects might not be comparable
                    heapq.heappush(open_set, (f_score[neighbor], neighbor))

        return []

    def reconstruct_path(self, path_record, current):
        path = [] # Will hold a tuple of (Node, Lane) dictating the journey
        while current in path_record:
            prev_node, lane = path_record[current]
            path.append({'node': current, 'lane': lane})
            current = prev_node
        path.reverse()
        return path
