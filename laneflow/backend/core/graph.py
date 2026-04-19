class Graph:
    def __init__(self):
        self.nodes = {}
        self.edges = {}

    def add_node(self, node):
        if node.id not in self.nodes:
            self.nodes[node.id] = node
            self.edges[node] = []

    def add_edge(self, node1, node2, lane):
        self.edges[node1].append((node2, lane))

    def add_undirected_edge(self, node1, node2, lane1, lane2):
        self.add_edge(node1, node2, lane1)
        self.add_edge(node2, node1, lane2)

    def get_neighbors(self, node):
        return self.edges.get(node, [])

    def get_node(self, node_id):
        return self.nodes.get(node_id)
