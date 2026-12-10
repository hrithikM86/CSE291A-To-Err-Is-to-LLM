def search(lst):
    freq = {}
    for x in lst:
        freq[x] = freq.get(x, 0) + 1

    best = -1
    for x, f in freq.items():
        if x > 0 and f >= x and x > best:
            best = x

    return best
