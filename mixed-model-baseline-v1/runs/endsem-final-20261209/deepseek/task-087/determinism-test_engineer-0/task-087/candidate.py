def get_row(lst, x):
    result = []
    for r, row in enumerate(lst):
        for c in range(len(row) - 1, -1, -1):
            if row[c] == x:
                result.append((r, c))
    return result
