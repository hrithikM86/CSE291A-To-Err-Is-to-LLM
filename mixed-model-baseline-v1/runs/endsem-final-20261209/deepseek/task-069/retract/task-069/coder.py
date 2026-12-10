def search(lst):
    frequencies = {}
    for value in lst:
        frequencies[value] = frequencies.get(value, 0) + 1

    best = -1
    for value, frequency in frequencies.items():
        if value > 0 and frequency >= value and value > best:
            best = value

    return best
