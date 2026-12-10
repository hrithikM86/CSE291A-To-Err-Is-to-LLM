def add(lst):
    total = 0
    for i, value in enumerate(lst):
        if i % 2 == 1 and value % 2 == 0:
            total += value
    return total
