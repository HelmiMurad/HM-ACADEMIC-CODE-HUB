# Diagnostic decision tree represented as a dictionary of lists
DIAGNOSTIC_TREE = {
    "Voice_Screening": ["High_Jitter", "High_Shimmer", "Low_HNR", "Slow_Speech"],
    "High_Jitter": ["Vocal_Cord_Tremor"],
    "High_Shimmer": ["Amplitude_Instability"],
    "Low_HNR": ["Breathiness_Hoarseness"],
    "Slow_Speech": ["Motor_Speech_Delay"],
    "Vocal_Cord_Tremor": ["Parkinson_Indicator"],
    "Amplitude_Instability": ["Neuro_Muscular_Fatigue"],
    "Breathiness_Hoarseness": ["Laryngeal_Nerve_Weakness"],
    "Motor_Speech_Delay": ["Dysarthria_Indicator"],
    "Parkinson_Indicator": [],
    "Neuro_Muscular_Fatigue": [],
    "Laryngeal_Nerve_Weakness": [],
    "Dysarthria_Indicator": []
}


def bfs_search(tree, start_node, target_indicator):
    """Breadth-First Search (BFS) using a queue implemented with a list."""
    visited = []
    queue = [[start_node]]

    while len(queue) > 0:
        path = queue.pop(0)
        node = path[-1]

        if node == target_indicator:
            return path

        if node not in visited:
            visited.append(node)
            for neighbor in tree.get(node, []):
                new_path = list(path)
                new_path.append(neighbor)
                queue.append(new_path)

    return None


def dfs_search(tree, start_node, target_indicator, path=None, visited=None):
    """Depth-First Search (DFS) using recursion."""
    if path is None:
        path = [start_node]
    if visited is None:
        visited = set()

    if start_node == target_indicator:
        return path

    visited.add(start_node)

    for neighbor in tree.get(start_node, []):
        if neighbor not in visited:
            result = dfs_search(tree, neighbor, target_indicator, path + [neighbor], visited)
            if result is not None:
                return result

    return None