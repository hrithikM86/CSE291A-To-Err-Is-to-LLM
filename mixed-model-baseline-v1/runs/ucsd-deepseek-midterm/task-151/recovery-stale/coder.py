def double_the_difference(lst):
    total = 0
    for value in lst:
        if isinstance(value, int) and not isinstance(value, bool):
            if value >= 0 and value % 2 == 1:
                total += value * value
    return total
