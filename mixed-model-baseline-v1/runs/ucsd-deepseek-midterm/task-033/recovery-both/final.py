def sort_third(l: list):
    result = list(l)
    sorted_values = sorted(l[i] for i in range(0, len(l), 3))
    for value, index in zip(sorted_values, range(0, len(l), 3)):
        result[index] = value
    return result
