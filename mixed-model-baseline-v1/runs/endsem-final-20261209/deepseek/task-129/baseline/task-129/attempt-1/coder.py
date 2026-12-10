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

    result = [1]
    r, c = start
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for _ in range(k - 1):
        best_val = None
        best_pos = None
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n:
                val = grid[nr][nc]
                if best_val is None or val < best_val:
                    best_val = val
                    best_pos = (nr, nc)
        r, c = best_pos
        result.append(best_val)

    return result
