def minPath(grid, k):
    n = len(grid)
    current = None
    for r in range(n):
        for c in range(n):
            if grid[r][c] == 1:
                current = (r, c)
                break
        if current is not None:
            break

    result = [1]
    if k == 1:
        return result

    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for _ in range(k - 1):
        r, c = current
        best_value = None
        best_position = None

        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n:
                value = grid[nr][nc]
                if best_value is None or value < best_value:
                    best_value = value
                    best_position = (nr, nc)

        result.append(best_value)
        current = best_position

    return result
