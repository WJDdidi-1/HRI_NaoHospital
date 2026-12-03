"""Hardware-free tests for the part that does not need a robot.

`Path_Calculation.dijkstra` is plain Python, so the cost model and the route it
returns can be checked on any machine. The rest of the project talks to NAOqi,
which only exists on the robot.
"""
import math

import pytest

from Path_Calculation import dijkstra

# The default hospital floorplan from GUI.py, repeated here so the test does not
# need Tkinter (GUI.py opens a window on import).
FLOOR = [
    [0, 0, 1, 1, 1, 1, 1, 1],
    [0, 0, 1, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 1, 1, 0],
    [0, 0, 1, 0, 0, 0, 1, 0],
    [0, 0, 1, 1, 1, 1, 1, 0],
    [0, 0, 1, 0, 0, 0, 1, 0],
    [0, 0, 1, 1, 1, 1, 1, 0],
    [0, 0, 0, 0, 0, 0, 1, 0],
]

# (row, column) of the departments in GUI.py
DEPARTMENTS = {
    "internal": (0, 6),
    "gastro": (2, 1),
    "restroom": (2, 4),
    "surgery": (4, 4),
    "ent": (6, 4),
    "emergency": (7, 6),
    "lab": (5, 6),
}


def test_a_route_exists_to_every_department():
    for name, (row, column) in DEPARTMENTS.items():
        distance, path = dijkstra(FLOOR, (2, 2), (row, column))
        assert distance > 0, name
        assert path[0] == (2, 2), name
        assert path[-1] == (row, column), name


def test_the_route_is_contiguous_and_walks_on_free_cells():
    _, path = dijkstra(FLOOR, (2, 2), (5, 6))
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        assert abs(ax - bx) + abs(ay - by) == 1, (ax, ay, bx, by)
    for row, column in path:
        assert FLOOR[row][column] != 0, (row, column)


def test_the_cost_is_the_sum_of_the_cells_it_crosses():
    distance, path = dijkstra(FLOOR, (2, 2), (5, 6))
    assert distance == sum(FLOOR[row][column] for row, column in path[1:])


def test_walls_are_not_crossed_even_when_the_detour_is_long():
    distance, path = dijkstra(FLOOR, (0, 2), (2, 0))
    assert distance > 0
    assert all(FLOOR[row][column] != 0 for row, column in path)


def test_start_equal_to_end_is_zero_distance():
    distance, path = dijkstra(FLOOR, (4, 4), (4, 4))
    assert distance == 0
    assert path == [(4, 4)]


def test_an_unreachable_target_reports_minus_one():
    isolated = [[1] * 8 for _ in range(8)]
    isolated[3][3] = 0
    distance, path = dijkstra(isolated, (0, 0), (3, 3))
    assert distance == -1
    assert path == []


def test_heavier_cells_are_avoided_when_a_cheaper_route_exists():
    # One expensive cell on the direct line; a detour of cost-1 cells exists.
    grid = [[1, 1, 1, 1, 1, 1, 1, 1] for _ in range(8)]
    grid[0][4] = 5
    distance, path = dijkstra(grid, (0, 2), (0, 6))
    assert distance > 0
    assert all(grid[row][column] == 1 for row, column in path)


def test_astar_matches_optimal_weighted_routes():
    from Path_Calculation import astar

    grid = [[0.25] * 12 for _ in range(4)]
    grid[0][4] = 8
    for maze, start, end in [(FLOOR, (2, 2), point) for point in DEPARTMENTS.values()] + [
        (grid, (0, 0), (0, 11)),
        ([[1, 0, 1]], (0, 0), (0, 2)),
        ([[1]], (0, 0), (0, 0)),
    ]:
        cost, path = astar(maze, start, end)
        assert cost == dijkstra(maze, start, end)[0]
        if cost == -1:
            assert path == []
            continue
        assert path[0] == start and path[-1] == end
        assert sum(maze[r][c] for r, c in path[1:]) == cost
        assert all(maze[r][c] > 0 for r, c in path)
        assert all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in zip(path, path[1:]))


def test_astar_handles_a_blocked_or_out_of_range_endpoint():
    from Path_Calculation import astar

    assert astar([[0, 1]], (0, 0), (0, 1)) == (-1, [])
    assert astar([[1]], (0, 0), (0, 1)) == (-1, [])


def test_astar_rejects_negative_costs():
    from Path_Calculation import astar

    with pytest.raises(ValueError):
        astar([[1, -1, 1]], (0, 0), (0, 2))
