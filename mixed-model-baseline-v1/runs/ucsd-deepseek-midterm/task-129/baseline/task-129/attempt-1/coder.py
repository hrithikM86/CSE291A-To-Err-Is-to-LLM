def minPath(grid, k):
    if k == 1:
        return [1]

    n = len(grid)
    start_r = start_c = -1

    for r in range(n):
        for c in range(n):
            if grid[r][c] == 1:
                start_r, start_c = r, c
                break
        if start_r != -1:
            break

    path = [1]
    r, c = start_r, start_c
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
        path.append(best_value)

    return path
