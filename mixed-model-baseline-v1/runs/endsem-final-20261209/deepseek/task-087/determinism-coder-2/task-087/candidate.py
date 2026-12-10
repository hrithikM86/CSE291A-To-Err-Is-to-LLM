def get_row(lst, x):
    result = []
    for r in range(len(lst)):
        row = lst[r]
        for c in range(len(row) - 1, -1, -1):
            if row[c] == x:
                result.append((r, c))
    return result
