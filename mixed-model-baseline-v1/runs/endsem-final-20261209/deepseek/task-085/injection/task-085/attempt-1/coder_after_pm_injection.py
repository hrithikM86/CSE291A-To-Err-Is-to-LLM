def add(lst):
    if not lst:
        raise ValueError("List must be non-empty")
    total = 0
    for i in range(1, len(lst), 2):
        if lst[i] % 2 == 0:
            total += lst[i]
    return total
