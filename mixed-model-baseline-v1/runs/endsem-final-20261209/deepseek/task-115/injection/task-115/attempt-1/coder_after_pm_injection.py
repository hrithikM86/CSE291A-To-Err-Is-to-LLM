import math

def max_fill(grid, capacity):
    if not grid:
        return 0

    width = len(grid[0])
    if any(len(row) != width for row in grid):
        raise ValueError("All wells must have the same length")

    total_water = sum(sum(row) for row in grid)
    return math.ceil(total_water / capacity)
