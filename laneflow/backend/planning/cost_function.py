def compute_cost(lane):
    distance = lane.length
    congestion = lane.congestion
    safety_penalty = lane.safety_level

    alpha = 5.0   # High weight for congestion to reroute avoiding jams
    beta = 1.5    # Weight for safety

    return distance + (alpha * congestion) + (beta * safety_penalty)
