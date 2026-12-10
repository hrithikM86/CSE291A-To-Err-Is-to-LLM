def search(lst):
    counts = {}
    for x in lst:
        counts[x] = counts.get(x, 0) + 1

    best = -1
    for x, frequency in counts.items():
        if x > 0 and frequency >= x and x > best:
            best = x

    return best
