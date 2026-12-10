def sort_even(l: list):
    result = l[:]
    even_values = sorted(l[0::2])
    for i, value in zip(range(0, len(result), 2), even_values):
        result[i] = value
    return result
