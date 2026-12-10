def double_the_difference(lst):
    total = 0
    for value in lst:
        if isinstance(value, bool):
            continue
        if not isinstance(value, int):
            continue
        if value < 0:
            continue
        if value % 2 == 0:
            continue
        total += value * value
    return total
