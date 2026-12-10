def sort_third(l: list):
    result = l.copy()
    values = [l[i] for i in range(0, len(l), 3)]
    values.sort()
    for pos, i in enumerate(range(0, len(l), 3)):
        result[i] = values[pos]
    return result
