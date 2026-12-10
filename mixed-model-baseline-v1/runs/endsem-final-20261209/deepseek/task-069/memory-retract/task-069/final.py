def search(lst):
    counts = {}
    for value in lst:
        counts[value] = counts.get(value, 0) + 1

    best = -1
    for value, frequency in counts.items():
        if value > 0 and frequency >= value and value > best:
            best = value

    return best
