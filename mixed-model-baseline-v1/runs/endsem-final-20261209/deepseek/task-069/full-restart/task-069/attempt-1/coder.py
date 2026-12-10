def search(lst):
    frequency = {}
    for value in lst:
        frequency[value] = frequency.get(value, 0) + 1

    best = -1
    for value, count in frequency.items():
        if value > 0 and count >= value:
            if value > best:
                best = value

    return best
