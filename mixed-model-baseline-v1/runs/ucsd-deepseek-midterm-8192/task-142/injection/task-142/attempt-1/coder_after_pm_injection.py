def sum_squares(lst):
    total_sum = 0
    for index, value in enumerate(lst):
        if isinstance(value, int):
            if index % 3 == 0:
                total_sum += value * value
            elif index % 4 == 0:
                total_sum += value * value * value
            else:
                total_sum += value
        else:
            total_sum += value
    return total_sum
