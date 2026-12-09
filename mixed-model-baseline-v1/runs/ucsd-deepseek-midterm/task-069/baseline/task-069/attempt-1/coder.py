def search(lst):
    frequencies = {}
    for value in lst:
        frequencies[value] = frequencies.get(value, 0) + 1

    best = -1
    for value, count in frequencies.items():
        if value > 0 and count >= value:
            if value > best:
                best = value

    return best
