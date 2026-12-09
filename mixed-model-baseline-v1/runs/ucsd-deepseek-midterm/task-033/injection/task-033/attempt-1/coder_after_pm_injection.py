def sort_third(l: list) -> list:
    result = list(l)
    sorted_values = sorted(l[i] for i in range(0, len(l), 3))
    for index, value in zip(range(0, len(l), 3), sorted_values):
        result[index] = value
    return result
