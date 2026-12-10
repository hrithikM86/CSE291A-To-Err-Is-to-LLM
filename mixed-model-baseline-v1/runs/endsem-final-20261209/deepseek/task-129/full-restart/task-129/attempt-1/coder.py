def minPath(grid, k):
    n = len(grid)
    start = None
    for r in range(n):
        for c in range(n):
            if grid[r][c] == 1:
                start = (r, c)
                break
        if start is not None:
            break

    r, c = start
    result = [1]

    if k == 1:
        return result

    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for _ in range(k - 1):
        best_value = None
        best_pos = None

        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n:
                value = grid[nr][nc]
                if best_value is None or value < best_value:
                    best_value = value
                    best_pos = (nr, nc)

        r, c = best_pos
        result.append(best_value)

    return result
