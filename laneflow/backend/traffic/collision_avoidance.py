class CollisionAvoidance:
    def is_safe_to_enter_node(self, node, occupied_nodes):
        """
        Prevents robots from crashing into each other at waypoints.
        """
        return node.id not in occupied_nodes
