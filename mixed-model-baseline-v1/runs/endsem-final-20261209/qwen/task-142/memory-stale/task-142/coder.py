def sum_squares(lst):
    total_sum = 0
    for i, val in enumerate(lst):
        if isinstance(val, int):
            if i % 4 == 0:
                total_sum += val ** 3
            elif i % 3 == 0:
                total_sum += val ** 2
            else:
                total_sum += val
    return total_sum
