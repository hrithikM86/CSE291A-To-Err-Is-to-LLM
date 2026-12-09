def max_fill(grid, capacity):
    import math

    total_lowerings = 0
    for row in grid:
        water = sum(row)
        if water > 0:
            total_lowerings += math.ceil(water / capacity)
    return total_lowerings
