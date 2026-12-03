"""Four-connected path planning on a known grid. Zero marks a wall."""
import heapq
import math


def dijkstra(maze, start, end):
    """Return (cost, path), with (-1, []) for unreachable endpoints."""
    cost, path, _ = search(maze, start, end, algorithm="dijkstra")
    return cost, path


def astar(maze, start, end):
    """Return a minimum-cost route using a Manhattan lower bound."""
    cost, path, _ = search(maze, start, end, algorithm="astar")
    return cost, path


def search(maze, start, end, algorithm="astar"):
    """Return (cost, path, expanded_nodes) for deterministic comparisons."""
    if algorithm not in ("astar", "dijkstra"):
        raise ValueError("unknown search algorithm")
    if not maze or not maze[0]:
        return -1, [], 0
    rows, cols = len(maze), len(maze[0])
    min_cost = float("inf")
    for row in maze:
        if len(row) != cols:
            raise ValueError("grid must be rectangular")
        for cost in row:
            if cost < 0 or math.isnan(cost) or math.isinf(cost):
                raise ValueError("cell costs must be finite and nonnegative")
            if cost > 0:
                min_cost = min(min_cost, cost)

    def walkable(point):
        row, col = point
        return 0 <= row < rows and 0 <= col < cols and maze[row][col] > 0

    if not walkable(start) or not walkable(end):
        return -1, [], 0

    def heuristic(point):
        if algorithm == "dijkstra":
            return 0
        return min_cost * (abs(point[0] - end[0]) + abs(point[1] - end[1]))

    estimate = heuristic(start)
    queue = [(estimate, estimate, 0, start)]
    distances = {start: 0}
    parents = {}
    expanded = 0

    while queue:
        _, _, cost, current = heapq.heappop(queue)
        if cost != distances[current]:
            continue
        expanded += 1
        if current == end:
            path = [end]
            while path[-1] != start:
                path.append(parents[path[-1]])
            return cost, list(reversed(path)), expanded

        row, col = current
        for neighbor in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)):
            if not walkable(neighbor):
                continue
            r, c = neighbor
            candidate = cost + maze[r][c]
            if candidate < distances.get(neighbor, float("inf")):
                distances[neighbor] = candidate
                parents[neighbor] = current
                estimate = heuristic(neighbor)
                heapq.heappush(queue, (candidate + estimate, estimate, candidate, neighbor))
    return -1, [], expanded
