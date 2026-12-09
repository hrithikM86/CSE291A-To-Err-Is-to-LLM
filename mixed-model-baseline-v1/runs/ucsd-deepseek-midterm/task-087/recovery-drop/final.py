def get_row(lst, x):
    result = []
    for row_index, row in enumerate(lst):
        for col_index in range(len(row) - 1, -1, -1):
            if row[col_index] == x:
                result.append((row_index, col_index))
    return result
