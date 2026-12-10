def sum_squares(lst):
    total_sum = 0
    for i, value in enumerate(lst):
        if i % 3 == 0:
            total_sum += value ** 2
        elif i % 4 == 0:
            total_sum += value ** 3
        else:
            total_sum += value
    return total_sum
