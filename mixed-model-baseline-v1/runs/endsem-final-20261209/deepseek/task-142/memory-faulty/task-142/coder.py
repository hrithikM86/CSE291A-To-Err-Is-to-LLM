def sum_squares(lst):
    total_sum = 0
    for i, value in enumerate(lst):
        if not isinstance(value, int) or i < 0:
            total_sum += value
        elif i % 4 == 0 and i % 3 != 0:
            total_sum += value ** 3
        elif i % 3 == 0:
            total_sum += value ** 2
        else:
            total_sum += value
    return total_sum
