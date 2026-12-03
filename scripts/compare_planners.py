"""Compare search effort, using fixed grids and identical endpoints."""
from Path_Calculation import search


def main():
    open_grid = [[1] * 40 for _ in range(40)]
    detour = [[1] * 40 for _ in range(40)]
    for row in range(39):
        detour[row][18] = 0
    for col in range(1, 39):
        if detour[0][col]:
            detour[0][col] = 5
    blocked = [row[:] for row in detour]
    blocked[39][18] = 0

    print("case                  cost   Dijkstra expanded   A* expanded")
    for name, grid, start, goal in (
        ("open room", open_grid, (20, 1), (20, 38)),
        ("weighted detour", detour, (0, 0), (0, 39)),
        ("sealed partition", blocked, (0, 0), (0, 39)),
    ):
        d_cost, _, d_expanded = search(grid, start, goal, "dijkstra")
        a_cost, _, a_expanded = search(grid, start, goal, "astar")
        if d_cost != a_cost:
            raise RuntimeError("route costs differ for " + name)
        print("{:20s} {:5g} {:19d} {:13d}".format(name, a_cost, d_expanded, a_expanded))


if __name__ == "__main__":
    main()
