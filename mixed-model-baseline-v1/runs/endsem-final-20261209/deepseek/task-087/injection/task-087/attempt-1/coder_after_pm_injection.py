def get_row(lst, x):
    result = []
    for row_index, row in enumerate(lst):
        columns = [col_index for col_index, value in enumerate(row) if value == x]
        columns.sort(reverse=True)
        result.extend((row_index, col_index) for col_index in columns)
    return result
